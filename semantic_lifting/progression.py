"""Lower witnessed advancement tables to independent aggregate and local lookups."""

from semantic_lifting.common_program import SCHEMA
from semantic_lifting.rank_entry import compile_entry
from semantic_lifting.rank_pools import compile_pools
from semantic_lifting.rank_selections import compile_choices
from semantic_lifting.rank_changes import change_rules
from semantic_lifting.rank_branches import compile_branches
from semantic_lifting.rank_growth import growth
from semantic_lifting.rank_training import training
from semantic_lifting.rank_allowances import allowances
from semantic_lifting.reviewed import canonical, digest, require
from semantic_lifting.srd_program import one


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


def compile_ranks(graph):
    root = one((k for k, n in graph.nodes.items() if "rank_policy" in n), "rank root")
    spec = graph.nodes[root]["rank_policy"]
    require(
        set(spec)
        - {
            "entry",
            "pools",
            "selection",
            "changes",
            "branches",
            "growth",
            "training",
            "allowances",
        }
        == {"aggregate", "columns", "count"}
        and spec["aggregate"] == "sum"
        and type(spec["count"]) is int
        and spec["count"] > 0,
        "rank policy",
    )
    refs = {}

    def cite(k):
        ids = graph.links(k, "supported_by")
        require(
            k in graph.nodes and ids and ids <= graph.evidence.keys(),
            "unsupported rank dependency",
        )
        refs[k] = sorted(ids)
        return graph.nodes[k]

    roles = {}
    sources = set()
    for e in graph.edges:
        if e["predicate"] not in ("rank_basis", "rank_track"):
            continue
        require(e["subject"] == root, "foreign policy")
        if e["predicate"] == "rank_track":
            require(
                set(e) == {"subject", "object", "predicate"}
                and e["object"] not in sources,
                "duplicate track",
            )
            sources.add(e["object"])
        else:
            require(
                set(e) == {"subject", "object", "predicate", "role"}
                and e["role"] not in roles,
                "duplicate basis",
            )
            roles[e["role"]] = e["object"]
    require(
        set(roles)
        == {
            "aggregate",
            "threshold",
            "bonus",
            "inclusive",
            "local",
            "acquisition",
            "update",
        }
        and len(set(roles.values())) == len(roles),
        "incomplete basis",
    )
    rules = {role: cite(k) for role, k in roles.items()}
    for key in ("threshold", "bonus"):
        require(
            rules[key].get("mechanics")
            == dict(level_basis="total_character_level", table=root),
            "total axis",
        )
    require(
        rules["local"].get("mechanics")
        == dict(level_basis="new_level_in_selected_class"),
        "source axis",
    )
    require(
        canonical(rules["inclusive"].get("mechanics"))
        == canonical(dict(table=root, threshold_is_inclusive=True)),
        "threshold basis",
    )
    totals = cite(root)
    require(totals["progression_witness"]["axis"] == "total", "wrong aggregate table")
    columns = spec["columns"]
    require(
        set(columns) == {"bonus", "threshold"}
        and totals["progression_witness"]["columns"][1:]
        == [columns["threshold"], columns["bonus"]],
        "aggregate labels",
    )
    levels = []
    for row in table(graph, root).values():
        xp = row[columns["threshold"]]
        bonus = row[columns["bonus"]]
        require(
            isinstance(xp, str)
            and isinstance(bonus, str)
            and xp.replace(",", "").isdigit()
            and ("," not in xp or format(int(xp.replace(",", "")), ",") == xp)
            and bonus.startswith("+")
            and bonus[1:].isdigit(),
            "non-numeric advancement",
        )
        threshold = int(xp.replace(",", ""))
        require(
            threshold > levels[-1]["threshold"] if levels else threshold == 0,
            "non-increasing thresholds",
        )
        levels.append(dict(threshold=threshold, bonus=int(bonus)))
    tracks = {}
    owners = set()
    require(len(sources) == spec["count"] and levels, "rank domain")
    for key in sorted(sources):
        require(
            cite(key).get("definition_witness", {}).get("family") == "class",
            "source ownership",
        )
        k = one(graph.links(key, "uses_progression"), "progression link")
        header = cite(k)["progression_witness"]
        require(
            k not in owners
            and graph.nodes[k].get("feature_index", {}).get("job") == key
            and header["axis"] == "class"
            and header["count"] == len(levels)
            and header["columns"][1] == columns["bonus"],
            "source table",
        )
        owners.add(k)
        rows = []
        for rank, row in table(graph, k).items():
            require(
                row[columns["bonus"]] == "+" + str(levels[rank - 1]["bonus"]),
                "bonus mismatch",
            )
            rows.append({c: row[c] for c in header["columns"][2:]})
        tracks[key] = dict(table=k, rows=rows)
    port = dict(aggregate=spec["aggregate"], levels=levels, tracks=tracks)
    entry = compile_entry(graph, root, tracks, cite)
    if entry is not None:
        port["entry"] = entry
    pools = compile_pools(graph, root, tracks, cite, table)
    if pools is not None:
        port["pools"] = pools
    choices = compile_choices(graph, root, port, cite)
    changes = change_rules(graph, root, choices, cite)
    if changes is not None:
        choices["changes"] = changes
    if choices is not None:
        port["selection"] = choices
    branches = compile_branches(graph, root, tracks, cite)
    if branches is not None:
        port["branches"] = branches
    increments = growth(graph, root, tracks, cite)
    if increments is not None:
        port["growth"] = increments
    saves = training(graph, root, tracks, cite)
    if saves is not None:
        port["training"] = saves
    limits = allowances(graph, root, tracks, cite)
    if limits is not None:
        port["allowances"] = limits
    evidence = dict(roles=roles, root=root, refs=refs)
    return dict(
        schema=SCHEMA,
        ports=dict(progression=port),
        held=[],
        proof=digest(canonical([port, evidence])),
    )
