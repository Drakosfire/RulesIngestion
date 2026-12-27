from scripts.common_replay import proposals


def test_only_selected_action_counts_once():
    q = dict(
        answers=[],
        snapshot=dict(
            review=dict(grant=dict(action="selected"), effects=["incidental"])
        ),
    )
    result = {"status": "proposal"}
    assert proposals(
        [(q, result), (q, {"status": "ask"}), ({"settle_damage": {}}, result)]
    ) == {"selected": 1}
