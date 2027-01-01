"""Unrelated labels and two independent owners with different restoration clocks."""

import pytest
from semantic_lifting.rank_accounts import derive
from semantic_lifting.reviewed import Review, Slice


def example():
    nodes, edges, tracks, lanes = {}, [], {}, {}
    for owner, event in (("pilot", "dock"), ("scout", "sunset")):
        source, table = owner + "_source", owner + "_table"
        nodes[source] = dict(
            mechanics=dict(
                resource=owner + "_energy",
                refresh=[event],
                restores_all_expended=True,
                casts_at_slot_level=True,
                slot_count_column="uses",
                common_level_column="band",
            )
        )
        edges.extend(
            [
                dict(subject=owner, predicate="pool_independent", object=source),
                dict(subject=source, predicate="pool_local_schedule", object=table),
                dict(
                    subject=source,
                    predicate="feature_evidence_for",
                    object=owner,
                    rank=1,
                ),
            ]
        )
        tracks[owner] = dict(table=table)
        lanes[owner] = dict(count="uses", tier="band")
    return Slice(nodes, edges, {}), dict(tracks=tracks, pools=dict(independent=lanes))


def test_distinct_resources_keep_their_events():
    g, ranks = example()
    actual, _ = derive(g, ranks)
    assert actual == {
        "pilot": dict(resource="pilot_energy", recover={"dock": "full"}),
        "scout": dict(resource="scout_energy", recover={"sunset": "full"}),
    }


@pytest.mark.parametrize(
    "patch",
    [
        dict(refresh=[]),
        dict(refresh=["same", "same"]),
        dict(refresh=[None]),
        dict(resource="scout_energy"),
        dict(resource="bad:key"),
        dict(restores_all_expended=1),
        dict(slot_count_column="band"),
    ],
)
def test_ambiguous_or_missing_terms(patch):
    g, ranks = example()
    g.nodes["pilot_source"]["mechanics"].update(patch)
    with pytest.raises(Review):
        derive(g, ranks)
