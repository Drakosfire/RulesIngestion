"""Project class-owned slots and total-level proficiency independently."""

import json
import sys
from pathlib import Path

from mechanical_definitions.class_grants import unique
from mechanical_definitions.origin_grants import export as origins
from mechanical_definitions.combat_export import native
from scripts.lifecycle_build import successor
from scripts.projection_probe import indexed
from semantic_lifting.decision_graph import project
from semantic_lifting.reviewed import canonical, digest, require

PIN = "5fa4ee2ee4f08adedadd223d4f1616fdb3d6b02a4084b5531178fb15ae5c4859"
BASE = "f07efc462748920d62b90423b5d5f9878ef39b653ef6cc3c29266f48d34fb5bf"


def ranks(table):
    rows = table["rows"]
    require([int(row[0]) for row in rows] == list(range(1, 21)), "rank coverage")
    return rows


def pools(table):
    columns = table["slot_columns"]
    require(
        [table["columns"][i] for i in columns]
        == [f"Spell Slots Level {i}" for i in range(1, 10)],
        "slot columns",
    )
    result = {}
    for row in ranks(table):
        caps = [0 if row[i] == "-" else int(row[i]) for i in columns]
        require(
            0 < caps[0] <= 9
            and all(0 <= v <= 9 for v in caps)
            and not any(a == 0 and b > 0 for a, b in zip(caps, caps[1:])),
            "capacities",
        )
        result[row[0]] = {str(i): v for i, v in enumerate(caps, 1) if v}
    return result


def policy(graph, root):
    rule = unique(graph, root, "class_slot_rule")
    cls = unique(graph, rule, "slot_provider")
    table = unique(graph, rule, "slots_by_class_rank")
    require({cls, table} <= graph.links(rule, "uses_concept"), "slot evidence")
    other = unique(graph, root, "noncasting_progression")
    secondary = unique(graph, other, "progression_of")
    supported = graph.nodes[other]["noncasting_ranks"]
    require(
        cls != secondary
        and set(supported) <= {int(row[0]) for row in ranks(graph.nodes[other])},
        "noncasting ranks",
    )
    prof = unique(graph, root, "proficiency_rule")
    basis = graph.nodes[prof]["mechanics"]
    key = unique(graph, prof, "bonus_by_character_level")
    require(
        basis["level_basis"] == "total_character_level" and basis["table"] == key,
        "proficiency basis",
    )
    advancement = graph.nodes[key]
    for subject in (root, rule, cls, table, other, secondary, prof, key):
        refs = graph.links(subject, "supported_by")
        require(refs and refs <= graph.evidence.keys(), "progression evidence")
    return dict(
        caster=cls,
        other=secondary,
        ranks=supported,
        slots=pools(graph.nodes[table]),
        proficiency={
            row[0]: int(row[advancement["proficiency_column"]])
            for row in ranks(advancement)
        },
    )


def export(archive, overlay, bundle, pages):
    base = origins(archive, overlay.with_name("srd-origin-grants.json"), bundle, pages)
    require(digest(base) == BASE and digest(overlay.read_bytes()) == PIN, "mixed input")
    delta = json.loads(overlay.read_bytes())
    parent = native(archive, overlay.with_name("srd-poison-spray.json"))
    senses = json.loads(overlay.with_name("srd-sense-grants.json").read_bytes())
    release = successor(parent, dict(senses, parent=digest(parent), revision=34))
    graph = indexed(project(release, delta)[0])
    (root,) = [s for s, p, _ in delta["edges"] if p == "class_slot_rule"]
    return canonical(
        dict(
            json.loads(base),
            schema="mixed-grants-v1",
            progression=PIN,
            mixed=policy(graph, root),
        )
    )


if __name__ == "__main__":
    sys.stdout.buffer.write(export(*map(Path, sys.argv[1:])))
