from hashlib import sha256
import json
import pytest
from scripts.common_gold import reconcile
from scripts.common_study import DIRECTORY
from semantic_lifting.reviewed import Review
from semantic_lifting.srd_program import Slice
from semantic_lifting.gold_space import project_gold, read_gold


def test_conflicts_are_not_last_writer_wins():
    g = Slice({"a": {"id": "a", "on": True}, "b": {"id": "b"}}, [], {})
    edge = dict(subject="a", predicate="uses", object="b")
    patch = dict(nodes=[dict(id="a", on=True, level=2)], edges=[edge])
    merged = reconcile(g, patch)
    assert g.edges == [] and "level" not in g.nodes["a"]
    assert reconcile(merged, patch).edges == [edge]
    for broken in [
        dict(patch, nodes=[dict(id="a", on=1)]),
        dict(patch, edges=[dict(edge, object="missing")]),
    ]:
        with pytest.raises(Review):
            reconcile(g, broken)


def test_locator_is_neither_a_node_nor_evidence():
    g = Slice(
        {"a": {"id": "a"}},
        [dict(subject="a", predicate="located_by", object="pdf:page")],
        {},
    )
    raw = project_gold(g, {}, release="a" * 64, overlays=[])
    result, _ = read_gold(raw, sha256(raw).hexdigest())
    assert result.edges == g.edges and not result.evidence


def test_starting_catalog_is_frozen():
    plan = json.loads((DIRECTORY / "h4-common-gold.json").read_bytes())
    catalog = DIRECTORY.parents[1] / "spell_coverage/results/actions.csv"
    assert sha256(catalog.read_bytes()).hexdigest() == plan["freeze"]["catalog"]
