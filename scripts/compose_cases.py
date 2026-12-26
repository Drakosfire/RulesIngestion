"""Independent control expectations. Program identity is never read by the evaluator."""

import json
import os
import subprocess
from copy import deepcopy

from semantic_lifting.reviewed import canonical, digest, require

A, B, C, D, E = (
    "spell_spare_the_dying spell_ice_knife spell_greater_invisibility spell_death_ward spell_hellish_rebuke".split()
)


def actor(name, hp=40):
    return dict(
        ac=15,
        actor=dict(scope="character"),
        state=dict(
            target=name, hp=hp, maximum=40, temporary=0, defenses=[], adjustments=[]
        ),
    )


def case(name, base, slot=None):
    level = slot if slot is not None else base
    grant = dict(
        actor="a",
        action=name,
        level=base,
        usage="spell_slots" if base else "cantrip",
        attack=5,
        dc=15,
        pools={str(level): 3},
    )
    return dict(
        action=name,
        revision=10,
        expected=10,
        cast="g",
        eligible=True,
        caster="a",
        target="b",
        distance=15,
        touch=True,
        start=3,
        level=1,
        slot=level,
        grant=grant,
        ledger=dict(
            authorized_pools=[str(level)], remaining={str(level): 2}, turn_spends=0
        ),
        actors={"b": actor("b"), "c": actor("c")},
        events=[],
        independent=[],
    )


def event(i, kind, t=None, who="b", **data):
    return dict(
        id=str(i), tick=t if t is not None else i + 3, kind=kind, actor=who, **data
    )


def reaction():
    q = case(E, 1, 2)
    e = dict(
        id="damage1",
        revision=10,
        turn_start=4,
        trigger=dict(kind="damage_taken", source="b", recipient="a", taken=7),
    )
    snap = dict(
        revision=10,
        turn_start=4,
        cursor=5,
        processed=5,
        actor="a",
        creatures=["a", "b"],
        own_start=3,
        last_reaction=1,
        last_slot=1,
        can_react=True,
        open_event_digest=digest(canonical(e)),
        resolved=[],
        authorized_pools=["2"],
        remaining={"2": 2},
    )
    q.update(
        window=dict(
            snapshot=snap,
            event=e,
            sight=dict(creature="b", visible=True, distance_feet=60),
        ),
        saves={"b": dict(ability="Dexterity", total=15)},
        damage=[10, 9, 2],
    )
    return q


def run(programs, cases):
    cmd = [os.environ["COMPOSE_BIN"], os.environ["BB"], digest(canonical(programs))]
    data = canonical(dict(programs=programs, cases=cases))
    raw = subprocess.check_output(cmd, input=data)
    require(raw == subprocess.check_output(cmd, input=data), "non-deterministic replay")
    return json.loads(raw)


def replay(rows):
    programs = {k: r["program"] for k, r in rows.items()}
    ask = run(programs, [reaction()])[0]
    require(ask["status"] == "ask", "reaction prompt " + str(ask))
    cases = {}

    def add(label, q, **updates):
        require(label not in cases, "duplicate")
        cases[label] = deepcopy(dict(q, **updates))
        return cases[label]

    a = case(A, 0)
    a["actors"]["b"] = actor("b", 0)
    a["actors"]["b"]["actor"].update(successes=2, failures=2)
    for level, distance in [(1, 15), (5, 30), (11, 60), (17, 120)]:
        add(f"tier{level}", a, level=level, distance=distance)
        add(f"hold_distance{level}", a, level=level, distance=distance + 1)
    add("hold_alive", a, actors={"b": actor("b")})
    add("hold_dead", a)["actors"]["b"]["actor"] = dict(scope="character", dead=True)
    add(
        "recovery",
        a,
        events=[
            dict(tick=1, event=dict(recovery=dict(hours=2))),
            dict(tick=2, event=dict(elapse=dict(hours=2))),
        ],
    )
    add(
        "risk",
        a,
        events=[
            dict(tick=1, event=dict(damage=dict(kind="Cold", incoming=1, choices={}))),
            dict(tick=2, event=dict(start=dict(owner="b"))),
        ],
    )

    b = case(B, 1)
    b.update(
        face=1,
        damage=[4, 5],
        neighbors=[dict(id="c", distance=5)],
        saves={k: dict(ability="Dexterity", total=v) for k, v in zip("bc", [14, 15])},
    )
    add("miss", b)
    add("hit", b, face=10, hit=[7])
    add("critical", b, face=20, hit=[2, 7])
    high = add("growth", b, damage=[4, 5, 6])
    for k in ["slot", "grant", "ledger"]:
        high[k] = case(B, 1, 2)[k]
    add("hold_neighbor", b, neighbors=[dict(id="c", distance=6)])
    add("hold_duplicate", b, neighbors=[dict(id="b", distance=0)])
    add("hold_missing", b, saves={})
    add("hold_stale", b, revision=11)
    add("hold_spent", b)["ledger"]["turn_spends"] = 1

    c = case(C, 4)
    add(
        "visibility",
        c,
        events=[
            event(1, "attack", sees=False),
            event(2, "attack", sees=True),
            event(3, "check", 13, sees=False),
        ],
    )
    loss = [
        event(1, "concentration_end", who="a", cast="g"),
        event(2, "check", sees=False),
    ]
    add("loss", c, events=loss)
    add("sources", c, independent=["other"], events=loss)
    add("hold_touch", c, touch=False)
    add("hold_sight", c, events=[event(1, "check")])

    d = case(D, 4)
    drop = dict(proposed=0, priority_clear=True, **{"from": 6})
    add(
        "replace",
        d,
        events=[event(1, "drop_to_zero", **drop), event(2, "drop_to_zero", **drop)],
    )
    add(
        "negate",
        d,
        events=[
            event(1, "instant_death", damage=True),
            event(2, "instant_death", damage=False, priority_clear=True),
        ],
    )
    add("expiry", d, events=[event(1, "drop_to_zero", 4803, **drop)])
    add(
        "hold_priority",
        d,
        events=[event(1, "drop_to_zero", **dict(drop, priority_clear=False))],
    )
    add("decline", reaction(), accept=False)
    answer = add("reaction", reaction(), accept=True, context=ask["context"])
    add("full", answer, saves={"b": dict(ability="Dexterity", total=14)})
    add("hold_context", answer, context="old")
    for field, value in [
        ("resolved", ["damage1"]),
        ("last_reaction", 3),
        ("last_slot", 4),
        ("revision", 11),
    ]:
        add("hold_" + field, answer)["window"]["snapshot"][field] = value
    add("hold_range", answer)["window"]["sight"]["distance_feet"] = 61
    add("hold_hidden", answer)["window"]["sight"]["visible"] = False
    add("hold_wrong", answer, target="c")
    results = run(programs, list(cases.values()))
    require(len(results) == len(cases), "replay count")
    out = dict(zip(cases, results))
    for label, value in out.items():
        expected = (
            "hold"
            if label.startswith("hold_")
            else "declined"
            if label == "decline"
            else "settled"
        )
        require(value["status"] == expected, label + " " + str(value)[:200])
        if expected != "settled":
            require("payment" not in value, "uncommitted")
        elif cases[label]["slot"]:
            require(
                value["payment"]["spent"] == 1 and value["payment"]["remaining"] == 1,
                label,
            )

    def trace(k):
        return out[k]["result"]["trace"]

    for level in [1, 5, 11, 17]:
        v = trace(f"tier{level}")[0]["actor"]
        require(
            v["stable"]
            and v["hp"] == v["successes"] == v["failures"] == 0
            and v["incapacitated"],
            "stable",
        )
    require(
        trace("recovery")[0]["actor"]["hp"] == 1
        and trace("risk")[0]["prompt"]["kind"] == "death_save",
        "later events",
    )
    for label, total in dict(miss=9, hit=16, critical=18, growth=15).items():
        t = trace(label)
        require(
            t[-2]["life"]["hp"] == 40 - total
            and t[-1]["amount"] == 0
            and t[-2]["who"] == "b",
            label,
        )
    vs = trace("visibility")
    require(
        vs[0]["benefits"]
        == dict(
            outgoing="advantage",
            incoming="disadvantage",
            initiative="advantage",
            concealed=True,
            untargetable_by_sight=True,
        )
        and vs[1]["benefits"]["outgoing"] is None
        and not vs[1]["benefits"]["untargetable_by_sight"]
        and vs[1]["active"]
        and not vs[2]["active"],
        "visibility",
    )
    require(
        not trace("loss")[-1]["sources"]
        and trace("sources")[-1]["sources"] == ["other"],
        "source isolation",
    )
    require(
        [x["replacement"] for x in trace("replace")] == [{"hp": 1}, None]
        and [x["replacement"] for x in trace("negate")] == [None, {"negated": True}]
        and trace("expiry")[0]["replacement"] is None,
        "replacement",
    )
    require(
        trace("reaction")[-1]["life"]["hp"] == 30
        and trace("full")[-1]["life"]["hp"] == 19
        and out["reaction"]["payment"]["event"] == "damage1"
        and out["reaction"]["payment"]["reaction_at"] == 5,
        "reaction",
    )
    return len(results) + 1
