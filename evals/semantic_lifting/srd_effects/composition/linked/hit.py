"""Hit qualification. Expected outcomes are independent of compiled fields."""


def roll(ability, face, *extra):
    return dict(
        ability=ability,
        faces=[face, *extra],
        modifier=0,
        advantage=False,
        disadvantage=False,
    )


def observe(**kw):
    return (
        dict(
            kind="attack",
            actor="c",
            delivery="weapon",
            target="a",
            critical=False,
            hit=True,
        )
        | kw
    )


def immediate(**kw):
    return (
        dict(
            actor="c",
            target="a",
            kind="melee_weapon",
            id="swing",
            turn="current",
            revision=1,
            hit=True,
            critical=False,
            creature=True,
            immediate=True,
        )
        | kw
    )


def triggered(previous, **kw):
    return (
        dict(
            mode="bonus",
            casting=dict(previous=previous),
            actors={"a": dict(type="Beast")},
        )
        | kw
    )


def sustained(*events, **kw):
    return dict(mode="bonus", events=list(events), input={"target": "c"}) | kw


def controls():
    good = observe(dice=[4])
    no = {"result.trace.0.applied": False}
    a = [
        sustained(expect={"result.active": True, "result.expiry": 10}),
        sustained(
            good,
            observe(critical=True, dice=[2, 3]),
            expect={"result.actors.a.state.hp": 51, "result.trace.1.attack": "1"},
        ),
        sustained(observe(hit=False), expect=no),
        sustained(observe(actor="b"), expect=no),
        sustained(observe(delivery="unarmed"), expect=no),
        sustained(observe(delivery="spell"), expect=no),
        sustained(
            observe(delivery="melee_weapon", target="b", dice=[3]),
            slot=2,
            expect={"result.actors.b.state.hp": 57},
        ),
        sustained(dict(kind="elapse", tick=10), expect={"result.active": False}),
        sustained(good, good | {"id": "0"}),
        sustained(observe(critical=True, dice=[2])),
        sustained(observe(delivery="spell", dice=[3])),
        sustained(observe(dice=[5])),
        sustained(observe(hit=False, critical=True)),
        sustained(good | {"source": "other"}),
        sustained(good | {"tick": 10}),
        sustained(good, casting={"available": False}),
        sustained(good, input=dict(target="a")),
        sustained(good, input=dict(target="c", expected=2)),
    ]
    e = immediate(dice=[3, 5])
    b = [
        triggered(
            e,
            expect={
                "result.initial.attack": "swing",
                "result.active": False,
                "result.actors.a.state.hp": 52,
                "payment.activation.event": "swing",
            },
        ),
        triggered(
            e | dict(kind="unarmed", critical=True, dice=[4] * 4),
            expect={"result.actors.a.state.hp": 44},
        ),
        triggered(
            e | dict(dice=[5] * 8, critical=True),
            slot=2,
            actors={"a": dict(type="Undead")},
            expect={"result.initial.damage.amount": 40},
        ),
        triggered(
            e | dict(dice=[1] * 3),
            actors={"a": dict(type="Fiend", temporary=4)},
            expect={
                "result.actors.a.state.temporary": 1,
                "result.actors.a.state.hp": 60,
            },
        ),
        triggered(e, actors={}),
        triggered(e, slot=2),
        triggered(e, events=[good]),
        triggered(e, mode="action"),
        triggered(
            e,
            input=dict(
                ledger=dict(remaining={"1": 0}, turn_spends=0, authorized_pools=["1"])
            ),
        ),
        triggered(
            e,
            input=dict(
                ledger=dict(remaining={"1": 1}, turn_spends=1, authorized_pools=["1"])
            ),
        ),
    ]
    b.extend(
        triggered(e | {key: value})
        for key, value in dict(
            hit=False,
            critical=True,
            turn="old",
            revision=2,
            target="b",
            actor="b",
            immediate=False,
            kind="weapon",
            dice=[9, 2],
            id="",
        ).items()
    )
    return {"spell_divine_favor": a, "spell_divine_smite": b}


def candidates():
    e = immediate(dice=[2, 3], critical=True)
    s = dict(
        kind="turn_start", turn=1, owner="a", dice=[3], save=roll("Constitution", 6)
    )
    follow = s | dict(turn=2, tick=1, save=roll("Constitution", 14))
    burning = [
        triggered(e, expect={"result.initial.damage.amount": 5, "result.active": True}),
        triggered(
            e,
            events=[s, follow],
            expect={"result.actors.a.state.hp": 49, "result.active": False},
        ),
        triggered(
            e | dict(critical=False),
            slot=2,
            events=[s | dict(dice=[2, 2])],
            expect={"result.actors.a.state.hp": 51, "result.active": True},
        ),
        triggered(e, events=[s, follow, s]),
        triggered(e, events=[s, s]),
        triggered(e, events=[s | dict(dice=[1, 1])]),
        triggered(e, events=[s | dict(owner="b")]),
        triggered(e, events=[s | dict(save=roll("Wisdom", 15))]),
        triggered(e | dict(hit=False)),
    ]
    hit = immediate(kind="weapon", save=roll("Strength", 9))

    def vines(*events, size="Medium", previous=hit, **kw):
        return triggered(
            previous, actors={"a": dict(size=size)}, events=list(events), **kw
        )

    start = dict(kind="turn_start", turn=1, owner="a", dice=[3])
    aid = dict(
        kind="escape",
        turn=2,
        owner="b",
        actor="b",
        within_reach=True,
        action="Action",
        available=True,
        can_act=True,
        check=roll("Strength (Athletics)", 14),
    )
    attack = dict(
        kind="roll",
        roll_kind="attack",
        turn=2,
        target="a",
        actor="c",
        roll=roll("attack", 4, 14),
    )
    vine = [
        vines(
            start,
            attack,
            expect={
                "result.condition.grant.speed_zero": True,
                "result.actors.a.state.hp": 57,
                "result.trace.1.mode": "advantage",
            },
        ),
        vines(aid, expect={"result.active": False, "result.condition": None}),
        vines(
            size="Large",
            previous=hit | dict(save=roll("Strength", 4, 18)),
            expect={"result.initial.passed": True, "result.active": False},
        ),
        vines(
            start | dict(dice=[6, 2]), slot=2, expect={"result.actors.a.state.hp": 52}
        ),
        vines(aid | dict(within_reach=False)),
        vines(size="Large"),
        vines(start, start),
        vines(aid, start),
        vines(previous=hit | dict(creature=False)),
        vines(previous=hit | dict(kind="unarmed")),
    ]
    return {"spell_searing_smite": burning, "spell_ensnaring_strike": vine}
