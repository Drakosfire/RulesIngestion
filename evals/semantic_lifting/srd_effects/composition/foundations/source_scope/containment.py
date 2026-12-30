"""Offline reconciliation of existing saved page ledgers with the current projection."""

from collections import Counter, defaultdict
import json
from semantic_lifting.reviewed import canonical, digest, require


def compare_assignments(units, cites, ledger):
    expected = Counter((p, row["unit_id"]) for row in cites for p in row["pdf_pages"])
    require(all(row["pdf_pages"] for row in cites), "empty citation")
    require(
        Counter(units) == Counter(r["unit_id"] for r in cites)
        and len(units) == len(set(units)),
        "duplicate or missing unit",
    )
    require(
        expected == Counter(ledger) and set(expected.values()) == {1},
        "page assignment mismatch",
    )
    return len(expected)


def check_release(archive, report):
    manifest = json.loads(archive.read("release-manifest.json"))
    require(
        manifest["git_commit"] == report["graph_commit"]
        and manifest["pdf_sha256"] == report["source"]["sha256"],
        "snapshot",
    )
    source = manifest["pdf_sha256"]
    replay = manifest["replay_revision"]

    def load(path, pin=None):
        raw = archive.read(path)
        require(
            digest(raw) == manifest["sha256"][path] and (not pin or pin == digest(raw)),
            "release drift",
        )
        if path.endswith("jsonl"):
            return [json.loads(v) for v in raw.splitlines()]
        return json.loads(raw)

    def book(path, pin=None):
        return load("rules_graph/" + path, pin)

    coverage = book("srd-coverage.json", report["coverage_ledger"]["sha256"])
    require(coverage["source_sha256"] == source, "coverage edition")
    front = book("srd-front-matter-dispositions.json")
    require(
        front["source_sha256"] == source and front["replay"] == replay,
        "front matter drift",
    )
    pages = coverage["pages"]
    require([p["pdf_page"] for p in pages] == list(range(1, 365)), "page coverage")
    ledger = []
    dispositions = Counter()
    for i, record in enumerate(pages, 1):
        frontmatter = i <= 4
        name = (
            "srd-front-matter-dispositions.json"
            if frontmatter
            else f"srd-page{i}-unit-dispositions.json"
        )
        status = (
            "independently_reviewed_non_rules"
            if frontmatter
            else "independently_reviewed_complete"
        )
        require(record["status"] == status and record["sections"], "unreviewed page")
        keys = {
            "source_unit_dispositions",
            "front_matter_dispositions",
            "unit_dispositions",
        }
        refs = {v[k] for v in [record, *record["sections"]] for k in v.keys() & keys}
        require(refs == {name}, "disposition drift")
        part = front["pages"][i - 1] if frontmatter else book(name)
        if not frontmatter:
            require(
                part["source_sha256"] == source and part["replay"] == replay,
                "ledger source drift",
            )
        require(part["pdf_page"] == i, "ledger page drift")
        for item in part["units"]:
            ledger.append((i, item["unit_id"]))
            dispositions[item.get("disposition", "other")] += 1

    def replay_data(name):
        return load(
            f"source/ingestion/{replay}/joins/{name}",
            report["replay_review"]["replay_sha256"][name],
        )

    units = [u["unit_id"] for u in replay_data("joined.evidence_units.json")["units"]]
    assigned = compare_assignments(units, replay_data("citations.jsonl"), ledger)
    return dict(pages=len(pages), units=len(units), assignments=assigned), dispositions


def differences(report, g, units):
    nodes = g.nodes
    primary = {a["node"]["id"]: a for a in report["claims"]}
    indirect = {a["node"]["id"]: a for a in report["unanchored_nodes"]}
    original = {**primary, **indirect}
    require(
        len(original) == len(report["claims"]) + len(report["unanchored_nodes"]),
        "duplicate identity",
    )
    missing = sorted(original.keys() - nodes.keys())
    extra = sorted(nodes.keys() - original.keys())
    fields = [
        (k, f)
        for k, a in original.items()
        if k in nodes
        for f, v in a["node"].items()
        if f not in nodes[k] or canonical(nodes[k][f]) != canonical(v)
    ]
    links = {canonical(e) for e in g.edges}
    absent = [
        r["edge"] for r in report["relations"] if canonical(r["edge"]) not in links
    ]
    support = {
        (e["subject"], e["object"]) for e in g.edges if e["predicate"] == "supported_by"
    }
    witnesses = {
        (k, v["evidence_id"]) for k, a in primary.items() for v in a["support"]
    }
    lost = sorted(witnesses - support)
    text = [
        k
        for k, v in report["evidence"].items()
        if v["kind"] == "joined_replay_unit" and units.get(k) != v["text"]
    ]
    return dict(
        claims=len(primary),
        unanchored=len(indirect),
        relations=len(report["relations"]),
        witnesses=len(witnesses),
    ), dict(
        missing=missing, extra=extra, fields=fields, edges=absent, lost=lost, text=text
    )


def comparison(report, g, units):
    counts, delta = differences(report, g, units)
    require(not delta["text"], "joined source text changed")
    require(
        all(f == "mechanics" for _, f in delta["fields"]), "unexpected source mutation"
    )
    direct = {
        (e["subject"], e["object"]) for e in g.edges if e["predicate"] == "located_by"
    }
    use = defaultdict(set)
    for e in g.edges:
        if e["predicate"] == "supported_by":
            use[e["object"]].add(e["subject"])
    by_key = {v["node"]["id"]: v["node"] for v in report["claims"]}
    support = {}
    for k, ref in delta["lost"]:
        if (k, ref) in direct:
            state = "locator"
        elif use[ref]:
            state = "different subject"
        else:
            state = "missing"
        support.setdefault(k, []).append(
            dict(disposition=state, reference=ref, subjects=sorted(use[ref]))
        )
    transitions = Counter(v["disposition"] for group in support.values() for v in group)
    changed = {}
    additive = 0
    for k, _ in delta["fields"]:
        prior = by_key[k]["mechanics"]
        live = g.nodes[k].get("mechanics", {})
        lost = sorted(
            name
            for name, value in prior.items()
            if name not in live or canonical(value) != canonical(live[name])
        )
        if lost:
            changed[k] = lost
        else:
            additive += 1
    summary = dict(
        support=transitions,
        additive=additive,
        changed=changed,
        missing=delta["missing"],
        edge_gaps=delta["edges"],
        additional=len(delta["extra"]),
        difference_hash=digest(canonical(delta)),
        support_hash=digest(canonical(support)),
        joined=sum(
            v["kind"] == "joined_replay_unit" for v in report["evidence"].values()
        ),
    )
    return counts, summary, support, delta
