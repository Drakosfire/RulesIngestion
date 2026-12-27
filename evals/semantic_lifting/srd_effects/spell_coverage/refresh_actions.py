"""Render the cumulative H4 view from the verified report without a replay."""

import csv
import json
import sys
from collections import Counter
from hashlib import sha256
from pathlib import Path

ROOT = Path(__file__).resolve().parent
HISTORY = ROOT.parent / "composition"
REPORT = "e78bede902d0cb4a22d17ba8cd12238d30d133d58a2d59b57a6d6eaebb645332"


def read(path, pin):
    data = path.read_bytes()
    if sha256(data).hexdigest() != pin:
        raise ValueError("changed evidence " + path.name)
    return data.decode()


def load(path, pin):
    return {r["spell"]: r for r in csv.DictReader(read(path, pin).splitlines())}


def catalog(report):
    arms = json.loads(read(report, REPORT))["arms"]
    before, after = arms["entry"], arms["binding"]
    pins = json.loads((HISTORY / "foundation/action_links.json").read_text())["freeze"]
    rows = load(ROOT / "results/composition.csv", pins["catalog"])
    closure = load(ROOT / "results/closure.csv", pins["closure"])
    review = load(
        HISTORY / "remaining/catalog.csv",
        "1d7fdab7aa06be94428ca2700088909f5d5e1b01914d80cd97c305d8306fc8d8",
    )
    gaps = {
        "spell_" + key: text
        for key, text in (
            line.split("|")
            for line in (ROOT / "attack-gaps.psv").read_text().splitlines()
        )
    }
    prior = {
        "spell_invisibility": "foundation",
        "spell_blindness_deafness": "save_grants",
        "spell_phantasmal_killer": "linked",
    }
    if len(rows) != 339 or set(before["holds"]) - set(after["holds"]) != {
        "spell_vampiric_touch"
    }:
        raise ValueError("wrong population")
    for key, row in rows.items():
        reason = after["holds"].get(key, "")
        program = after["programs"].get(key, "")
        route = (
            "component" if reason and program else "complete" if program else "outside"
        )
        status = row["status"]
        proof = "composition"
        if key in prior:
            status, proof = "constructed", prior[key]
        elif key == "spell_vampiric_touch":
            status, proof = "constructed", "action_links"
        elif key == "spell_sunburst":
            status, proof = "partial", "linked"
        gap = ""
        if status == "held":
            gap = gaps.get(key, closure[key]["obligation"])
            if key in review:
                r = review[key]
                gap = r["required_composition"] + " " + r["remaining_behavior"]
        elif status == "partial":
            gap = (
                "Dispel spell-created darkness"
                if key == "spell_sunburst"
                else "Bind the factory target choice for the compiled lifecycle"
            )
        yield dict(
            spell=key,
            name=row["name"],
            pages=row["pages"],
            previous=row["status"],
            status=status,
            evidence=proof,
            linked_action=route,
            linked_sha256=program,
            linked_hold=reason,
            remaining=gap,
        )


if __name__ == "__main__":
    items = list(catalog(Path(sys.argv[1])))
    if Counter(r["status"] for r in items) != dict(constructed=55, partial=2, held=282):
        raise ValueError("disposition drift")
    writer = csv.DictWriter(sys.stdout, fieldnames=list(items[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(items)
