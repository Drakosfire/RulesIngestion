"""Independent observed facts for mode grants and spatial transitions."""

from ..linked.hit import roll
from ..interaction.detection import source, hut
from ..interaction.wards import path
from .cases import cases, run, ask


def grant(*ids, **extra):
    return dict(
        recipients=[dict(actor=x, willing=True, touch=True, feet=30) for x in ids],
        **extra,
    )


def walk(**kw):
    return (
        dict(
            kind="travel_step",
            mode="fly",
            owner="a",
            turn=1,
            speed=30,
            feet=45,
            already_spent=0,
        )
        | kw
    )


def jump_to(**kw):
    return (
        dict(
            kind="relocate",
            actor="c",
            visible=True,
            feet=30,
            destination="hill",
            companions=[],
            arrivals={"c": dict(space="hill", status="open")},
        )
        | kw
    )


def arrived(**kw):
    return (
        dict(
            cost=0,
            arrivals=dict(c="hill"),
            crosses=False,
            provokes=False,
            equipment=True,
        )
        | kw
    )


def controls():
    step = walk()
    fall = dict(
        kind="elapse", tick=100, support=dict(a=dict(aloft=True, can_stop=False))
    )
    end = dict(
        kind="focus_lost", actor="c", support=dict(a=dict(aloft=True, can_stop=True))
    )
    unseat = dict(kind="suppress", by="x", support=dict(a=dict(aloft=False)))
    data = grant("a")
    both = grant("a", "b")
    other = source("fly", 3, **grant("a"))
    return {
        "spell_fly": cases(
            run(
                [step, fall | dict(turn=1, owner="a")],
                {
                    "initial.mode.hover": True,
                    "trace.0.left": 15,
                    "trace.1.falls.a": True,
                    "active": False,
                },
                data=data,
            ),
            run([end], {"trace.0.falls.a": False, "active": False}, data=data),
            run(
                [unseat, dict(kind="restore", by="x"), step],
                {"trace.0.falls.a": False, "trace.2.allowed": True},
                data=data,
            ),
            run(
                [dict(kind="end"), walk(source="other")],
                {"trace.0": {"effective": False}, "trace.1.left": 15},
                data=grant("a", sources=[other]),
            ),
            ask(
                walk(actor="b", owner="b", feet=60),
                dict(allowed=True, cost=60, left=0),
                data=both,
                slot=4,
            ),
            ask(
                walk(paths={"other": path()}),
                dict(allowed=False),
                data=grant("a", sources=[hut()]),
            ),
            ask(
                dict(kind="displace", observed=True, feet=5),
                dict(forced="a", feet=5, movement_cost=0),
                data=data,
            ),
            run([step, walk(already_spent=45, feet=16)], data=data),
            run([step, step], data=data),
            run([fall], data=both, slot=4),
            ask(step, data=both),
            ask(step, data=grant("a", "a"), slot=4),
            ask(step, data=grant("b")),
            ask(
                step, data=dict(recipients=[dict(actor="a", touch=True, willing=False)])
            ),
        ),
        "spell_misty_step": cases(
            ask(jump_to(), arrived(), mode="bonus"),
            ask(jump_to(feet=5), arrived(), mode="bonus"),
            ask(
                jump_to(paths=dict(other=path())),
                dict(allowed=False),
                mode="bonus",
                data=dict(sources=[hut()]),
            ),
            ask(
                jump_to(paths=dict(other=path(False, False, False))),
                arrived(),
                mode="bonus",
                data=dict(sources=[hut()]),
            ),
            ask(jump_to(feet=31), mode="bonus"),
            ask(jump_to(visible=False), mode="bonus"),
            ask(
                jump_to(arrivals=dict(c=dict(space="hill", status="creature"))),
                mode="bonus",
            ),
            ask(jump_to(companions=[dict(id="a", willing=True)]), mode="bonus"),
            ask(jump_to()),
        ),
    }


def candidates():
    g = grant("a")
    climb = walk(mode="climb", feet=30)
    dash = dict(
        kind="dash",
        actor="c",
        turn=1,
        action="Bonus Action",
        available=True,
        can_act=True,
        speed=40,
    )
    retreat = dict(speed=30)
    leap = walk(kind="leap", feet=30)
    surface = walk(mode="surface", feet=15)
    below = walk(
        kind="submerge", fall=False, action="Bonus Action", available=True, can_act=True
    )
    air = dict(kind="respire")
    plus = dict(add="water", replace=False)
    link = dict(
        entry="in",
        exit="out",
        entry_kind="plant",
        exit_kind="plant",
        size="Large",
        inanimate=True,
        seen=True,
        same_plane=True,
        feet=10,
    )
    portal = walk(kind="traverse", entry="in", exit="out", at_entry=True)
    connected = dict(link=link)
    companion = dict(id="a", willing=True, feet=5)
    pair = jump_to(
        companions=[companion],
        arrivals=dict(
            c=dict(space="hill", status="open"),
            a=dict(space="side", status="open", offset=5),
        ),
    )
    door = pair | dict(selection="visualized", feet=500)
    collision = jump_to(
        selection="seen",
        arrivals=dict(c=dict(space="hill", status="creature")),
        dice=[4] * 4,
    )
    failed = door | dict(
        dice=[3] * 4,
        arrivals=door["arrivals"]
        | dict(a=dict(space="side", offset=5, status="objects_completely_fill")),
    )
    recall = jump_to(
        sanctuary="hill",
        designate=False,
        arrivals=dict(c=dict(space="next", status="open", nearest=True)),
    )
    focus = dict(
        material=dict(
            id="fork", plane="lake", owner="c", revision=1, gp=250, eligible=True
        )
    )
    planar = pair | dict(
        hands_linked=True, same_plane=False, plane="lake", circle=False, gm_choice=True
    )
    circle = planar | dict(
        circle=True,
        small=True,
        known_sigil=True,
        arrivals={k: v | dict(nearest=True) for k, v in pair["arrivals"].items()},
    )
    remove = dict(remove=dict(id="a", visible=True, feet=60, origin="bank"))
    escape = walk(
        kind="escape",
        action="Study",
        can_act=True,
        available=True,
        roll=roll("Intelligence (Investigation)", 20),
        returns=dict(z=dict(occupied=False)),
    )
    retry = escape | dict(roll=roll("Intelligence (Investigation)", 19))
    reaction = dict(
        kind="reaction_move",
        visible=True,
        feet=60,
        dice=[3] * 3,
        save=roll("Wisdom", 9),
        reaction_available=True,
        can_react_after_damage=True,
        route=dict(safest=True, maximum=True, away=True, feet=30),
    )
    return {
        "spell_spider_climb": cases(
            run(
                [climb],
                {
                    "initial.mode.ceilings": True,
                    "initial.mode.hands_free": True,
                    "trace.0.left": 0,
                },
                data=g,
            ),
            ask(
                climb | dict(speed=45),
                dict(allowed=True, left=15, cost=30),
                data=grant("a", "b"),
                slot=3,
            ),
            ask(
                climb | dict(paths=dict(other=path())),
                dict(allowed=False),
                data=g | dict(sources=[hut()]),
            ),
            ask(climb | dict(speed=25), data=g),
            ask(climb, data=grant("a", "b")),
        ),
        "spell_jump": cases(
            ask(leap, dict(allowed=True, cost=10, left=20), data=g, mode="bonus"),
            ask(
                leap | dict(speed=10),
                dict(allowed=True, cost=10, left=0),
                data=grant("a", "b"),
                slot=2,
                mode="bonus",
            ),
            run(
                [leap, leap | dict(turn=2)], {"trace.1.left": 20}, data=g, mode="bonus"
            ),
            run([leap, leap | dict(already_spent=10)], data=g, mode="bonus"),
            ask(leap | dict(feet=31), data=g, mode="bonus"),
        ),
        "spell_water_breathing": cases(
            ask(air, plus, data=g),
            ask(air, plus, data=g, progress=100, mode="ritual"),
            ask(air | dict(tick=14400), dict(allowed=False), data=g),
            ask(air, data=grant("c")),
            ask(air, data=dict(recipients=[dict(actor="a", feet=31, willing=True)])),
        ),
        "spell_water_walk": cases(
            ask(surface, dict(allowed=True, cost=15, left=15), data=g),
            ask(below, dict(passes=True, heat_unchanged=True), data=g),
            ask(
                dict(kind="submerge", fall=True),
                dict(passes=True, heat_unchanged=True),
                mode="ritual",
                progress=100,
                data=g,
            ),
            ask(below | dict(available=False), data=g),
            run([below, below], data=g),
        ),
        "spell_expeditious_retreat": cases(
            run(
                [dash],
                {"initial.extra": 30, "trace.0.extra": 40},
                mode="bonus",
                data=retreat,
            ),
            run(
                [dash, dash | dict(turn=2)],
                {"trace.1.extra": 40},
                mode="bonus",
                data=retreat,
            ),
            run(
                [dict(kind="focus_lost", actor="c")],
                {"active": False},
                mode="bonus",
                data=retreat,
            ),
            run([dash, dash], mode="bonus", data=retreat),
            ask(dash | dict(turn=0), mode="bonus", data=retreat),
        ),
        "spell_transport_via_plants": cases(
            ask(portal, dict(allowed=True, cost=5, left=25), data=connected),
            ask(portal | dict(tick=10), dict(allowed=False), data=connected),
            ask(
                portal | dict(speed=5),
                dict(allowed=True, cost=5, left=0),
                data=connected,
            ),
            ask(portal, data=dict(link=link | dict(same_plane=False))),
            ask(portal | dict(exit="wrong"), data=connected),
        ),
        "spell_dimension_door": cases(
            ask(door, arrived(arrivals=dict(c="hill", a="side"))),
            run([collision], {"trace.0.arrival": False, "trace.0.damage.c.amount": 16}),
            run(
                [failed], {"trace.0.damage.a.amount": 12, "trace.0.damage.c.amount": 12}
            ),
            ask(door | dict(feet=501)),
            ask(door | dict(companions=[companion | dict(willing=False)])),
            ask(collision | dict(dice=[7] * 4)),
        ),
        "spell_word_of_recall": cases(
            ask(recall, arrived(arrivals=dict(c="next"))),
            ask(recall | dict(sanctuary=None), dict(arrival=False)),
            ask(
                jump_to(designate=True, present=True, site="temple"),
                dict(designate="temple", caster="c"),
            ),
            ask(recall | dict(sanctuary="elsewhere")),
            ask(recall | dict(companions=[companion | dict(feet=6)])),
        ),
        "spell_plane_shift": cases(
            ask(planar, arrived(arrivals=dict(c="hill", a="side")), data=focus),
            ask(circle, arrived(arrivals=dict(c="hill", a="side")), data=focus),
            ask(planar | dict(companions=[]), arrived(), data=focus),
            ask(planar | dict(same_plane=True), data=focus),
            ask(planar | dict(plane="elsewhere"), data=focus),
            ask(circle | dict(known_sigil=False), data=focus),
        ),
        "spell_maze": cases(
            run(
                [escape],
                {
                    "initial.space": "demiplane",
                    "trace.0.passed": True,
                    "trace.0.returns.z.space": "bank",
                    "active": False,
                },
                data=remove,
            ),
            run(
                [retry, escape | dict(turn=2)],
                {"trace.0.passed": False, "trace.1.passed": True},
                data=remove,
            ),
            run(
                [
                    dict(
                        kind="elapse",
                        tick=100,
                        returns=dict(z=dict(occupied=True, nearest_free="door")),
                    )
                ],
                {"trace.0.returns.z.space": "door"},
                data=remove,
            ),
            run([retry, escape], data=remove),
            ask(escape | dict(returns={}), data=remove),
        ),
        "spell_dissonant_whispers": cases(
            run(
                [reaction],
                {
                    "trace.0.damage.amount": 9,
                    "trace.0.reaction": True,
                    "trace.0.feet": 30,
                },
            ),
            run(
                [reaction | dict(save=roll("Wisdom", 14))],
                {"trace.0.damage.amount": 4, "trace.0.reaction": False},
            ),
            run(
                [reaction | dict(reaction_available=False, dice=[2] * 4)],
                {"trace.0.damage.amount": 8, "trace.0.feet": 0},
                slot=2,
            ),
            ask(reaction | dict(route={})),
            ask(reaction | dict(visible=False)),
        ),
    }
