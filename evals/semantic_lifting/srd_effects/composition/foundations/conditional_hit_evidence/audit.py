"""Inspect static evidence. No conversion of source cues into execution grants."""

from collections import defaultdict
import re
from semantic_lifting.reviewed import require, canonical, digest, Review
from ..components.components import location, measure
from ..printed_attacks.audit import assess
from ..attack_composition.audit import compare, membership, repeat_evidence


def population(graph, catalog, records, segments, roster, previous, built):
    titles = {}
    shared = set()
    for key, group in measure(graph).items():
        for w in group:
            loc = location(w)
            info = records[loc]
            row = catalog[key]
            marker = loc + " " + w["section"] + " " + w["title"]
            require(
                loc not in titles
                and info["key"] == key
                and info["owner"] == w["owner"] == row["component_owner"]
                and w["section"] == info["section"]
                and marker in row["printed_components"].split("|"),
                "foreign occurrence",
            )
            titles[loc] = w["title"]
            if len(group) > 1:
                shared.add(loc)
    require(
        titles.keys() == records.keys() == segments.keys() and len(titles) == 1336,
        "coverage",
    )
    refs = defaultdict(set)
    for e in graph.edges:
        if e["predicate"] == "uses_concept":
            refs[e["subject"]].add(e["object"])

    singles = {}
    cards = {}
    parents = set()
    for owner, card in roster["actors"].items():
        acts = {}
        for k, meta in card["actions"].items():
            p = roster["programs"][k]
            require(
                p == built[k]["program"] and digest(canonical(p)) == meta["sha256"],
                "program drift",
            )
            offer = p["ports"]["offer"]
            if "sequence" not in offer:
                acts[k] = meta
                singles[k] = p
                continue
            s = offer["sequence"]
            seq = previous["sequences"][meta["at"]]
            suffix = " / free choice / " if "choices" in s else " / repeated action / "
            require(
                k not in parents
                and seq["key"] == k
                and seq["owner"] == owner == s["owner"]
                and suffix in catalog[k]["related_capability"]
                and set(seq["children"])
                == (set(s["choices"]) if "choices" in s else {s["child"]}),
                "parent drift",
            )
            parents.add(k)
        cards[owner] = dict(actions=acts)
    grants = membership(dict(actors=cards, programs=singles), catalog, records)
    require(
        len(grants) == 265
        and len(parents) == 62
        and parents | grants.keys() == roster["programs"].keys(),
        "installation",
    )
    prior = compare(records, segments, titles, shared, grants, refs)
    # The old screen predates the 22 reviewed count additions. The
    # installed program independently binds each child and quantity.
    additions = 0
    for loc, row in prior["sequences"].items():
        if row["shape"] == "repeat" and row["state"] == "referenced":
            terms = graph.nodes[row["key"]].get("mechanics", {})
            require(
                repeat_evidence(row, segments[loc], terms) == "match",
                "unverified quantity",
            )
            if previous["sequences"][loc]["evidence"] == "missing":
                current = roster["programs"][row["key"]]["ports"]["offer"]["sequence"]
                require(
                    terms == dict(attack=current["child"], count=current["count"]),
                    "quantity drift",
                )
                additions += 1
                terms = {}
            row["evidence"] = repeat_evidence(row, segments[loc], terms)
    require(prior == previous and additions == 22, "earlier screen changed")
    return refs, titles, grants


def clause(text):
    # Accept only a plain, single hit followed by exactly one complete rider.
    m = re.fullmatch(
        r"(.+ damage\.) If the target is a ([A-Za-z]+) or smaller creature, it has the Prone condition\.",
        text,
    )
    if m:
        base = assess(m[1], {}, False)
        if base.get("context") == "simple" and base["form"] == "dice":
            return m[2]
    return None


def condition_fields(m, ceiling, tiers):
    domains = [
        name for name in ("maximum_target_size", "prone_sizes", "sizes") if name in m
    ]
    require(
        len(domains) <= 1 and m.get("condition", "Prone") == "Prone",
        "ambiguous condition",
    )
    if not domains:
        return "absent"
    key = domains[0]
    if key == "maximum_target_size":
        require(
            m[key] == ceiling and m.get("condition") == "Prone", "conflicting ceiling"
        )
    else:
        require(
            m[key] == tiers[: tiers.index(ceiling) + 1]
            and (key == "prone_sizes" or m.get("condition") == "Prone"),
            "conflicting size list",
        )
    return key


def candidate(g, refs, r, text, ceiling, tiers):
    k = r["key"]
    node = g.nodes[k]
    ws = node["component_witnesses"]
    require(
        len(ws) == 1 and ws[0]["owner"] == r["owner"] and ws[0]["section"] == "Actions",
        "owner",
    )
    require(ceiling in tiers and clause(text) == ceiling, "source")
    m = node.get("mechanics", {})
    return dict(
        key=k,
        owner=r["owner"],
        mode=r["mode"],
        ceiling=ceiling,
        linked="prone" in refs[k],
        shape=condition_fields(m, ceiling, tiers),
        fields=sorted(m),
        profile={name: r[name] for name in ("bonus", "distance", "damage")},
    )


def audit(g, refs, records, segments, reviewed, earlier, grants):
    tiers = reviewed["tiers"]
    require(
        len(tiers) == len(set(tiers)) == 6
        and ", ".join(tiers[:-1]) + " or " + tiers[-1]
        in g.nodes["glossary_size"]["claim"],
        "domain",
    )
    require(
        any(
            e["subject"] == "prone"
            and e["predicate"] == "has_rule"
            and e["object"] == "glossary_prone_effect"
            for e in g.edges
        ),
        "posture",
    )
    require(
        {"advantage", "disadvantage", "glossary_advantage_cancellation"}
        <= refs["glossary_prone_effect"],
        "precedence",
    )
    controls = reviewed["controls"]
    extra = reviewed["transfer"]
    require(not controls.keys() & extra.keys(), "control leak")
    selected = {**controls, **extra}
    hits = {loc for loc, r in records.items() if r["mode"] != "other"}
    require(
        {p: clause(segments[p]) for p in hits if clause(segments[p])} == selected,
        "review mismatch",
    )
    mentions = {p for p in hits if "Prone condition" in segments[p]}
    require(selected.keys() <= mentions <= earlier["held"].keys(), "already installed")
    report = {}
    refused = 0
    for p, limit in selected.items():
        r = records[p]
        text = segments[p]
        report[p] = candidate(g, refs, r, text, limit, tiers)
        for info, raw, size in (
            (dict(r, owner="foreign"), text, limit),
            (r, text.split(" If ")[0], limit),
            (r, text + " Additional effect.", limit),
            (r, text, tiers[0]),
        ):
            try:
                candidate(g, refs, info, raw, size, tiers)
            except Review:
                refused += 1
            else:
                raise Review("accepted mutation")
    keys = {item["key"] for item in report.values()}
    owners = {item["owner"] for item in report.values()}
    require(len(keys) == len(report) == len(owners), "unexpected overlap")
    dependencies = {}
    for p, s in earlier["sequences"].items():
        children = set(s["children"])
        if not children & keys:
            continue
        require(
            all(
                report[q]["owner"] == s["owner"]
                for q in report
                if report[q]["key"] in children
            ),
            "cross-owner",
        )
        dependencies[p] = dict(
            key=s["key"],
            shape=s["shape"],
            missing=sorted(children - keys - grants.keys()),
            state=s["state"],
        )
    excluded = {k: earlier["held"][k] for k in sorted(mentions - selected.keys())}
    return dict(candidates=report, additional=excluded, dependent=dependencies), dict(
        held=len(earlier["held"]),
        printed=len(hits),
        preserved=len(grants),
        owners=len(owners - set(grants.values())),
        sequence=len(earlier["sequences"]),
        reviewed=len(report),
        excluded=len(excluded),
        native=sum(r["shape"] != "absent" for r in report.values()),
        links=sum(r["linked"] for r in report.values()),
        parents=sum(
            not v["missing"] and v["state"] == "held_child"
            for v in dependencies.values()
        ),
        refused=refused,
    )
