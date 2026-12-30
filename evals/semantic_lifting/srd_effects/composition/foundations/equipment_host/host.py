"""Drive real equipment projections from independent published reference facts."""

from pathlib import Path
from uuid import UUID
import json
import re
import sys
from tests.test_equipment_recognition import WEAPONS, printed, rec, resolve
from tests.test_equipment_selection import advance, selected
from tests.test_item_actions import setup
from apps.live_control_server.services import (
    combat_items as c,
    equipment_selection as training,
)


from hashlib import sha256

trace = sha256()


def observe(value):
    trace.update(
        json.dumps(value, sort_keys=True, separators=(",", ":")).encode() + b"\n"
    )


def require(ok, where):
    if not ok:
        raise ValueError(where)


def trial(saved, attempt, operation, key, units, expected, result):
    draft, debit, n, activation = result
    require(
        (debit["key"], n, activation) == (key, units, operation), "stock or activation"
    )
    after = advance(saved, draft)
    actor = next(a for a in after.draft.entities if a.id == attempt.target)
    require(
        actor.hp == expected and after.draft.last_cast.cast == attempt.cast,
        "hp or receipt",
    )
    costs = [i for i in after.draft.expenditures if i.event == str(attempt.cast)]
    require(costs and not any(t.voided for t in costs), "missing expenditure")
    reverted = c.cast_commit.undo(after, attempt.cast)
    require(
        reverted.entities == saved.draft.entities
        and not (reverted.effects and reverted.effects.active)
        and not any(
            t.event == str(attempt.cast) and not t.voided for t in reverted.expenditures
        ),
        "undo",
    )
    observe(after.draft.model_dump(mode="json", by_alias=True))
    observe(reverted.model_dump(mode="json", by_alias=True))
    return after


def select(sheet, items, key, spec):
    options = spec["allowed"]
    keys = [key] + sorted(options.keys() - {key})[: spec["limit"] - 1]
    names = [options[k]["name"] for k in keys]
    choices = selected(sheet, names)
    require(choices == {k: options[k] for k in keys}, (key, sheet.classes))
    require(not selected(sheet, [names[0]] * len(names)), "duplicate accepted")
    training.apply(items, choices)


def exercise(ref, options, domain):
    name = ref["name"]
    key = rec.catalog()[0][rec.canonical(name)]
    spec = options[key]
    base, kind = ref["damage"].split()
    props = ref["properties"]
    ammo = re.search(r"; (\w+)\)", props)
    ranged = "Ranged" in ref["category"]
    modes = (
        ["ranged"]
        if ammo
        else ([] if ranged else ["melee"]) + (["thrown"] if "Thrown" in props else [])
    )
    require(
        modes and sorted(modes) == sorted(spec["modes"]),
        ("delivery", name, modes, spec),
    )
    dex = ranged or "Finesse" in props
    mod = 4 if dex else 3
    fixed = base.isdecimal()
    dice = 0 if fixed else int(base.split("d")[0])
    damage = base if fixed else base + f"+{mod}"
    line = f"{name} · +{mod + 2} · {damage} {kind}"
    gear = name + " (2)" + ("\n" + name + " " + ammo[1] + "s (12)" if ammo else "")
    cases = {}
    jobs = [job for job, spec in sorted(domain.items()) if key in spec["allowed"]]
    require(jobs, key)
    projected = set()
    for job in jobs:
        for mode in modes:
            for hit in [False, True]:
                saved, sheet, x, items = printed(gear, line)
                s = sheet.sheet
                s.classes = job.title() + " 1"
                s.level = 1
                s.proficiency = 2
                s.abilities = dict(str=16, dex=18)
                rec.recognize(items, sheet, [])
                match = items[0]["recognition"]
                require(
                    match["binding"]["definition"] == key
                    and match["binding"]["trained"],
                    key,
                )
                select(s, items, key, domain[job])
                mastery = match.get("mastery")
                projected.add(mastery)
                require(not mastery or mastery == ref["mastery"], key)
                attempt = c.Use.model_validate(
                    dict(
                        x.model_dump(exclude={"hands", "feet", "cast"}),
                        mode=mode,
                        cast=UUID(int=1),
                    )
                )
                answers = [[16 if hit else 1]] + ([[2] * dice] if hit and dice else [])
                outcome = resolve((saved, sheet, attempt, items), *answers)
                due = int(mode != "melee")
                expected = 12 - (int(base) if fixed else 2 * dice + mod) if hit else 12
                after = trial(
                    saved, attempt, "Action", items[-1]["key"], due, expected, outcome
                )
                if hit and mastery:
                    effects = after.draft.effects
                    require(
                        effects
                        and any(
                            e.name == mastery
                            or (
                                e.standard
                                and e.standard.kind == "light"
                                and training.light(items[0])
                            )
                            for e in effects.active
                        ),
                        ("missing consequence", key),
                    )
                cases[mode] = due
        require(len(projected) == 1, key)
    return key, dict(
        modes=cases, property=ref["mastery"], projected=mastery, domains=jobs
    )


def recovery(options):
    results = {}
    for key, spec in options.items():
        if spec["kind"] != "restore":
            continue
        results[key] = {}
        for grade, pool in spec["amounts"].items():
            for mode in ["drink", "administer"]:
                saved, sheet, x, items = setup()
                (item,) = [
                    i
                    for i in items
                    if i["reviews"][0]["observation"]["binding"]["definition"] == key
                ]
                item["reviews"][0]["observation"]["binding"]["grade"] = grade
                attempt = x.model_copy(
                    update=dict(
                        item=item["key"],
                        mode=mode,
                        feet=0 if mode == "drink" else 5,
                        target="a" if mode == "drink" else "b",
                        ammunition=None,
                        cast=UUID(int=1),
                    )
                )
                outcome = resolve((saved, sheet, attempt, items), [1] * pool["dice"])
                trial(
                    saved,
                    attempt,
                    "Bonus Action",
                    item["key"],
                    1,
                    min(22, 12 + pool["flat"] + pool["dice"]),
                    outcome,
                )
            results[key][grade] = 2
    return results


def main(path):
    # Allocate different but repeatable tick IDs in this isolated test process.
    from itertools import count

    ids = count(1000)
    c.cast_commit.uuid4 = lambda: UUID(int=next(ids), version=4)
    ask = c.attack_worker.ask

    def record(payload):
        observe(payload)
        return ask(payload)

    c.attack_worker.ask = record
    options = c.grants.options()
    table = json.loads((c.attack_worker.BUNDLE / "binding.json").read_bytes())[
        "selection"
    ]
    rows = dict(exercise(ref, options, table) for ref in WEAPONS)
    require(len(rows) == len(WEAPONS) == 38, "recognition")
    result = dict(
        weapons=rows,
        restore=recovery(options),
        light=sorted(k for k, v in options.items() if v["kind"] == "light"),
    )
    result["trace"] = trace.hexdigest()
    path.write_text(json.dumps(result, sort_keys=True, indent=2) + "\n")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
