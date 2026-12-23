import csv
import json
from collections import Counter
from copy import deepcopy

import pytest

from scripts.projection_probe import indexed
from scripts.spell_projection import DATA, compare, inventory, rebuild
from semantic_lifting.reviewed import Review, digest
from semantic_lifting.srd_program import Slice


def test_graph_view_preserves_roles_and_ambiguous_links():
    graph = Slice(
        {},
        [
            {"subject": "s", "predicate": "p", "object": "x", "role": "a"},
            {"subject": "s", "predicate": "p", "object": "y", "role": "a"},
            {"subject": "s", "predicate": "p", "object": "z", "role": "b"},
            {"subject": "s", "predicate": "p", "object": "n"},
            {"subject": "other", "predicate": "p", "object": "x"},
        ],
        {},
    )
    view = indexed(graph)
    for role in (None, "a", "b", "absent"):
        assert graph.links("s", "p", role) == view.links("s", "p", role)


def test_discovery_can_add_unreleased_routes_but_not_mutate_a_control():
    row = {"id": "opaque", "steps": [{"sides": 12}], "proof": {"owner": ["unit"]}}
    control = deepcopy(row)
    control["steps"][0]["program"] = "bound"
    book = {"decision": {"routes": [control]}}
    found = {
        "opaque": ({"damage": row}, {}),
        "additional": ({"attack": {"id": "additional"}}, {}),
    }
    assert compare(found, {"factory": book}) == {"opaque": "factory"}
    assert json.loads(rebuild(book, found)) == book
    row["proof"] = {}
    with pytest.raises(Review, match="proof drift"):
        compare(found, {"factory": book})
    with pytest.raises(Review, match="artifact differs"):
        rebuild(book, found)
    found["opaque"] = ({}, {"damage": "missing"})
    assert compare(found, {"factory": book}) == {"opaque": "lost"}


def test_portfolio_and_release_boundaries():
    path = DATA / "projection.csv"
    assert (
        digest(path.read_bytes())
        == "0393c11b85dc734c3572ae6e021bb5a8731861e058c3feddac97b7bbeb80b143"
    )
    with path.open() as source:
        rows = list(csv.DictReader(source))
    with (DATA.parent / "spell_coverage/results/spells.csv").open() as source:
        baseline = list(csv.DictReader(source))
    keys = {r["spell"]: r for r in rows}
    assert len(rows) == len(inventory(keys, baseline)) == 339
    assert Counter(r["status"] for r in rows) == {
        "attack": 3,
        "damage": 3,
        "lifecycle": 1,
        "initial only": 1,
        "lifecycle only": 1,
        "held": 330,
    }
    assert {r["spell"] for r in rows if r["control"]} == {
        r["spell"] for r in rows if r["route_sha256"]
    }
    assert sum(int(r["attack_catalog"]) for r in rows) == 3
    assert sum(r["attack_hold"].startswith("unsupported ") for r in rows) == 18
    with pytest.raises(Review, match="inventory drift"):
        inventory(keys, baseline[:-1] + baseline[:1])
