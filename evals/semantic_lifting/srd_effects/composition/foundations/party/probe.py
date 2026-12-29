"""No network or saves. Project one fact-dependent operation per synthetic actor."""

import json
import sys

from apps.live_control_server.services import (
    action_economy,
    attack_worker,
    combat_cast,
    save_cast,
    standard_actions,
    standard_program,
)
from tests.test_item_actions import setup

rows = combat_cast._attack_catalog()["rows"] + save_cast.catalog()
results = {}


def screen(actor):
    # Mirror only the single-class source screen in combat_cast.bind. No accepted reading.
    answers = {}
    for grant in actor["grants"]:
        for section in ("cantrips", "prepared", "book_only"):
            for key in grant[section]:
                name = key.replace("_", " ")
                matches = [r for r in rows if r["name"] == name]
                job = actor["job"]
                caster = job.lower()
                if section == "book_only":
                    outcome = "book only"
                elif not matches:
                    outcome = "outside inspected cast lists"
                elif len(matches) != 1:
                    outcome = "reference required"
                elif grant["source"] != job:
                    outcome = "needs grant witness"
                else:
                    spec = matches[0]
                    direct = [
                        g
                        for g in spec["grants"]
                        if g["source"] == job and g["caster"] == caster
                    ]
                    ability = {"H": "cha", "I": "int", "W": "wis"}[grant["ability"]]
                    if direct:
                        if (
                            len(direct) != 1
                            or direct[0]["ability"].lower()[:3] != ability
                        ):
                            raise ValueError(name)
                        outcome = "class row"
                    else:
                        decision = attack_worker.ask(
                            {
                                "permission": dict(
                                    action=spec["action"],
                                    source=job,
                                    caster=caster,
                                    ability=ability,
                                    level=1,
                                    classes={caster: 1},
                                )
                            }
                        )
                        if decision.get("status") not in ("qualified", "hold"):
                            raise ValueError(decision)
                        outcome = "worker " + decision["status"]
                answers[grant["source"] + "/" + key] = outcome
    return answers


for actor in json.load(sys.stdin):
    saved, *_ = setup()
    row = saved.draft.entities[0]
    row.name = actor["name"]
    row.max_hp = actor["hp"]
    row.hp = actor["hp"]
    row.ac = actor["ac"]
    stats = dict(
        classes=actor["job"] + " 1",
        level=1,
        speed=str(actor["speed"]),
        proficiency=actor["pb"],
        abilities={
            k: actor["scores"][a]
            for k, a in zip(
                ("str", "dex", "con", "int", "wis", "cha"), "SDCIWH", strict=True
            )
        },
    )
    turn = action_economy.Turn(saved, row.id, stats, [], "party")
    menu = standard_actions.inspect(turn, row, stats, [])
    movement = menu["movement"]["speed"]
    result, price = standard_program.project("extend", dict(speed=movement))
    if (
        len(menu["roots"]) != 12
        or len(menu["forms"]) != 24
        or menu["grants"]
        or turn.reason(price)
        or turn.summary()["attacks"] != 1
        or result["value"] != actor["speed"]
    ):
        raise ValueError(actor["job"])
    results[actor["name"]] = dict(
        roots=len(menu["roots"]),
        forms=len(menu["forms"]),
        attacks=turn.summary()["attacks"],
        magic=screen(actor),
        dash=result["value"],
        price=price,
    )
print(json.dumps(results))
