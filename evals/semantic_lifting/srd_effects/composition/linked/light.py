"""Independent light field and interaction examples."""

from .hit import roll, immediate, triggered
from .grant import use


def sample(k="lamp", feet=1, **kwargs):
    return (
        dict(
            kind="sense",
            target=k,
            distances=[dict(origin=k, feet=feet)],
            other=[],
            within_darkvision=False,
            invisible_sources=[],
            other_suppression=False,
            observer_sees=True,
        )
        | kwargs
    )


def cover(opaque):
    return dict(kind="cover", opaque=opaque, target="lamp")


item = dict(id="lamp", carrier=False, size="Large", kind="object", covered=False)
material = dict(owner="c", revision=1, id="dust", gp=50, eligible=True)


def case(data, events, expected=None, **kw):
    return dict(input=data, events=events, **kw) | (
        {"expect": expected} if expected else {}
    )


def controls():
    def cast(*events, expected=None, **kw):
        return case(
            dict(target="lamp", object=item, color="red", touch=True) | kw,
            events,
            expected,
        )

    prefix = "result.trace."
    lamp = [
        cast(
            sample(feet=20),
            sample(feet=21),
            sample(feet=40),
            sample(feet=41),
            expected={
                prefix + str(i) + ".ambient": v
                for i, v in enumerate(
                    ["Bright Light", "Dim Light", "Dim Light", "Darkness"]
                )
            },
        ),
        cast(
            cover(True),
            sample(within_darkvision=True),
            cover(False),
            sample(),
            expected={
                prefix + "1.gray": True,
                prefix + "1.perceived": "Dim Light",
                prefix + "3.ambient": "Bright Light",
            },
        ),
        cast(
            cover(True),
            sample(other=[dict(source="other", kind="Bright Light", magical=False)]),
            expected={prefix + "1.ambient": "Bright Light"},
        ),
        cast(
            dict(kind="recast", actor="c", action="$self"),
            sample(),
            expected={"result.active": False, prefix + "1.ambient": "Darkness"},
        ),
        cast(sample(tick=600), expected={"result.active": False, "result.expiry": 600}),
        cast(object=item | dict(carrier="b")),
        cast(object=item | dict(size="Huge")),
        cast(touch=False),
        cast(color=""),
        cast(cover(True) | dict(target="b")),
        cast(sample(other=[dict(source="z", kind="Darkness")])),
        cast(dict(kind="recast", actor="b", action="$self")),
        cast(dict(kind="quench")),
    ]

    def continual(*events, expected=None, **kw):
        return case(
            dict(target="lamp", object=item, material=material, touch=True) | kw,
            events,
            expected,
        )

    flame = [
        continual(
            sample(tick=600000),
            expected={
                "result.expiry": None,
                "payment.consume": "dust",
                "result.illumination.terms.heat": False,
                "result.illumination.terms.fuel": False,
                prefix + "0.ambient": "Bright Light",
            },
        ),
        continual(
            dict(kind="quench"),
            expected={prefix + "0.quenched": False, "result.active": True},
        ),
        continual(
            cover(True),
            sample(),
            cover(False),
            sample(feet=34, within_darkvision=True),
            expected={
                prefix + "1.ambient": "Darkness",
                prefix + "3.perceived": "Bright Light",
            },
        ),
        continual(
            dict(kind="dispel", target_source="z"),
            sample(),
            expected={"result.active": False, prefix + "1.ambient": "Darkness"},
        ),
        continual(material=None),
        continual(material=material | dict(gp=49)),
        continual(material=material | dict(owner="a")),
        continual(material=material | dict(revision=2)),
        continual(touch=False),
        continual(dict(kind="recast", actor="c", action="$self")),
        continual(dict(kind="dispel", target_source="other")),
    ]
    return dict(spell_light=lamp, spell_continual_flame=flame)


def zones(dark):
    kind = "Bright Light" if dark else "Darkness"
    limit = 2 if dark else 3
    row = dict(source="old", kind=kind, level=limit)
    overlaps = [row, row | dict(source="strong", level=limit + 1)]

    def zone(*events, expected=None, **kw):
        return case(
            dict(target="lamp", point="lamp", distance=60) | kw, events, expected
        )

    inner = "Darkness" if dark else "Bright Light"
    return [
        zone(
            sample(
                within_darkvision=True,
                other=[dict(source="fire", kind="Bright Light", magical=False)],
            ),
            expected={
                "result.trace.0.perceived": inner,
                "result.trace.0.sunlight": not dark,
            },
        ),
        zone(
            cover(True),
            sample(),
            cover(False),
            sample(),
            object=item,
            expected={
                "result.trace.1.perceived": "Darkness",
                "result.trace.3.ambient": inner,
            },
        ),
        zone(
            dict(kind="overlap", overlaps=overlaps),
            expected={"result.illumination.dispelled": ["old"]},
        ),
        zone(
            sample(feet=75),
            expected={"result.trace.0.ambient": "Darkness" if dark else "Dim Light"},
        ),
        zone(distance=61),
        zone(cover(True)),
        zone(object=item | dict(carrier="c")),
        zone(overlaps=[row, row]),
        zone(overlaps=[row | dict(source="z")]),
        zone(sample(distances=[])),
    ]


def candidates():
    trigger = immediate(dice=[5, 6])
    seen = sample("a", invisible_sources=["prior", "trait"])
    drop = dict(kind="focus_lost", actor="c")
    shine = [
        triggered(
            trigger,
            events=[seen, drop, seen],
            expect={
                "result.actors.a.state.hp": 49,
                "result.trace.0.suppressed": True,
                "result.trace.0.incoming_advantage": True,
                "result.trace.2.invisible_benefits": True,
                "result.trace.2.invisible_sources": ["prior", "trait"],
            },
        ),
        triggered(
            trigger | dict(critical=True, dice=[1] * 4),
            expect={"result.actors.a.state.hp": 56},
        ),
        triggered(
            trigger | dict(dice=[1] * 3),
            slot=3,
            expect={"result.actors.a.state.hp": 57},
        ),
        triggered(trigger | dict(creature=False)),
        triggered(trigger | dict(dice=[])),
        triggered(trigger | dict(hit=False)),
        triggered(trigger, events=[seen | dict(distances=[])]),
        triggered(trigger | dict(kind="weapon")),
    ]
    cube = [dict(actor="lamp", inside=True, object=True, side=20)] + [
        dict(actor=k, inside=True, object=False, side=20, save=roll("Dexterity", face))
        for k, face in (("a", 1), ("b", 14))
    ]

    def outline(*events, expected=None, **kw):
        return case(dict(color="blue", cube=cube, distance=40) | kw, events, expected)

    duo = seen | dict(distances=[dict(origin=k, feet=1) for k in ["a", "lamp"]])
    reveal = [
        outline(
            duo,
            expected={
                "result.illumination.emitters": ["a", "lamp"],
                "result.trace.0.suppressed": True,
                "result.trace.0.incoming_advantage": True,
            },
        ),
        outline(
            duo | dict(observer_sees=False),
            expected={"result.trace.0.incoming_advantage": False},
        ),
        outline(
            duo | dict(target="b"),
            expected={
                "result.trace.0.invisible_benefits": True,
                "result.trace.0.ambient": "Dim Light",
            },
        ),
        outline(cube=cube * 2),
        outline(color="red"),
        outline(distance=61),
        outline(cube=[cube[0] | dict(save={})]),
        outline(cube=[cube[1] | dict(side=21)]),
    ]
    hurl = use(target="a", distance=60, attack=roll("attack", 16), dice=[4])

    def fire(*events, expected=None, **kw):
        return case(
            dict(target="c", free_hand=True, level=1) | kw,
            events,
            expected,
            actors={"a": {"ac": 12}},
            mode="bonus",
        )

    thrown = [
        fire(
            sample("c"),
            expected={
                "result.trace.0.ambient": "Bright Light",
                "result.grant.action": "Magic",
            },
        ),
        fire(hurl, expected={"result.actors.a.state.hp": 56}),
        fire(
            hurl | dict(dice=[3, 4]), level=5, expected={"result.actors.a.state.hp": 53}
        ),
        fire(hurl | dict(distance=61)),
        fire(hurl, hurl),
        fire(hurl | dict(action="Bonus Action")),
        fire(free_hand=False),
        fire(hurl, level=5),
    ]
    return dict(
        spell_daylight=zones(False),
        spell_darkness=zones(True),
        spell_faerie_fire=reveal,
        spell_shining_smite=shine,
        spell_produce_flame=thrown,
    )
