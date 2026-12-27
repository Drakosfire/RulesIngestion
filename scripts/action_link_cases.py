"""Independent expected receipts. No compiler imports or graph access."""

from copy import deepcopy

from scripts.compose_cases import actor, case, event, run
from scripts.linked_cases import attack, roll, request, CIRCLE
from semantic_lifting.reviewed import canonical, digest, require

FIRE, BEAMS, RAYS, GUIDE, ICE, DRAIN = (
    "spell_fire_bolt spell_eldritch_blast spell_scorching_ray spell_guiding_bolt spell_ice_knife spell_vampiric_touch".split()
)
CONTROLS = (FIRE, BEAMS, RAYS, GUIDE, ICE)


def strike(who="b", face=10, dice=None):
    row = dict(actor=who, face=face, distance=5)
    if dice is not None:
        row["damage"] = dice
    return row


def cast(key, base, slot, *rows, level=1):
    q = case(key, base, slot)
    q.update(strikes=list(rows), ordered=True, level=level)
    q["actors"]["a"] = actor("a", 18)
    return q


def batch(key, program, valid, bad):
    cases = {**valid, **bad}
    rows = run({key: program}, list(cases.values()))
    results = {}
    for (name, q), r in zip(cases.items(), rows, strict=True):
        if name in bad:
            require(r == dict(status="hold"), "accepted " + name)
            continue
        pay = dict(spent=1, slot=q["slot"], remaining=1) if q["slot"] else dict(spent=0)
        require(r["status"] == "settled" and r["payment"] == pay, "settlement " + name)
        results[name] = r["result"]
    return results, dict(
        positive=len(valid), negative=len(bad), report=digest(canonical(rows))
    )


def attacks(keys, programs):
    reports = {}

    def exercise(k, v, bad):
        key = keys.get(k, k)
        for q in list(v.values()) + list(bad.values()):
            q["action"] = q["grant"]["action"] = key
        result, stats = batch(key, programs[key], v, bad)
        reports[k] = stats
        return result

    one = cast(FIRE, 0, 0, strike(dice=[9]))
    crit = cast(FIRE, 0, 0, strike(face=20, dice=[1, 2, 3, 4]), level=5)
    crit["actors"]["b"]["ac"] = 100
    miss = cast(FIRE, 0, 0, strike(face=1))
    miss["actors"]["b"]["ac"] = 1
    r = exercise(
        FIRE,
        dict(tie=one, natural=miss, critical=crit),
        dict(
            stale=dict(one, revision=8),
            range=dict(one, strikes=[dict(one["strikes"][0], distance=121)]),
            injected=dict(one, strikes=[dict(one["strikes"][0], hit=True)]),
            incorrect=dict(one, level=5),
            excess=dict(miss, strikes=[strike(face=1, dice=[5])]),
            face=dict(one, strikes=[strike(face=0, dice=[1])]),
        ),
    )
    require(
        r["tie"]["attacks"][0]["impact"]["allocation"]["hp"] == 31
        and not r["natural"]["attacks"][0]["hit"]
        and r["critical"]["attacks"][0]["critical"]
        and r["critical"]["attacks"][0]["impact"]["amount"] == 10,
        "basic",
    )
    beams = cast(
        BEAMS, 0, 0, strike(dice=[3]), strike("c", 9), strike(dice=[7]), level=11
    )
    split = cast(BEAMS, 0, 0, strike(dice=[8]), strike("c", 20, [5, 6]), level=5)
    r = exercise(
        BEAMS,
        dict(ordered=beams, split=split),
        dict(
            order=dict(beams, ordered=False),
            count=dict(beams, level=17),
            actor=dict(split, strikes=[strike(dice=[1]), strike("z", 10, [1])]),
        ),
    )
    seq = r["ordered"]["attacks"]
    require(
        [row["hit"] for row in seq] == [True, False, True]
        and seq[-1]["impact"]["allocation"]["hp"] == 30
        and [row["impact"]["allocation"]["hp"] for row in r["split"]["attacks"]]
        == [32, 29],
        "private sequence",
    )
    rays = [
        strike(dice=[1, 2]),
        strike("c", 15, [4, 3]),
        strike(face=8),
        strike("b", 20, [1, 2, 3, 4]),
    ]
    lo, hi = [cast(RAYS, 2, tier, *rays[: tier + 1]) for tier in (2, 3)]
    empty = deepcopy(hi)
    empty["ledger"]["remaining"]["3"] = 0
    r = exercise(
        RAYS,
        dict(base=lo, scaled=hi),
        dict(
            empty=empty,
            unscaled=dict(hi, strikes=rays[:3]),
            unfunded=dict(lo, eligible=False),
        ),
    )
    require(
        len(r["base"]["attacks"]) == 3
        and r["scaled"]["attacks"][3]["impact"]["allocation"]["hp"] == 27,
        "scaling",
    )
    bolt = cast(GUIDE, 1, 2, strike(dice=[1, 2, 3, 4, 5]))
    events = [attack(1, "a", "c"), attack(2, "c", "b"), attack(3, "a", "b")]
    deadline = event(
        1, "deadline", 4, "a", cast="g", boundary="end_of_casters_next_turn"
    )
    r = exercise(
        GUIDE,
        dict(
            active=bolt,
            spent=dict(bolt, events=events),
            cancel=dict(bolt, events=[dict(events[1], disadvantage=True)]),
            deadline=dict(bolt, events=[deadline, events[1]]),
            miss=dict(bolt, strikes=[strike(face=9)], events=events),
        ),
        dict(
            wrong_source=dict(bolt, events=[dict(deadline, cast="x")]),
            early=dict(bolt, events=[dict(deadline, tick=3)]),
        ),
    )
    require(
        r["active"]["pending"] == 1
        and r["active"]["attacks"][0]["impact"]["amount"] == 15
        and r["miss"]["pending"] == 0,
        "grant",
    )
    for name, modes in dict(
        spent=["normal", "advantage", "normal"],
        miss=["normal"] * 3,
        deadline=["normal"],
        cancel=["normal"],
    ).items():
        trace = [e["result"] for e in r[name]["trace"] if e["result"]]
        require(
            [t["mode"] for t in trace] == modes
            and sum(len(t["spent"]) for t in trace) == int(name in ("spent", "cancel")),
            "consumer " + name,
        )
    q = cast(ICE, 1, 2, strike(face=20, dice=[7, 4]))
    q.update(
        area=dict(kind="center", center="b", members=["b", "c"]),
        selected=[
            dict(
                actor=k,
                distance=i * 5,
                immunities=[],
                independent=[],
                roll=roll(bool(i), "Dexterity"),
            )
            for i, k in enumerate("bc")
        ],
        damage=[1, 3, 5],
    )
    r = exercise(
        ICE,
        dict(
            crit=q,
            miss=dict(q, strikes=[strike(face=7)]),
            shuffle=dict(q, selected=q["selected"][::-1]),
        ),
        dict(
            center=dict(q, area=dict(q["area"], center="c")),
            membership=dict(q, selected=q["selected"][:1]),
            critical_pool=dict(q, damage=[1] * 6),
            missing=dict(q, damage=[]),
        ),
    )
    for name, remaining in (("crit", 20), ("miss", 31), ("shuffle", 20)):
        b, c = r[name]["saves"]["impacts"]
        require(
            b["amount"] == 9
            and b["allocation"]["hp"] == remaining
            and c == dict(who="c", amount=0),
            "branch " + name,
        )
    require(r["crit"] == r["shuffle"], "membership order")
    return reports


def activate(i, who, t):
    return event(
        i,
        "activate",
        t,
        "a",
        available=True,
        cast="g",
        action="Magic",
        strike=strike(who, 10, [3, 4, 6]),
    )


def independent(programs):
    # Artificial counterfactuals only. No source credit for these edits.
    save = deepcopy(programs[CIRCLE])
    branch = save["steps"][0]["ports"]["save"]
    branch["recover"] = dict(
        basis="damage_taken", divisor=2, cap="maximum_hp", recipient="caster"
    )
    branch["next"] = dict(
        kind="next_attack",
        role="attacker",
        mode="disadvantage",
        until="end_of_recipients_next_turn",
    )
    q = request(CIRCLE, 6, "sphere")
    q["actors"]["a"] = actor("a", 10)
    q["selected"][1]["roll"] = roll(True)
    q.update(
        damage=[2] * 8,
        events=[attack(1, "c", "a"), attack(2, "b", "a"), attack(3, "b", "a")],
    )
    r, _ = batch(CIRCLE, save, dict(roll=q), {})
    a, b = r["roll"]["saves"]["impacts"]
    require(
        a["recovery"]["gain"] == 8
        and "recovery" not in b
        and [t["result"]["mode"] for t in r["roll"]["trace"]]
        == ["normal", "disadvantage", "normal"],
        "shared consumers",
    )
    single = deepcopy(programs[FIRE])
    single.update(duration=dict(rounds=3, concentration=True), concentration=True)
    single["steps"][0]["ports"]["repeat"] = dict(
        action="Magic", turn="caster", retarget=True
    )
    q = cast(FIRE, 0, 0, strike(dice=[1]))
    q["events"] = [dict(activate(1, "c", 4), strike=strike("c", 10, [5]))]
    r, _ = batch(FIRE, single, dict(again=q), {})
    require(
        r["again"]["trace"][0]["result"]["impact"]["amount"] == 5, "separate repeat"
    )
    return 2


def drain(key, program):
    q = cast(key, 3, 3, strike(dice=[3, 4, 6]))
    q.update(concentration="other", reach=5)
    release = event(2, "concentration_end", 5, "a", cast="g")
    again = activate(1, "c", 4)
    scaled = cast(key, 3, 4, strike(face=20, dice=[1, 2, 3, 4, 5, 6, 1, 2]))
    scaled.update(reach=10, events=[dict(again, strike=strike("c", 10, [1, 2, 3, 4]))])
    valid = dict(
        base=q,
        miss=dict(q, strikes=[strike(face=8)]),
        scaled=scaled,
        repeat=dict(q, events=[again, activate(2, "b", 5)]),
        loss=dict(q, events=[again, release]),
        expiry=dict(q, events=[event(1, "elapsed", 13)]),
    )
    for kind in ("immunity", "resistance", "vulnerability"):
        valid[kind] = deepcopy(q)
        valid[kind]["actors"]["b"]["state"]["defenses"] = [
            dict(kind=kind, damage_type="Necrotic", source="armor")
        ]
    valid["temporary"] = deepcopy(q)
    valid["temporary"]["actors"]["b"]["state"]["temporary"] = 20
    valid["cap"] = deepcopy(q)
    valid["cap"]["actors"]["a"]["state"]["hp"] = 39
    bad = dict(
        distance=dict(q, reach=4),
        injected=dict(q, recovery=15),
        identity=dict(q, target="c"),
        clock=dict(q, events=[dict(again, tick=3)]),
        stale=dict(q, expected=0),
        missing_actor=dict(q, actors={"b": q["actors"]["b"]}),
        duplicate=dict(q, events=[again, activate(2, "b", 4)]),
        lost=dict(q, events=[release, activate(3, "c", 6)]),
        expired=dict(q, events=[activate(1, "c", 13)]),
    )
    for name, patch in dict(
        owner=dict(actor="b"),
        cast=dict(cast="foreign"),
        spent=dict(available=False),
        action=dict(action="Bonus"),
        extra=dict(slot=3),
    ).items():
        bad[name] = dict(q, events=[dict(again, **patch)])
    r, stats = batch(key, program, valid, bad)
    for name, (taken, hp) in dict(
        base=(13, 24),
        immunity=(0, 18),
        resistance=(6, 21),
        vulnerability=(26, 31),
        temporary=(13, 24),
        cap=(13, 40),
        scaled=(24, 30),
    ).items():
        hit = r[name]["attacks"][0]["impact"]
        require(
            hit["recovery"]["taken"] == taken
            and hit["recovery"]["hp"] == hp
            and hit["allocation"]["damage_type"] == "Necrotic",
            name,
        )
    require(
        r["temporary"]["attacks"][0]["impact"]["allocation"]["hp"] == 40
        and "impact" not in r["miss"]["attacks"][0],
        "absorption or miss",
    )
    for name, result in r.items():
        require(
            result["concentration"] == (None if name in ("expiry", "loss") else "g")
            and result["expires"] == 13,
            "lifetime",
        )
    series = [e["result"]["impact"] for e in r["repeat"]["trace"]]
    require(
        [(s["who"], s["allocation"]["hp"], s["recovery"]["hp"]) for s in series]
        == [("c", 27, 30), ("b", 14, 36)]
        and r["scaled"]["trace"][0]["result"]["impact"]["recovery"]["hp"] == 35,
        "fresh target or state",
    )
    return stats
