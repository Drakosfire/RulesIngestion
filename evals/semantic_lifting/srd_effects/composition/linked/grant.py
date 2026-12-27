"""Host observations and independent action-entitlement oracles."""

from .hit import roll, observe


def use(actor="c", action="Magic", turn=1, **kw):
    return (
        dict(
            kind="activate",
            actor=actor,
            owner=actor,
            turn=turn,
            tick=turn,
            can_act=True,
            available=True,
            action=action,
        )
        | kw
    )


def group(origin, faces, kind="Dexterity"):
    return dict(
        origin=origin,
        dice=faces,
        subjects=[
            dict(actor=a, distance=5, inside=True, save=roll(kind, f))
            for a, f in [("a", 5), ("b", 14)]
        ],
    )


def controls():
    breath = use("d", **group("d", [3, 4, 6]))

    def cone(*events, slot=2, expected=None, **kw):
        return dict(
            mode="bonus",
            events=list(events),
            slot=slot,
            input=dict(target="d", touch=True, willing=True, choice="Cold") | kw,
        ) | ({"expect": expected} if expected else {})

    cone_cases = [
        cone(
            expected={
                "result.grant.actor": "d",
                "result.grant.choice": "Cold",
                "result.actors.a.state.hp": 60,
            }
        ),
        cone(
            breath,
            expected={
                "result.trace.0.type": "Cold",
                "result.actors.a.state.hp": 47,
                "result.actors.b.state.hp": 54,
            },
        ),
        cone(
            breath,
            breath | dict(turn=2, tick=2),
            expected={"result.actors.a.state.hp": 34, "payment.spent": 1},
        ),
        cone(
            breath | dict(dice=[1] * 4),
            slot=3,
            choice="Poison",
            expected={"result.trace.0.raw": 4},
        ),
        cone(breath, breath | dict(id="other")),
        cone(breath | dict(actor="c", owner="c")),
        cone(breath | dict(can_act=False)),
        cone(breath | dict(slot=3)),
        cone(touch=False),
        cone(willing=False),
        cone(choice="Force"),
        cone(initial=breath),
        cone(breath | dict(origin="c")),
        cone(dict(kind="focus_lost", actor="c"), breath),
        cone(breath | dict(tick=10)),
    ]
    point = group("sky", [5, 3, 3]) | dict(point="tree", visible=True, under=True)
    repeat = use(**(point | dict(point="gate")))

    def cloud(*events, slot=3, at=point, origin=None, expected=None, **kw):
        return dict(
            events=list(events),
            slot=slot,
            origin=dict(id="sky", above=True, outdoors=True, storm=False, feet=120)
            | (origin or {}),
            input=dict(target="c", initial=at) | kw,
        ) | ({"expect": expected} if expected else {})

    cloud_cases = [
        cloud(
            expected={
                "result.initial.raw": 11,
                "result.actors.b.state.hp": 55,
                "result.grant.height": 10,
            }
        ),
        cloud(
            repeat,
            expected={"result.trace.0.point": "gate", "result.actors.a.state.hp": 38},
        ),
        cloud(
            repeat | dict(dice=[4] * 5),
            at=point | dict(dice=[1] * 5),
            slot=4,
            origin=dict(storm=True),
            expected={
                "result.initial.raw": 5,
                "result.trace.0.raw": 20,
                "result.expiry": 100,
            },
        ),
        cloud(
            origin=dict(storm=True, outdoors=False), expected={"result.initial.raw": 11}
        ),
        cloud(repeat, repeat),
        cloud(repeat | dict(turn=0, tick=0)),
        cloud(repeat | dict(under=False)),
        cloud(repeat | dict(visible=False)),
        cloud(at=None),
        cloud(origin=dict(above=False)),
        cloud(origin=dict(feet=121)),
        cloud(repeat | dict(source="lost")),
        cloud(repeat | dict(subjects=[point["subjects"][0]] * 2)),
        cloud(repeat | dict(dice=[1, 1])),
        cloud(repeat | dict(action="Bonus Action")),
    ]
    return {"spell_dragons_breath": cone_cases, "spell_call_lightning": cloud_cases}


def weapon(material=False):
    n = 4 if material else 1
    mode = "action" if material else "bonus"
    swing = dict(target="a", distance=5, attack=roll("attack", 16), dice=[3] * n)
    later = use(
        action="Bonus Action",
        **(
            swing
            | dict(
                target="b", move=15, visible=True, position="tree", **{"from": "hill"}
            )
        ),
    )

    def cast(*events, initial=swing, expected=None, **kw):
        data = (
            dict(
                target="c",
                equipment=dict(
                    owner="c", id="blade", eligible=True, revision=1, gp=250
                ),
            )
            | kw
        )
        if initial is not None:
            data["initial"] = initial
        return dict(
            mode=mode,
            input=data,
            origin=dict(id="hill"),
            events=list(events),
            actors={"a": {"ac": 15}, "b": {"ac": 15}},
            modifier=4,
        ) | ({"expect": expected} if expected else {})

    cases = [
        cast(expected={"result.actors.a.state.hp": 56 - 3 * n}),
        cast(
            later,
            expected={
                "result.actors.b.state.hp": 56 - 3 * n,
                "result.grant.position": "tree",
            },
        ),
        cast(
            initial=swing | dict(attack=roll("attack", 20), dice=[3] * (2 * n)),
            expected={"result.actors.a.state.hp": 56 - 6 * n},
        ),
        cast(
            initial=dict(target="a", distance=5, attack=roll("attack", 1)),
            expected={"result.initial.hit": False},
        ),
        cast(later | dict(move=31)),
        cast(later | dict(distance=6)),
        cast(later | dict(turn=0, tick=0)),
        cast(later | {"from": "elsewhere"}),
        cast(later, later),
        cast(later | dict(available=False)),
    ]
    if material:
        cases.extend(
            [
                cast(equipment=None),
                cast(later | dict(visible=False)),
                cast(initial=None),
            ]
        )
    else:
        cases.extend(
            [
                cast(initial=None, expected={"result.initial": None}),
                cast(later | dict(move=21)),
                cast(
                    initial=swing | dict(dice=[2, 4]),
                    expected={"result.actors.a.state.hp": 50},
                )
                | dict(slot=3),
            ]
        )
    return cases


def mark(curse):
    def cast(*events, slot=1, expected=None, **kw):
        data = dict(visible=True, distance=90)
        if curse:
            data["choice"] = "Wisdom"
        return dict(mode="bonus", input=data | kw, slot=slot, events=list(events)) | (
            {"expect": expected} if expected else {}
        )

    attack = observe(dice=[6], delivery="spell")
    drop = dict(kind="drop", actor="a", turn=1, hp=0, before=6)
    move = use(action="Bonus Action", turn=2, target="b", distance=55, visible=True)
    hit = attack | dict(turn=2, tick=2, target="b")
    check = dict(
        kind="check",
        actor="a" if curse else "c",
        finding="a",
        ability="Wisdom",
        skill="Wisdom (Survival)",
        roll=roll("check", 4, 17),
    )
    return [
        cast(attack, expected={"result.actors.a.state.hp": 54, "result.expiry": 600}),
        cast(
            check,
            expected={"result.trace.0.mode": "disadvantage" if curse else "advantage"},
        ),
        cast(
            drop,
            move,
            hit,
            slot=5,
            expected={
                "result.grant.target": "b",
                "result.actors.b.state.hp": 54,
                "result.expiry": 14400,
            },
        ),
        cast(
            attack | dict(critical=True, dice=[2, 3]),
            expected={"result.actors.a.state.hp": 55},
        ),
        cast(move),
        cast(drop, move, attack | dict(turn=2, tick=2)),
        cast(attack | dict(target="b")),
        cast(drop, move | dict(distance=91)),
        cast(visible=False),
        cast(drop, move | dict(action="Magic")),
        cast(dict(kind="focus_lost", actor="c"), attack),
        cast(drop, move | dict(turn=1, tick=1))
        if curse
        else cast(drop, move | dict(visible=False)),
    ]


def candidates():
    return {
        "spell_spiritual_weapon": weapon(),
        "spell_arcane_sword": weapon(True),
        "spell_hex": mark(True),
        "spell_hunters_mark": mark(False),
    }
