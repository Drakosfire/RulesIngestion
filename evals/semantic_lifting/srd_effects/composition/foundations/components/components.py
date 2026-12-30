"""Offline physical statblock markers. No runtime use."""

from collections import Counter, defaultdict
import re
from semantic_lifting.reviewed import require

SECTIONS = {"Actions", "Traits", "Legendary Actions", "Bonus Actions", "Reactions"}


def labels(spans, blocks):
    events = []
    seen = set()
    for key, v in blocks.items():
        point = (v["page"], v["x"] // 300, v["y"])
        require(point not in seen, "duplicate anchor")
        seen.add(point)
        events.append((*point, 0, "root", key))
    for p, x, y, f, z, t in spans:
        if f == "Optima-BoldItalic":
            kind = "label"
        elif f == "GillSans" and z == 12:
            require(t in SECTIONS, "unknown section")
            kind = "section"
        elif f == "Optima-Bold" and t == "AC":
            kind = "ac"
        else:
            continue
        events.append((p, x // 300, y, x, kind, t))
    key = section = None
    result = []
    ac = Counter()
    for p, col, y, x, kind, t in sorted(events):
        if kind == "root":
            key, section = t, None
        elif kind == "ac":
            ac[key] += 1
        elif kind == "section":
            require(ac[key] == 1, "unowned section")
            section = t
        else:
            require(section and ac[key] == 1, "unowned component")
            if result and result[-1]["title"].count("(") > result[-1]["title"].count(
                ")"
            ):
                last = result[-1]
                require(
                    key == last["owner"]
                    and section == last["section"]
                    and p == last["page"]
                    and y - last["y"] <= 13,
                    "split component",
                )
                last["title"] += " " + t
            else:
                result.append(
                    dict(owner=key, section=section, title=t, page=p, x=x, y=y)
                )
    require(ac == Counter(blocks.keys()), "misplaced AC")
    require(
        all(i["title"].count("(") == i["title"].count(")") for i in result),
        "broken title",
    )
    return result


def words(text):
    return re.findall("[a-z0-9]+", text.casefold())


def location(row):
    return "{page}@{x},{y}".format(**row)


def page_index(graph, source):
    pages = defaultdict(set)
    for e in graph.edges:
        if e["predicate"] != "supported_by":
            continue
        ref = e["object"]
        if ref.startswith("pdf:"):
            _, file, p, _ = ref.split(":")
            require(file == source, "cross-source page")
            page = int(p)
        else:
            page = graph.evidence[ref].get("pdf_page")
        if page:
            pages[e["subject"]].add(page)
    return pages


def candidates(graph, blocks):
    # Candidates only. A summoned creature or a transformation may point back.
    by = defaultdict(set)
    options = defaultdict(set)
    for e in graph.edges:
        k, p, v = e["subject"], e["predicate"], e["object"]
        if v in blocks and p == "uses_concept" and not e.get("role"):
            by[v].add(k)
        if (
            k in blocks
            and p in ("uses_concept", "has_rule")
            and v not in blocks
            and graph.nodes[v]["type"] == "Rule"
        ):
            by[k].add(v)
        if p == "uses_concept" and e.get("role") == "legendary_action_pool":
            options[v].add(k)
    for keys in by.values():
        for key in sorted(keys):
            keys.update(options.get(key, ()))
    return by


def matches(title, owner, key, claim):
    stem = words(title.split("(")[0])
    qualified = words(owner) + stem
    text = words(claim)
    tail = words(re.sub(r"(_\d+)?$", "", key))
    return bool(stem) and (
        text[: len(stem)] == stem
        or text[: len(qualified)] == qualified
        or tail[-len(stem) :] == stem
        or (stem == ["multiattack"] and "_multi_" in key)
    )


def align(graph, printed, blocks, source, review):
    by = candidates(graph, blocks)
    pages = page_index(graph, source)
    found = {}
    options = {}
    for row in printed:
        pos = location(row)
        require(pos not in found, "duplicate position")
        owner = row["owner"]
        options[pos] = {k for k in by[owner] if row["page"] in pages[k]}
        found[pos] = sorted(
            k
            for k in options[pos]
            if matches(
                row["title"], blocks[owner]["title"], k, graph.nodes[k].get("claim", "")
            )
        )
    freq = Counter(v[0] for v in found.values() if len(v) == 1)
    chosen = {}
    repairs = set()
    grouped = defaultdict(list)
    for row in printed:
        pos = location(row)
        result = found[pos]
        unique = len(result) == 1 and freq[result[0]] == 1
        key = result[0] if unique else review["anchors"].get(pos)
        if not unique:
            repairs.add(pos)
        require(key in options[pos], "unsupported match " + pos)
        owner = row["owner"]
        require(chosen.setdefault(key, owner) == owner, "different creature")
        grouped[key].append(dict(**row, basis="label" if unique else "review"))
    require(repairs == review["anchors"].keys(), "unused anchors")
    require(
        {k: len(v) for k, v in grouped.items() if len(v) > 1} == review["shared"],
        "unexpected bundle",
    )
    return grouped


def apply(graph, grouped, review):
    prior = {e["subject"]: e for e in graph.edges if e["predicate"] == "evidence_for"}
    changes = {}
    for key, items in sorted(grouped.items()):
        owner = items[0]["owner"]
        require("component_witnesses" not in graph.nodes[key], "already applied")
        graph.nodes[key]["component_witnesses"] = items
        graph.edges.append(
            dict(
                subject=key,
                predicate="component_of",
                object=owner,
                basis="printed_statblock",
            )
        )
        if key in prior and prior[key]["object"] != owner:
            changes[key] = [prior[key]["object"], owner]
    require(changes == review["corrected"], "ownership review required")
    for key, (old, new) in changes.items():
        prior[key].update(object=new, basis="statblock", previous_owner=old)


def measure(graph):
    grouped = {
        k: v["component_witnesses"]
        for k, v in graph.nodes.items()
        if "component_witnesses" in v
    }
    edges = {}
    for e in graph.edges:
        key = e["subject"]
        if e["predicate"] == "component_of":
            require(key not in edges, "multiple component owners")
            edges[key] = e["object"]
        if e["predicate"] in ("component_of", "evidence_for") and key in grouped:
            require(
                all(item["owner"] == e["object"] for item in grouped[key]),
                "owner conflict",
            )
    require(edges.keys() == grouped.keys(), "missing component edge")
    return grouped
