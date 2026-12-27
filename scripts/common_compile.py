"""Qualify the common schema before any runtime comparison."""

from scripts.common_gold import cohort
from scripts.common_scan import REVISION
from scripts.lifecycle_build import renamed
from semantic_lifting.common_program import compile_all
from semantic_lifting.gold_space import read_gold
from semantic_lifting.reviewed import require, canonical
from semantic_lifting.srd_program import Slice


def opaque(graph, ids):
    names = {k: f"opaque-{i}" for i, k in enumerate(ids)}
    copy = renamed(graph, names)
    labels = {
        graph.nodes[k]["name"]: v for k, v in names.items() if "name" in graph.nodes[k]
    }
    for alias in names.values():
        copy.nodes[alias]["name"] = alias
    for key, node in graph.nodes.items():
        if "membership_roles" in node or node.get("columns", [])[:1] == ["Spell"]:
            col = node["columns"].index(node.get("identity_column", "Spell"))
            for a, b in zip(node["rows"], copy.nodes[key]["rows"], strict=True):
                if a[col] in labels:
                    b[col] = labels[a[col]]
    return names, copy


def qualify(paths, out):
    graph, units = read_gold(paths["revision"].read_bytes(), REVISION)
    programs, holds = compile_all(graph, units)
    baseline = cohort(paths["catalog"], paths["prior"], paths["bundle"])
    require(sorted(holds) == baseline["ids"], "inventory")
    complete = sorted(k for k, r in programs.items() if not r["program"]["held"])
    require(
        complete == baseline["constructed"],
        "identity changes: " + str(set(complete) ^ set(baseline["constructed"])),
    )
    partial = programs.keys() - set(complete)
    require(partial == {"spell_sunburst"}, "component")
    aliases, other = opaque(graph, sorted(holds))
    alt, _ = compile_all(other, units)
    expected = renamed(
        Slice({k: r["program"] for k, r in programs.items()}, [], {}), aliases
    ).nodes
    actual = {k: r["program"] for k, r in alt.items()}
    require(
        canonical(expected) == canonical(actual),
        "identity-dependent: "
        + str([k for k, v in aliases.items() if expected.get(v) != actual.get(v)]),
    )
    return dict(
        revision=REVISION,
        rows=programs,
        holds={k: v for k, v in holds.items() if k not in complete},
    ), dict(
        roots=len(holds),
        baseline=len(baseline["previous"]),
        complete=len(complete),
        component=len(partial),
        renamed=len(alt),
    )
