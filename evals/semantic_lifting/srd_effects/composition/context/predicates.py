"""Common event inputs and outcome assertions, outside the compiler."""

from ..agency.cases import run, cases
from ..interaction.detection import source
from ..linked.hit import roll


def touch(who="a"):
    return dict(actor=who, touch=True, willing=True)


def chosen(who="a", face=6):
    return dict(actor=who, inside=True, save=roll("Wisdom", face))


def area(*rows):
    return dict(center_feet=120, cube=40, recipients=list(rows) or [chosen()])


def attributes(who="a", **kw):
    return dict(kind="derive", actor=who, base_ac=15, passive=12, speed=30) | kw


def use(method="Attack", cost="Action", **kw):
    return (
        dict(
            kind="perform",
            action=cost,
            owner="a",
            turn=1,
            available=True,
            can_act=True,
            method=method,
        )
        | ({"attacks": 1} if method == "Attack" else {})
        | kw
    )


def test(kind="attack", ability="Dexterity", faces=(9,), **kw):
    return (
        dict(
            kind="test", test=kind, skill="none", target="b", roll=roll(ability, *faces)
        )
        | kw
    )


def mute(kind="suppress", **kw):
    return dict(kind=kind, by="other_effect") | kw


def end(**kw):
    return dict(kind="turn_end", turn=1, owner="a", save=roll("Wisdom", 14)) | kw


def controls():
    def affected(events, want=None, **kw):
        return run(events, want, data=kw.pop("data", area()), **kw)

    def future(events, want=None, **kw):
        return run(
            events,
            want,
            mode="extended",
            progress=10,
            data=kw.pop("data", dict(recipients=[touch()])),
            **kw,
        )

    cast = use("cast", components=["Somatic"])
    return {
        "spell_slow": cases(
            affected(
                [attributes(), attributes("b"), test("save"), test("save", "Wisdom")],
                {
                    "trace.0.speed": 15,
                    "trace.0.ac": 13,
                    "trace.1.speed": 30,
                    "trace.2.total": 7,
                    "trace.3.total": 9,
                },
                data=area(chosen(), chosen("b", 14)),
            ),
            affected(
                [
                    use(attacks=2),
                    use(),
                    use("hide", "Bonus Action"),
                    use("cast", "Reaction"),
                ],
                {
                    "trace.0.allowed": False,
                    "trace.1.allowed": True,
                    "trace.2.allowed": False,
                    "trace.3.allowed": False,
                },
            ),
            affected(
                [
                    cast | dict(percentile=25),
                    end(save=roll("Wisdom", 3)),
                    cast | dict(percentile=26, turn=2),
                ],
                {"trace.0.failed": True, "trace.2.failed": False},
            ),
            affected(
                [
                    end(save=roll("Wisdom", 13)),
                    attributes(turn=1, owner="a"),
                    end(turn=2),
                    attributes(turn=2, owner="a"),
                    attributes("b", turn=2, owner="a"),
                ],
                {
                    "trace.0.released": False,
                    "trace.1.speed": 15,
                    "trace.2.released": True,
                    "trace.3.speed": 30,
                    "trace.4.speed": 15,
                },
                data=area(chosen(), chosen("b")),
            ),
            affected(
                [
                    mute(),
                    attributes(),
                    mute("restore"),
                    attributes(),
                    dict(kind="focus_lost", actor="c"),
                    attributes(),
                ],
                {"trace.1.speed": 30, "trace.3.speed": 15, "trace.5.speed": 30},
            ),
            affected([use("hide", "Bonus Action"), use()], {"trace.1.allowed": False}),
            affected([attributes(tick=10)], {"active": False, "trace.0.ac": 15}),
            affected([cast]),
            affected([use(), attributes(turn=2, owner="b")]),
            affected([end(save=roll("Dexterity", 20))]),
            affected([attributes()], data=area(chosen(), chosen())),
            affected([attributes()], data=area() | dict(center_feet=121)),
            affected([attributes()], data=area() | dict(cube=50)),
            affected([attributes()], data=area(chosen() | dict(inside=False))),
        ),
        "spell_foresight": cases(
            future(
                [
                    test(faces=(3, 18)),
                    test("save", faces=(15, 6)),
                    test("check", faces=(2, 9)),
                ],
                {"trace.0.total": 18, "trace.1.total": 15, "trace.2.total": 9},
            ),
            future(
                [
                    test(actor="b", target="a", faces=(18, 3)),
                    test(actor="b", target="c"),
                ],
                {"trace.0.total": 3, "trace.1.mode": "normal"},
            ),
            future(
                [test(), test(actor="b", target="a")],
                {"trace.0.mode": "normal", "trace.1.mode": "normal"},
                data=dict(
                    recipients=[touch()],
                    sources=[source("foresight", 9, recipients=[touch("b")])],
                ),
            ),
            future(
                [dict(kind="recast", actor="c"), test()],
                {"active": False, "trace.1.mode": "normal"},
            ),
            future([test(tick=4810)], {"active": False, "trace.0.mode": "normal"}),
            future([test()]),
            future([test()], data=dict(recipients=[touch() | dict(willing=False)])),
            future([test()], **{"break": "maintained"}),
        ),
    }


def candidates():
    def on(data, **options):
        return lambda events, want=None, **kw: run(
            events, want, data=data, **(options | kw)
        )

    def group(*rows, **kw):
        return on(dict(recipients=list(rows)), **kw)

    av = group(touch())
    voice = on({})
    stealth = test("check", skill="Stealth")
    stealthy = group(dict(actor="a", feet=25))
    focus = test("check", "Wisdom", skill="Perception")
    listener = dict(
        actor="a", feet=30, visible=True, fighting=False, save=roll("Wisdom", 5)
    )
    hear = group(listener)
    glam = test("check", "Charisma", roll=roll("Charisma", 18) | dict(replace=True))
    truth = dict(kind="truth", magical=True, actual=False)
    protected = dict(kind="protection", against="Charmed")
    mobile = dict(kind="protection", against="Restrained", magical=True)
    escape = dict(
        kind="slip_free",
        restrained_by="chain",
        magical=False,
        already_spent=0,
        turn=1,
        owner="a",
        speed=30,
    )
    calm = on(
        dict(
            complete=True,
            center_feet=30,
            recipients=[
                dict(actor="a", save=roll("Charisma", 4), feet=4, choice="immunity"),
                dict(
                    actor="b",
                    feet=20,
                    choice="attitude",
                    enemies=["c"],
                    save=roll("Charisma", 4),
                ),
            ],
        ),
        actors=dict(a=dict(type="Humanoid"), b=dict(type="Humanoid", hostile=["c"])),
    )
    attitude = dict(kind="attitude", actor="b", toward="c")
    quick = group(dict(actor="a", feet=30, willing=True, visible=True))
    armor = group(touch(), actors=dict(a=dict(armored=False)))
    ac = attributes(dex_modifier=3)
    return {
        "spell_glibness": cases(
            voice([glam | dict(actor="c")], {"trace.0.total": 15}),
            voice(
                [truth | dict(actor="c"), truth],
                {"trace.0.truthful": True, "trace.1.truthful": False},
            ),
            voice(
                [truth | dict(actor="c", magical=False)], {"trace.0.truthful": False}
            ),
            voice([glam]),
        ),
        "spell_enthrall": cases(
            hear([focus, attributes()], {"trace.0.total": -1, "trace.1.passive": 2}),
            hear(
                [test("check", "Wisdom"), test("save", "Wisdom")],
                {"trace.0.total": 9, "trace.1.total": 9},
            ),
            group(dict(actor="a", feet=1, visible=True, fighting=True))(
                [focus], {"trace.0.total": 9}
            ),
            group(listener | dict(visible=False))([focus]),
        ),
        "spell_mind_blank": cases(
            av(
                [protected, protected | dict(against="Psychic_damage")],
                {"trace.0.immune": True, "trace.1.immune": True},
            ),
            av(
                [
                    protected | dict(against="spell_observe_remotely"),
                    protected | dict(actor="b"),
                ],
                {"trace.0.immune": True, "trace.1.immune": False},
            ),
            av([protected | dict(against="Frightened")], {"trace.0.immune": False}),
            group(touch() | dict(touch=False))([protected]),
        ),
        "spell_pass_without_trace": cases(
            stealthy(
                [stealth, dict(kind="tracks")],
                {"trace.0.total": 19, "trace.1.leaves": False},
            ),
            stealthy(
                [
                    dict(kind="aura_membership", feet=31),
                    stealth,
                    dict(kind="aura_membership", feet=30),
                    stealth,
                ],
                {"trace.1.total": 9, "trace.3.total": 19},
            ),
            stealthy(
                [stealth | dict(actor="c"), stealth | dict(actor="b")],
                {"trace.0.total": 19, "trace.1.total": 9},
            ),
            stealthy([dict(kind="aura_membership", actor="b", feet=2)]),
        ),
        "spell_freedom_of_movement": cases(
            av(
                [attributes(), mobile, mobile | dict(magical=False)],
                {
                    "trace.0.swim": 30,
                    "trace.0.ignore_terrain": True,
                    "trace.1.immune": True,
                    "trace.2.immune": False,
                },
            ),
            av([escape], {"trace.0.left": 25}),
            group(touch(), touch("b"))([attributes("b")], {"trace.0.swim": 30}, slot=5),
            group(touch(), touch("b"))([attributes()]),
            av([escape | dict(magical=True)]),
        ),
        "spell_mage_armor": cases(
            armor([ac], {"trace.0.ac": 16}),
            armor([dict(kind="don_armor"), ac], {"trace.1.ac": 15, "active": False}),
            armor([ac | dict(dex_modifier=-1)], {"trace.0.ac": 12}),
            av([ac]),
        ),
        "spell_haste": cases(
            quick(
                [attributes(), test("save", faces=(1, 14))],
                {"trace.0.ac": 17, "trace.0.speed": 60, "trace.1.total": 14},
            ),
            quick(
                [
                    use(),
                    use(extra=True, attacks=2),
                    use("cast", extra=True),
                    use(extra=True),
                ],
                {
                    "trace.0.allowed": True,
                    "trace.1.allowed": False,
                    "trace.2.allowed": False,
                    "trace.3.allowed": True,
                },
            ),
            quick(
                [
                    dict(kind="focus_lost", actor="c"),
                    attributes(),
                    use(),
                    dict(kind="recover", turn=1, owner="a", next_turn_end=True),
                    attributes(turn=2, owner="a"),
                ],
                {
                    "trace.1.speed": 0,
                    "trace.1.incapacitated": True,
                    "trace.2.allowed": False,
                    "trace.4.speed": 30,
                },
            ),
            quick([use(extra=True), use(extra=True)]),
        ),
        "spell_calm_emotions": cases(
            calm(
                [protected, attitude],
                {
                    "trace.0.immune": True,
                    "trace.0.suppress_existing": True,
                    "trace.1.indifferent": True,
                },
            ),
            calm(
                [
                    dict(
                        kind="attitude_break", actor="b", reason="witnesses_ally_damage"
                    ),
                    attitude,
                    protected,
                ],
                {"trace.1.indifferent": False, "trace.2.immune": True},
            ),
            calm(
                [mute(), protected, mute("restore"), protected],
                {"trace.1.immune": False, "trace.3.immune": True},
            ),
            calm([dict(kind="attitude_break", actor="a", reason="takes_damage")]),
        ),
    }
