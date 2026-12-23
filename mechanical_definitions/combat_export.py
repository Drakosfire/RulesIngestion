"""Release the reviewed H5 attack cohort alongside unchanged H4 pins."""

import json
import sys
from pathlib import Path

from mechanical_definitions.spell_index import pinned, sha256

PINS = {
    "attacks": "02ee247612b820b781cd9458525428e4157f4c3809f213d6833b7b0f1b555e6d",
    "subscriptions": "1aef593a0d03085dac2750ff7ae9dd92ec4f3bb7073938dc8eb1558102a77df5",
    "allocation": "741159dfd4298ac15a2e0e2c38fc9ff0074b678c464107b9ebc62c982b09fe3a",
    "life": "fc6134bb68518b64c4748c817650c0c0d8cdf6045deb33fc75037de8bf949678",
    "selectors": "d7c1b0d2d86260f9f71157661d8f99d2e117093bd2b8236c134df824827fc9d6",
    "interactions": "935ee423cc52d8b2406ecf8f2f0056f6cd63c7966d485697e8a983fde85109a2",
}


def export(source, index, out):
    book = json.loads(
        pinned(
            index, "6886e124325e3769e1070b0c417bc69568b107d829c92b5332e8b97a2484db07"
        )
    )
    payload = {}
    for key, pin in PINS.items():
        raw = (source / (key + ".json")).read_bytes()
        art = json.loads(raw)
        if (
            art.pop("canonical_sha256") != pin
            or sha256(
                json.dumps(
                    art, ensure_ascii=False, sort_keys=True, separators=(",", ":")
                ).encode()
            ).hexdigest()
            != pin
        ):
            raise ValueError("Unreviewed decision")
        payload[key] = raw
    rows = []
    for route in json.loads(payload["attacks"])["decision"]["routes"]:
        spec = route["steps"][0]
        name = route["id"].removeprefix("spell_").replace("_", " ").title()
        if spec["price"]:
            # Host qualification is intentionally narrower than graph scaling.
            (entry,) = [row for row in book["spells"] if row["name"] == name]
            if (
                spec["level"] != 2
                or spec["price"] != 1
                or spec["limit"] != 1
                or spec["growth"]["basis"] != "slot"
                or entry["page"] != 159
                or entry["text"].splitlines()[0]
                != "Level 2 Evocation (Sorcerer, Wizard)"
            ):
                raise ValueError("Review the paid attack and grant")
            rows.append(
                dict(
                    action=route["id"],
                    name=name,
                    type=spec["kind"],
                    reference=f"SRD 5.2.1 {entry['page']}",
                    source="wizard",
                    ability="Intelligence",
                    slots=[2, 3],
                )
            )
            continue
        anchor = book["anchors"][sha256(name.lower().encode()).hexdigest()]
        if anchor["level"] != 0 or not any(s["name"] == name for s in book["spells"]):
            raise ValueError("Ambiguous source")
        rows.append(
            {
                "action": route["id"],
                "name": name,
                "reference": f"PHB-2024 {anchor['page']}",
                "type": spec["kind"],
                "feature": spec["feature"],
                "ability": spec["ability"],
                "source": spec["source"],
            }
        )
    if len(rows) != 3:
        raise ValueError("Release cohort changed")
    out.mkdir(exist_ok=False)
    for key, raw in payload.items():
        (out / (key + ".json")).write_bytes(raw)
    (out / "catalog.json").write_text(
        json.dumps(
            {"ruleset": "srd-5.2.1", "pin": PINS["attacks"], "rows": rows}, indent=2
        )
        + "\n"
    )


if __name__ == "__main__":
    export(*map(Path, sys.argv[1:]))
