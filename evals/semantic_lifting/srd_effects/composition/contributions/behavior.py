"""Expectations describe observations only. No projected state enters a request."""

from copy import deepcopy
import json
from pathlib import Path
from semantic_lifting.reviewed import canonical, digest, require
from scripts.common_replay import batch

HERE = Path(__file__).resolve().parent


def request(key, base, case):
    slot = case.get("slot", base["level"])
    rows = case.get("targets", base["targets"])
    actors = {}
    for who in ("c", "a", "b", "d", "enemy", "ally"):
        actors[who] = dict(
            type="Humanoid",
            dead=False,
            conditions=[],
            immunities=[],
            state=dict(
                target=who, hp=60, maximum=60, temporary=0, defenses=[], adjustments=[]
            ),
        )
    for who, data in case.get("actors", {}).items():
        for field, value in data.items():
            if field in actors[who]["state"]:
                actors[who]["state"][field] = value
            else:
                actors[who][field] = value
    grant = dict(
        actor="c",
        action=key,
        level=base["level"],
        usage="spell_slots" if base["level"] else "cantrip",
        pools={str(slot): 2},
        dc=14,
        casting_modifier=4,
    )
    events = [
        dict(id=str(i), tick=1, actor="a") | event
        for i, event in enumerate(case.get("events", []))
    ]
    q = dict(
        action=key,
        caster="c",
        target=rows[0]["actor"],
        allies=["ally"],
        slot=slot,
        grant=grant,
        actors=actors,
        revision=1,
        expected=1,
        eligible=True,
        cast="new",
        start=0,
        events=events,
        concentration="old",
        selected=rows,
        ledger=dict(
            turn_spends=0, authorized_pools=[str(slot)], remaining={str(slot): 2}
        ),
    )
    if "material" in base:
        q["material"] = base["material"]
    return deepcopy(q | case.get("input", {}))


def read(row, path):
    for field in path.split("."):
        row = row[int(field)] if isinstance(row, list) else row[field]
    return row


def qualify(p, program, other, key, name, cases):
    inputs = []
    expected = []
    for case in cases["scenarios"]:
        inputs.append(request(key, cases, case))
        expected.append(case.get("expect"))
    sample = next(q for q, expect in zip(inputs, expected, strict=True) if expect)
    for field, wrong in (
        ("expected", 0),
        ("eligible", False),
        ("slot", 10),
        ("selected", []),
        ("grant", dict(sample["grant"], actor="other")),
    ):
        inputs.append(sample | {field: wrong})
        expected.append(None)
    a = batch(p, {key: program}, cases=inputs)
    aliases = [
        q | dict(action=name, grant=dict(q["grant"], action=name)) for q in inputs
    ]
    b = batch(p, {name: other}, cases=aliases)
    require(canonical(a) == canonical(b), "identity-dependent behavior")
    for i, (q, result, expect) in enumerate(zip(inputs, a, expected, strict=True)):
        label = f"{key} case {i}"
        if expect is None:
            require(result == {"status": "hold"}, label + " did not refuse")
            continue
        require(result["status"] == "settled", label + " did not settle")
        cost = (
            {"spent": 0}
            if cases["level"] == 0
            else dict(spent=1, remaining=1, slot=q["slot"])
        )
        if "material" in cases:
            cost["consume"] = cases["material"]["id"]
        require(result["payment"] == cost, label + " payment")
        for path, value in expect.items():
            got = read(result["result"], path)
            require(
                canonical(got) == canonical(value),
                f"{label} {path}: {got!r} != {value!r}",
            )
    accepted = sum(bool(e) for e in expected)
    require(accepted >= 2 and len(expected) - accepted > 5, "test coverage")
    return dict(
        accepted=accepted,
        refused=len(expected) - accepted,
        relabeled=len(a),
        trace=digest(canonical(a)),
    )


def validate(p, rows, other, ids, fresh, stage):
    cases = json.loads((HERE / "examples.json").read_bytes())
    if stage == "transfer":
        extra = json.loads((HERE / "withheld.json").read_bytes())
        require(cases.keys().isdisjoint(extra) and len(extra) >= 2, "holdouts")
        cases.update(extra)
    require(
        cases.keys() == fresh,
        "unreviewed transfer " + str(sorted(fresh ^ cases.keys())),
    )
    results = {
        k: qualify(p, rows[k]["program"], other[ids[k]]["program"], k, ids[k], cases[k])
        for k in sorted(cases)
    }
    return results, {
        field: sum(r[field] for r in results.values())
        for field in ("accepted", "refused", "relabeled")
    }
