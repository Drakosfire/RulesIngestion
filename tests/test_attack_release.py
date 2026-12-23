from hashlib import sha256

import pytest

from mechanical_definitions.combat_export import catalog_row
from semantic_lifting.reviewed import Review


def sample():
    return (
        {"name": "Opaque", "level": 0, "classes": ["warlock", "wizard"]},
        {
            "id": "root",
            "steps": [
                {
                    "op": "attack",
                    "kind": "Force",
                    "level": 0,
                    "price": 0,
                    "growth": {"basis": "character"},
                    "source": "warlock",
                    "ability": "Charisma",
                    "feature": "optional",
                }
            ],
        },
        {"spells": [{"name": "Opaque", "page": 42}], "anchors": {}},
    )


def test_profile_is_independent_of_feature_and_id():
    node, route, book = sample()
    book["anchors"][sha256(b"opaque").hexdigest()] = {"level": 0, "page": 12}
    row = catalog_row(node, route, book)
    assert row["action"] == "root" and row["references"] == [
        "SRD 5.2.1 42",
        "PHB-2024 12",
    ]
    grants = {g["source"]: g for g in row["grants"]}
    assert grants["Wizard"] == {
        "caster": "wizard",
        "source": "Wizard",
        "ability": "Intelligence",
    }
    assert grants["Warlock"]["feature"] == "optional"
    assert "feature" not in grants["Eldritch Invocations"]


def test_ambiguous_or_unsupported():
    node, route, book = sample()
    node["classes"] = ["unknown"]
    with pytest.raises(Review, match="unsupported"):
        catalog_row(node, route, book)
    book["spells"] *= 2
    with pytest.raises(ValueError):
        catalog_row(node, route, book)
    route["steps"][0].update(level=2, price=1, limit=1, growth={"basis": "slot"})
    node.update(level=2, classes=["wizard"])
    book["spells"].pop()
    assert catalog_row(node, route, book)["slots"] == [2, 3]
    route["steps"][0]["price"] = 2
    with pytest.raises(Review, match="pool"):
        catalog_row(node, route, book)
