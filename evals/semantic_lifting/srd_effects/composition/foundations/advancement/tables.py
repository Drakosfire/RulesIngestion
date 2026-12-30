"""Check that each progression coordinate comes from one printed cell."""

from semantic_lifting.reviewed import canonical, digest, require
from evals.semantic_lifting.srd_effects.composition.foundations.components.components import (
    page_index,
)


def grid(node, meta):
    columns = meta["columns"]
    require(len(set(columns)) == len(columns) and all(columns), "duplicate field")
    require(node.get("columns", columns) == columns, "header mismatch")
    data = node["rows"]
    require(len(data) == meta["count"], "rank count")
    blanks = {tuple(x) for x in meta["absent"]}
    require(len(blanks) == len(meta["absent"]), "repeated absence")
    rows = {}
    for rank, stored in enumerate(data, 1):
        if meta["layout"] == "vector":
            require(
                isinstance(stored, dict) and set(stored) == {"level", "slots"},
                "slot shape",
            )
            values = [stored["level"], *stored["slots"]]
            require(all(type(v) is int and v >= 0 for v in values), "invalid count")
        else:
            require(
                meta["layout"] == "row"
                and isinstance(stored, list)
                and all(isinstance(v, str) and v for v in stored),
                "row shape",
            )
            values = stored
        require(
            len(values) == len(columns) and str(values[0]) == str(rank), "rank or width"
        )
        cells = {}
        for index, (column, value) in enumerate(zip(columns, values, strict=True)):
            if (rank, index) in blanks:
                require(value == meta["sentinel"], "unexpected absent value")
                blanks.remove((rank, index))
                value = None
            cells[column] = value
        rows[rank] = cells
    require(not blanks, "unbound absence")
    return rows


def table(graph, key):
    node = graph.nodes[key]
    meta = node["progression_witness"]
    require(digest(canonical(node["rows"])) == meta["rows_hash"], "row drift")
    return grid(node, meta)


def qualify(node, src, source):
    combined = src["mode"] == "combined"
    columns = src["columns"]
    if src["mode"] == "class":
        require(node.get("columns") == columns, "class columns")
    elif combined:
        require(
            columns == ["Level"] + [f"Spell Slots Level {i}" for i in range(1, 10)],
            "combined columns",
        )
    else:
        require(
            src["mode"] == "total"
            and columns == ["Level", "Experience Points", "Proficiency Bonus"],
            "threshold columns",
        )
    absent = [
        [i, j]
        for i, row in enumerate(src["rows"], 1)
        for j, text in enumerate(row)
        if text == "—"
    ]
    meta = dict(
        columns=columns,
        axis=src["mode"],
        source=source,
        page=src["page"],
        header=src["header"],
        layout="vector" if combined else "row",
        count=len(src["rows"]),
        absent=absent,
        sentinel=0 if combined else "-",
        rows_hash=digest(canonical(node["rows"])),
        physical_hash=digest(canonical(src)),
    )
    records = grid(node, meta)
    for i, row in enumerate(src["rows"], 1):
        for name, text in zip(columns, row, strict=True):
            value = records[i][name]
            if text == "—":
                require(value is None, "missing absence")
            else:
                require(
                    str(value) == text.replace("’", "'").replace("—", "-"),
                    f"cell drift {src['page']} {i} {name}",
                )
    return meta


def attach(graph, source, index, book):
    pages = page_index(graph, book)
    result = {}
    for owner, src in sorted(source.items()):
        mode = src["mode"]
        key = owner
        if mode == "class":
            key = index[owner]["progression_table"]
            require(
                index[owner]["source_family"] == "class"
                and graph.links(owner, "uses_progression") == {key},
                "class link",
            )
        require(key in index and src["page"] in pages[key], "table citation")
        node = graph.nodes[key]
        require("progression_witness" not in node, "duplicate table")
        node["progression_witness"] = result[key] = qualify(node, src, book)
    require(
        {k for k, v in index.items() if v["source_family"] == "class"}
        == {k for k, v in source.items() if v["mode"] == "class"},
        "missing class",
    )
    return result
