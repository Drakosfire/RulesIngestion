"""Project pinned starting values and capabilities from the same reviewed owner."""

from collections import defaultdict
from semantic_lifting.reviewed import require, canonical, digest, Slice
from ..components.components import location


def verify_value(header, label, expected):
    """Compare a reviewed number at the label. Never manufacture a missing one."""
    labels = [
        (x, y) for x, y, font, t in header if font == "Optima-Bold" and t == label
    ]
    require(len(labels) == 1, "ambiguous label " + label)
    x, y = labels[0]
    # In this edition, values start 12 to 15 points after the label.
    values = [
        (u, v, t)
        for u, v, font, t in header
        if font == "Optima-Regular" and 12 <= u - x <= 15 and abs(y - v) <= 1
    ]
    require(len(values) == 1, "ambiguous value " + label)
    u, v, t = values[0]
    require(
        type(expected) is int
        and expected > 0
        and (
            t == str(expected)
            or (
                label == "HP" and t.startswith(str(expected) + " (") and t.endswith(")")
            )
        ),
        "value disagreement " + label,
    )
    return [u, v]


def check_native(node, reviewed):
    require(set(reviewed) == {"ac", "hp"}, "unsupported property")
    m = node.get("mechanics", {})
    for key, prop in [("ac", "ac"), ("base_ac", "ac"), ("hp", "hp")]:
        require(
            key not in m or canonical(m[key]) == canonical(reviewed[prop]),
            "conflicting " + key,
        )


def anchor(g, source, spans, values, owners):
    columns = defaultdict(list)
    for page, x, y, font, _, text in spans:
        columns[page, x // 300].append((x, y, font, text))
    edges = []
    seen = set()
    for k in sorted(owners):
        node = g.nodes[k]
        w = node["definition_witness"]
        loc = location(w)
        require(
            w["family"] == "monster" and w["source"] == source and loc not in seen,
            "identity",
        )
        seen.add(loc)
        terms = values[loc]
        check_native(node, terms)
        col = columns[w["page"], w["x"] // 300]
        header = [r for r in col if w["y"] < r[1] < w["y"] + 80]
        points = {
            field: verify_value(header, field.upper(), v) for field, v in terms.items()
        }
        require(points["ac"][1] < points["hp"][1], "inverted values")
        edges.append(
            dict(
                subject=k,
                predicate="located_by",
                object=f"pdf:{source}:{loc}",
                starting_values=terms,
                printed_at=points,
            )
        )
    require(seen == values.keys(), "orphan values")
    return Slice(g.nodes, [*g.edges, *edges], g.evidence)


def project(g, rows):
    facts = {}
    for e in g.edges:
        if "starting_values" not in e:
            continue
        owner = e["subject"]
        node = g.nodes[owner]
        w = node["definition_witness"]
        require(
            e["predicate"] == "located_by"
            and owner not in facts
            and e["object"] == f"pdf:{w['source']}:{location(w)}",
            "duplicate or foreign starting values",
        )
        check_native(node, e["starting_values"])
        facts[owner] = e
    roster = {}
    for key, row in rows.items():
        component = g.nodes[key]
        ws = component["component_witnesses"]
        require(len(ws) == 1 and ws[0]["section"] == "Actions", "ambiguous action")
        w = ws[0]
        owner = w["owner"]
        program = row["program"]
        require(
            owner in facts
            and program["ports"]["offer"]["profile"]["owner"] == owner
            and not program["held"]
            and digest(canonical(program)) == row["sha256"],
            "unbound program",
        )
        root = g.nodes[owner]["definition_witness"]
        require(root["source"] == component["strike_source"], "wrong revision")
        card = roster.setdefault(
            owner,
            dict(
                title=root["title"],
                at=location(root),
                **facts[owner]["starting_values"],
                actions={},
            ),
        )
        card["actions"][key] = dict(
            title=w["title"].removesuffix("."), at=location(w), sha256=row["sha256"]
        )
    return roster
