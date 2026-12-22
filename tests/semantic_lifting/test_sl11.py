"""Synthetic profile fixtures with disjoint lists and changed numbers."""

from semantic_lifting.casting import resolve


def setup_cast():
    values = {
        ("preparation", "Scholar"): "section",
        ("requires_book", "section"): 1,
        ("book", "Scholar"): 2,
        ("list", "Scholar", 1, "Wind"): 1,
        ("list", "Scholar", 1, "Air"): 2,
        ("progress", "Scholar"): (3, 1, 2),
        ("class_ability", "Scholar"): "A",
        ("background", "past"): ("Bonus", "Other"),
        ("cantrips", "Bonus"): ("Other",),
        ("choices", "Bonus"): ("B",),
        ("always", "Bonus"): 1,
        ("separate",): True,
        ("list", "Other", 0, "X"): 3,
        ("list", "Other", 0, "Y"): 4,
        ("list", "Other", 1, "Wind"): 5,
        ("dc",): 10,
        ("modifier", 7): -2,
        ("modifier", 18): 4,
    }
    edges = {k: [(v, "id", ["locator"])] for k, v in values.items()}
    sheet = {
        "class": "scholar",
        "background": "past",
        "level": 1,
        "prepared": ["Wind"],
        "scores": {"A": 7, "B": 18},
        "spellbook": ["Wind", "Air"],
        "feat_choices": dict(ability="B", cantrips=["X", "Y"], spell="Wind"),
    }
    return edges, sheet


def test_distinct_lists_and_proofs():
    edges, sheet = setup_cast()
    edges[("dc",)].append((10, "duplicate", ["another"]))
    routes = resolve(edges, sheet, "Wind")
    assert [r["option"]["dc"] for r in routes.values()] == [11, 17]
    assert resolve(edges, sheet, "Air")["class"]["status"] == "inactive"
    del edges["list", "Other", 1, "Wind"]
    held = resolve(edges, sheet, "Wind")
    assert held["class"] == routes["class"]
    assert held["feat"]["status"] == "unresolved"
    assert held["feat"]["proof"][-1]["candidates"] == []


def test_independent_invalid_and_conflicting():
    edges, sheet = setup_cast()
    sheet["spellbook"] = ["Air", "Air"]
    routes = resolve(edges, sheet, "Wind")
    assert routes["class"]["outside_book"] == ["Wind"]
    assert routes["feat"]["status"] == "ready"
    edges["dc",].append((8, "another", ["loc"]))
    assert resolve(edges, sheet, "Wind")["feat"]["status"] == "unresolved"


def test_unsupported_and_invalid_choices():
    edges, sheet = setup_cast()
    sheet["feat_choices"]["cantrips"] = ["X", "X"]
    assert resolve(edges, sheet, "Wind")["feat"]["status"] == "invalid"
    assert all(
        r["status"] == "unresolved"
        for r in resolve(edges, dict(sheet, level=2), "Wind").values()
    )
