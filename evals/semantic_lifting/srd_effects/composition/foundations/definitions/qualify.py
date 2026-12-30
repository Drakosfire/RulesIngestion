"""Candidate identities for review only. No qualification, authorization or execution."""

import re
from collections import defaultdict
from semantic_lifting.reviewed import require


def norm(text):
    return re.sub("[^a-z0-9]", "", text.lower())


def compare(g, rows, by, levels, guidance=()):
    nodes = g.nodes
    existing = {(v["kind"], v["name"]): v["id"] for v in rows}
    links = defaultdict(set)
    cites = defaultdict(set)
    for edge in g.edges:
        k, p, v = edge["subject"], edge["predicate"], edge["object"]
        if p == "supported_by":
            cites[k].add(v)
        if p in {"has_rule", "uses_concept"}:
            links[k].add(v)

    monsters = {
        k
        for k, targets in links.items()
        if {"monster", "monster_stat_block_overview"} <= targets
    }
    by_source = {}
    for family, group in by.items():
        options = defaultdict(set)
        if family in ("spell", "weapon", "gear"):
            for h in group:
                key = existing[family, h.label]
                require(key in nodes, "missing definition")
                options[h].add(key)
        elif family in ("class", "species", "background"):
            for h in group:
                k = h.label.lower()
                if family == "background":
                    k = next(
                        (v for v in ("background_" + k, k + "_origin") if v in nodes),
                        None,
                    )
                if k in nodes:
                    options[h].add(k)
        elif family in ("monster", "subclass", "magic item", "embedded creature"):
            labels = {norm(h.label.split(" Subclass: ")[-1]): h for h in group}
            require(len(labels) == len(group), "ambiguous title")
            for k, v in nodes.items():
                if family == "monster" and k not in monsters:
                    continue
                if family == "magic item" and not k.startswith("magic_"):
                    continue
                if family == "subclass" and (
                    v["type"] != "Concept" or "subclass" not in v.get("claim", "")
                ):
                    continue
                claim = norm(v.get("claim", ""))
                if family == "embedded creature":
                    if v.get("kind") not in (
                        "Stat block",
                        "CreatureStatBlock",
                    ) and not k.endswith("_stats"):
                        continue
                    claim = claim.removeprefix("theembedded").removeprefix("the")
                hits = [t for t in labels if claim.startswith(t)]
                if hits:
                    options[labels[max(hits, key=len)]].add(k)
        elif family == "feat":
            for h in group:
                token = norm(h.label)
                for k, v in nodes.items():
                    if norm(k.removeprefix("feat_")) == token or (
                        k.startswith("boon_")
                        and norm(v.get("claim", "")).startswith(token)
                    ):
                        options[h].add(k)
        else:
            prefix = (
                "equipment_"
                + {"ammunition": "ammo"}.get(family, family.replace(" ", "_"))
                + "_"
            )
            index = defaultdict(set)
            for k, v in nodes.items():
                if k.startswith(prefix):
                    index[norm(v.get("name", v.get("type_name", "")))].add(k)
            for h in group:
                label = h.label.split(" (")[0] if family == "tool" else h.label
                options[h].update(index[norm(label)])
        for h in group:
            by_source[family, h] = sorted(options[h])
    matched = {
        v
        for (kind, _), choices in by_source.items()
        if kind == "monster"
        for v in choices
    }
    require(
        monsters - matched == set(guidance),
        "unmatched monster anchor",
    )
    diff = []
    for actor, lines in levels.items():
        table = nodes[actor.lower() + "_progression"]
        require(
            table["columns"][:3] == ["Level", "Proficiency Bonus", "Class Features"],
            "progression columns",
        )
        for values, row in zip(lines, table["rows"], strict=True):
            if (
                list(values[:2]) != row[:2]
                or values[2].replace("—", "-").replace("’", "'") != row[2]
            ):
                diff.append((actor, values[0]))
    require(not diff, "progression mismatches " + str(diff))
    return by_source, cites
