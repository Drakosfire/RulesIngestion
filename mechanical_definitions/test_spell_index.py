from hashlib import sha256
import json
import os
from pathlib import Path

import pytest

from mechanical_definitions.spell_index import export, pinned


def test_reject_changed_source(tmp_path):
    path = tmp_path / "book"
    path.write_bytes(b"changed")
    with pytest.raises(ValueError, match="revision"):
        pinned(path, "0"*64)


def test_local_spell_index():
    if "LOCAL_PHB" not in os.environ:
        pytest.skip("requires licensed book and retained SRD assembly")
    data = export(Path(os.environ["LOCAL_PHB"]).parent)
    assert len(data["anchors"]) == 362
    assert len({s["name"] for s in data["spells"]}) == len(data["spells"]) == 339
    for name, page in (("Hex", 285), ("Summon Fey", 326), ("Misty Step", 299)):
        assert data["anchors"][sha256(name.lower().encode()).hexdigest()]["page"] == page
    assert data["schema"] == "spell-index.v2"
    mist = data["anchors"][sha256(b"misty step").hexdigest()]
    assert "30 feet" in mist["description"] and mist["grantPage"] == 159
    assert "reaction" in mist["grants"]["Misty Escape"]
    assert sum("grants" in row for row in data["anchors"].values()) == 1
    spells = {r["name"]: r for r in data["spells"]}
    assert "Summon Fey" not in spells
    assert spells["Hex"]["page"] == 140
    assert "1d6 Necrotic" in spells["Hex"]["text"]
    assert all("Component" in row["text"] for row in data["spells"])
    encoded = json.dumps(data, sort_keys=True, ensure_ascii=False, separators=(",", ":"))+"\n"
    assert sha256(encoded.encode()).hexdigest() == "6886e124325e3769e1070b0c417bc69568b107d829c92b5332e8b97a2484db07"


def test_staged_save():
    from mechanical_definitions.spell_index import PHB
    card = json.loads(Path(__file__).with_name("sleep.json").read_text())
    assert card["source"] == PHB
    assert card["pool"]["capacity"] == 2 and card["pool"]["level"] == 3
    assert card["initial"] == "Incapacitated" and card["final"] == "Unconscious"
    assert card["repeat"] == "target.end" and card["rounds"] == 10
    assert card["ends_on_damage"] and card["concentration"]
    if "LOCAL_PHB" in os.environ:
        import pymupdf
        with pymupdf.open(stream=pinned(Path(os.environ["LOCAL_PHB"]), PHB), filetype="pdf") as book:
            for page, heading in zip(card["pages"], ("Short or Long Rest", "Archfey Spells", "Sleep\nLevel 1")):
                assert heading in book[page-2].get_text()
