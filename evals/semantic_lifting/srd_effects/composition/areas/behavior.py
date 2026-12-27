"""Independent observations. Supply facts and rolls, keep expectations out of Rust."""

import json
from copy import deepcopy
from pathlib import Path
from semantic_lifting.reviewed import canonical, digest, require
from scripts.common_replay import batch
from ..contributions.behavior import read

HERE = Path(__file__).resolve().parent


def request(k, case, level):
    caster = "c"
    actors = {
        id: dict(
            actor={"scope": "character"},
            immunities=[],
            focus="old",
            state=dict(
                target=id, hp=60, maximum=60, temporary=0, defenses=[], adjustments=[]
            ),
        )
        for id in ["a", "b", "c", "d"]
    }
    for who, attrs in case.get("actors", {}).items():
        for field, value in attrs.items():
            if field in actors[who]["state"]:
                actors[who]["state"][field] = value
            else:
                actors[who][field] = value
    selected = case.get("selected", [])
    mode = case.get("mode", "action")
    slot = case.get("slot", 0 if mode == "ritual" else level)
    casting = dict(
        mode=mode, began=0, turn="current", actor=caster, can_act=True, available=True
    )
    length = case.get("progress")
    if length is not None:
        casting["progress"] = [
            dict(
                turn=str(i),
                tick=i,
                actor=caster,
                source="z",
                magic=True,
                maintained=True,
            )
            for i in range(length)
        ]
        if "break" in case:
            casting["progress"][-1][case["break"]] = False
    casting.update(case.get("casting", {}))
    q = dict(
        action=k,
        caster=caster,
        target="a",
        cast="z",
        slot=slot,
        eligible=True,
        revision=1,
        expected=1,
        grant=dict(
            action=k,
            actor=caster,
            level=level,
            usage="spell_slots" if level else "cantrip",
            dc=14,
            pools={str(slot): 2},
            prepared=case.get("prepared", True),
        ),
        ledger=dict(
            turn_spends=0, authorized_pools=[str(slot)], remaining={str(slot): 2}
        ),
        turn=0,
        start=case.get("elapsed", length or 0),
        actors=actors,
        origin=dict(feet=30, visible=True) | case.get("origin", {}),
        members=[x["actor"] for x in selected],
        selected=selected,
        casting=casting,
    )
    q["events"] = [
        dict(source="z", actor="a", tick=q["start"], turn=0, owner=caster, id=str(i))
        | e
        for i, e in enumerate(case.get("events", []))
    ]
    return deepcopy(q | case.get("input", {}))


def check(p, key, program, name, alias, cases):
    qs = [request(key, x, program["level"]) for x in cases]
    a = batch(p, {key: program}, cases=qs)
    renamed = [q | dict(action=name, grant=q["grant"] | dict(action=name)) for q in qs]
    b = batch(p, {name: alias}, cases=renamed)
    require(canonical(a) == canonical(b), "identity dependence")
    for i, (q, answer, case) in enumerate(zip(qs, a, cases, strict=True)):
        label = f"{key} case {i}"
        expected = case.get("expect", {})
        status = case.get("status", "settled" if expected else "hold")
        require(
            answer["status"] == status,
            f"{label}: got {answer['status']} expected {status}",
        )
        if status == "hold":
            require(answer == {"status": "hold"}, label + " partial")
        elif status == "settled":
            spent = 0 if q["casting"]["mode"] == "ritual" else 1
            require(answer["payment"]["spent"] == spent, label + " slot")
            if spent:
                require(
                    answer["payment"]["remaining"] == 1
                    and answer["payment"]["slot"] == q["slot"],
                    label + " balance",
                )
        for path, want in expected.items():
            got = read(answer, path)
            require(
                canonical(got) == canonical(want), f"{label} {path} {got!r} != {want!r}"
            )
    return dict(
        accepted=sum(x["status"] == "settled" for x in a),
        refused=sum(x["status"] == "hold" for x in a),
        relabeled=len(a),
        trace=digest(canonical(a)),
    )


def exercise(p, rows, other, ids, options, fresh, stage):
    data = json.loads((HERE / "examples.json").read_bytes())
    inputs = data["areas"]
    if stage == "transfer":
        extra = json.loads((HERE / "additional.json").read_bytes())
        require(len(extra) == 6 and inputs.keys().isdisjoint(extra), "transfer cohort")
        for k in sorted(extra.keys() - fresh):
            print("held", k)
        inputs.update({k: v for k, v in extra.items() if k in fresh})
    require(inputs.keys() == fresh, "reviewed spells")
    timing = {}
    for k, tests in data["timing"].items():
        timing[k] = check(p, k, options[k], ids[k], options[k], tests)
    results = {}
    for k in sorted(inputs):
        tests = inputs[k]
        sample = tests[0]
        for field, value in dict(
            expected=0, eligible=False, members=["missing"], slot=10
        ).items():
            tests.append(
                sample | {"input": {field: value}, "expect": {}, "status": "hold"}
            )
        record = check(
            p, k, rows[k]["program"], ids[k], other[ids[k]]["program"], tests
        )
        require(record["accepted"] >= 2 and record["refused"] >= 5, "test coverage")
        results[k] = record
    return (
        results,
        timing,
        dict(
            timing_cases=sum(x["relabeled"] for x in timing.values()),
            **{
                k: sum(v[k] for v in results.values())
                for k in ("accepted", "refused", "relabeled")
            },
        ),
    )
