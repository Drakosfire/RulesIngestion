"""Verify reviewed finite values. Never default an incomplete or unbound header."""

from ..components.components import location
from ..printed_attacks.audit import reading_order
from semantic_lifting.reviewed import require, canonical, digest


def bounded(g, rows, owners, source):
    headings = {}
    for k, node in g.nodes.items():
        w = node.get("definition_witness", {})
        if w.get("family") == "monster" and w["source"] == source:
            at = w["page"], w["x"], w["y"]
            require(at not in headings, "ambiguous heading")
            headings[at] = k
    result = {}
    current = None
    for p, x, y, f, z, t in reading_order(rows):
        if (p, x, y) in headings:
            current = headings[p, x, y]
            if current in owners:
                require(current not in result, "ambiguous owner")
                result[current] = []
        elif current in owners:
            require(
                f != "Optima-BoldItalic" and not (f == "GillSans" and z == 12),
                "incomplete header",
            )
            if f.startswith("Optima"):
                result[current].append([p, x, y, f, t])
            if f == "Optima-Bold" and t == "CR":
                current = None
    require(result.keys() == owners, "unbound owners")
    return result


def verify(node, rows, fact, domain, label):
    require(
        set(fact) == {"size", "speed", "immune"}
        and rows
        and rows[-1][3:] == ["Optima-Bold", "CR"],
        "open header",
    )
    text = [v[-1] for v in rows]
    labels = [v[-1] for v in rows if v[3] == "Optima-Bold"]
    require(
        all(labels.count(t) == 1 for t in ("Speed", "AC", "HP", "CR"))
        and labels.count("Immunities") <= 1,
        "ambiguous header",
    )
    sizes = fact["size"]
    require(
        isinstance(sizes, list)
        and sizes
        and len(sizes) == len(set(sizes))
        and all(v in domain for v in sizes),
        "domain",
    )
    prefix = " or ".join(sizes) + " "
    require(
        rows[0][3] == "Optima-Italic"
        and text[0].startswith(prefix)
        and not text[0][len(prefix) :].startswith("or "),
        "size",
    )
    at = text.index("Speed") + 1
    speed = fact["speed"]
    require(
        at < len(text)
        and type(speed) is int
        and speed >= 0
        and rows[at][3] == "Optima-Regular"
        and text[at].split(",")[0] == f"{speed} ft.",
        "speed",
    )
    immune = False
    if "Immunities" in labels:
        at = text.index("Immunities") + 1
        end = next(i for i in range(at, len(rows)) if rows[i][3] == "Optima-Bold")
        require(at < end, "missing immunities")
        tokens = " ".join(text[at:end]).replace("; ", ", ").split(", ")
        immune = label in tokens
    require(
        fact["immune"] is immune and immune == (label in " ".join(text)), "immunity"
    )
    native = node.get("mechanics", {})
    movement = native.get("speed_ft", speed)
    if isinstance(movement, dict):
        movement = movement.get("walk")
    require(
        movement == speed
        and ("size" not in native or sizes == [native["size"]])
        and (
            "condition_immunities" not in native
            or (label in native["condition_immunities"]) == immune
        ),
        "native conflict",
    )


def targets(g, owners, source, headers, domain, label):
    result = {}
    for edge in g.edges:
        if "target_observations" not in edge:
            continue
        k = edge["subject"]
        require(k in owners and k not in result, "foreign or repeated")
        node = g.nodes[k]
        w = node["definition_witness"]
        require(
            edge["predicate"] == "located_by"
            and edge["object"] == f"pdf:{source}:{location(w)}"
            and edge["header_sha256"] == digest(canonical(headers[k]))
            and w["source"] == source,
            "wrong witness",
        )
        f = edge["target_observations"]
        verify(node, headers[k], f, domain, label)
        result[k] = dict(
            properties=dict(size=f["size"]),
            speed=f["speed"],
            immunities={label: f["immune"]},
        )
    require(result.keys() == owners, "incomplete bindings")
    return result
