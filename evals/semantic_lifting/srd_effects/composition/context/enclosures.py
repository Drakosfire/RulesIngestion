"""Crossing and combination oracles. Inputs are observations, never decisions."""

from ..agency.cases import run, cases
from ..interaction.wards import intent, path
from ..interaction.detection import source
from ..linked.hit import roll
from .predicates import test, use, area, chosen, touch, attributes, mute
from .entities import group, act, raise_group, remains, make, issue, dragon, wound


def normalize(g, key):
    """Convergence edits on the evidence owner only. Preserve the duplicated assertion."""
    from semantic_lifting.reviewed import require

    for k in g.links(key, "has_rule"):
        node = g.nodes[k]
        m = node.get("mechanics", {})
        if m.get("recipients_scope") == "single" and "requires_willing_target" in m:
            require(
                m["requires_willing_target"] is True and "requires_willing" not in m,
                "inconsistent consent",
            )
            m["requires_willing"] = m.pop("requires_willing_target")
        if m.get("recipients_scope") == "all_in_sphere" and "base_slot" in m:
            require(m["base_slot"] == g.nodes[key]["level"], "inconsistent base")
            node["semantics"]["verified_base_slot"] = m.pop("base_slot")


def cost(n):
    return dict(id="dust", gp=n, eligible=True, revision=1, owner="c")


def ring(**kw):
    return (
        dict(
            types=["Undead", "Fey"],
            reverse=False,
            distance=10,
            visible=True,
            ground=True,
        )
        | kw
    )


def circle(events, expect=None, *, at=None, gp=100, others=(), **kw):
    return run(
        events,
        expect,
        mode="extended",
        progress=10,
        actors=dict(a=dict(type="Fey"), b=dict(type="Human")),
        data=dict(placement=at or ring(), material=cost(gp), sources=list(others)),
        **kw,
    )


def chamber(*options, **kw):
    return dict(distance=120, options=list(options), side=100, consecutive_days=1) | kw


def room(at, events, expect=None, **kw):
    return run(
        events, expect, data=dict(placement=at), mode="extended", progress=100, **kw
    )


def yes(*bits):
    return {f"trace.{i}.allowed": b for i, b in enumerate(bits)}


def portal(n, channel="teleport", ability="Charisma", **kw):
    return intent(channel, route=path(**kw) | dict(save=roll(ability, n)))


def remove(**kw):
    return dict(kind="dispel", confirmed=True) | kw


def controls():
    channels = chamber(
        "perimeter_sound",
        "perimeter_vision",
        "divination_sensor",
        "divination_creature_target",
        "teleport_boundary",
        "planar_travel_inside",
    )
    sensor = intent("sensor", school="Divination")
    target = intent("targeting", school="Divination", level=3)
    inside = path(True, True, False)
    entry = intent(willing=True)
    return {
        "spell_magic_circle": cases(
            circle(
                [
                    entry,
                    intent(willing=False),
                    intent(who="b", willing=True),
                    intent(willing=True, route=path(True, False)),
                ],
                yes(False, True, True, True)
                | {"expiry": 610, "initial.height": 20, "initial.radius": 10},
            ),
            circle(
                [portal(13), portal(14), portal(7, "planar")], yes(False, True, False)
            ),
            circle(
                [
                    entry,
                    intent(willing=True, route=path(True, False)),
                    intent("possession"),
                    intent("Frightened", route=path(True, False)),
                ],
                yes(True, False, True, False),
                at=ring(reverse=True),
            ),
            circle(
                [
                    intent("Charmed"),
                    intent("possession"),
                    intent("Frightened", who="b"),
                    intent("Charmed", route=path(True, True, False)),
                ],
                yes(False, False, True, False),
            ),
            circle(
                [
                    test(faces=(15, 3), paths=dict(z=path())),
                    test(paths=dict(z=path(True, False))),
                    test(actor="b", target="a"),
                ],
                {"trace.0.total": 3, "trace.1.total": 9, "trace.2.total": 9},
            ),
            circle(
                [entry | dict(tick=610), entry | dict(tick=1210)],
                yes(False, True) | {"expiry": 1210},
                slot=4,
            ),
            circle([entry], gp=99),
            circle([entry], at=ring(visible=False)),
            circle([entry], at=ring(types=["Human"])),
            circle([intent()]),
            circle([portal(17, ability="Wisdom")]),
            circle([intent("planar")]),
            circle([entry], at=ring(types=[])),
            circle([entry], at=ring(distance=11)),
            circle([entry | dict(paths={})]),
        ),
        "spell_private_sanctum": cases(
            room(
                channels,
                [
                    intent("sound"),
                    intent("sight", sense="Darkvision"),
                    sensor,
                    target,
                    intent("teleport"),
                    intent("planar", route=inside),
                ],
                yes(*[False] * 6),
            ),
            room(
                chamber("perimeter_sound"),
                [
                    intent("sound"),
                    intent("sight"),
                    intent("sound", route=inside),
                    target,
                    intent("teleport"),
                ],
                yes(False, True, True, True, True),
            ),
            room(
                channels,
                [
                    sensor | dict(school="Illusion"),
                    target | dict(school="Evocation"),
                    intent("teleport", route=inside),
                    intent("planar", route=path(False, False, False)),
                    intent("physical"),
                ],
                yes(True, True, True, True, True),
            ),
            room(
                channels,
                [
                    sensor | dict(paths=dict(z=inside)),
                    sensor | dict(paths=dict(z=path(False, False, True))),
                    target | dict(paths=dict(z=path(True, False))),
                ],
                yes(False, False, True),
            ),
            room(
                channels | dict(side=200, consecutive_days=364, same_site=True),
                [intent("sound", tick=14500)],
                yes(True) | {"expiry": 14500, "initial.side": 200},
                slot=5,
            ),
            room(
                channels | dict(consecutive_days=365, same_site=True),
                [
                    intent("sound", tick=14500),
                    remove(tick=14500),
                    intent("sound", tick=14500),
                ],
                {"trace.0.allowed": False, "trace.2.allowed": True, "expiry": None},
            ),
            room(chamber("perimeter_sound", side=101), []),
            room(chamber("perimeter_sound", side=4), []),
            room(chamber("malformed"), []),
            room(chamber("perimeter_sound", consecutive_days=365), []),
            room(channels, [intent("sensor")]),
            room(channels, [intent("sound", route=path(crosses=False))]),
        ),
    }


def candidates():
    def prison(events, want=None, *, form="box", side=10, gp=1500, **kw):
        place = (
            dict(
                distance=100,
                side=side,
                form=form,
                complete=True,
                occupants=[
                    dict(actor=k, fit=v)
                    for k, v in zip("abc", ("full", "partial", "oversize"), strict=True)
                ],
            )
            | kw
        )
        return run(events, want, data=dict(placement=place, material=cost(gp)))

    out = path(True, False)
    return {
        "spell_forcecage": cases(
            prison(
                [
                    intent(route=out),
                    intent("matter"),
                    intent("casting", level=5),
                    intent("ethereal"),
                    intent("effect", route=out, level=2),
                ],
                yes(*[False] * 5)
                | {
                    "initial.placement.a": "trapped",
                    "initial.placement.b": "push_outward",
                    "initial.placement.c": "push_outward",
                },
            ),
            prison(
                [
                    portal(2, start=True, end=False),
                    portal(14, "planar", start=True, end=False),
                    intent("casting", level=2),
                    intent("ethereal"),
                ],
                yes(False, True, True, False)
                | {"trace.0.wasted": True, "initial.bar_half_inches": 1},
                form="cage",
                side=20,
            ),
            prison(
                [
                    remove(),
                    intent(route=out),
                    dict(kind="focus_lost", actor="c"),
                    intent(route=out),
                ],
                {
                    "trace.0.active": True,
                    "trace.1.allowed": False,
                    "trace.3.allowed": True,
                },
            ),
            prison([], side=11),
            prison([], gp=1499),
            prison([], complete=False),
            prison([], form="wall"),
            prison([], occupants=[dict(actor="a", fit="uncertain")]),
            prison([intent("teleport", route=out)]),
        )
    }


def combined():
    future = source("foresight", 9, recipients=[touch()])
    quick = source(
        "haste", 3, recipients=[dict(actor="a", willing=True, visible=True, feet=5)]
    )
    second = source("magic_circle", 3, dc=14, placement=ring())

    def slowed(events, want=None):
        return run(events, want, data=area() | dict(sources=[quick]))

    def risen(events, want=None, prior=second):
        return raise_group(
            events, want, data=dict(renew=False, create=[remains()], sources=[prior])
        )

    def pet(events, want=None):
        return make(
            events,
            want,
            data=dragon() | dict(sources=[future | dict(recipients=[touch("pet")])]),
        )

    both = intent(willing=True, paths=dict(z=path(), other=path()))
    enter = intent(who="pet", willing=True, paths=dict(other=path()))
    foe = dict(
        kind="entity_condition", effect="foreign", entity="pet", condition="Frightened"
    )
    attack = test(paths=dict(z=path()))
    mark = mute(by="one")
    exit_one = mute("restore", by="one")
    return {
        "spell_magic_circle": cases(
            circle(
                [
                    attack,
                    test(target="d", paths=dict(z=path(True, False)), faces=(9, 18)),
                ],
                {"trace.0.mode": "normal", "trace.1.total": 18},
                others=[future],
            ),
            circle(
                [both, remove(), both],
                {
                    "trace.0.denied_by": ["other", "z"],
                    "trace.2.denied_by": ["other"],
                    "sources.other.active": True,
                },
                others=[second],
            ),
            circle(
                [both, remove(source="other"), both],
                {"trace.0.denied_by": ["z"], "trace.2.denied_by": ["z"]},
                others=[second | dict(placement=ring(reverse=True))],
            ),
            circle(
                [mark, mute(by="two"), exit_one, both, mute("restore", by="two"), both],
                {"trace.3.allowed": True, "trace.5.allowed": False, "expiry": 610},
            ),
            circle(
                [mark, both | dict(tick=610)],
                {"trace.1.allowed": True, "active": False},
            ),
            circle([mark, exit_one | dict(tick=610)]),
            circle([attack]),
            circle([both], others=[second | dict(revision=0)]),
        ),
        "spell_slow": cases(
            slowed(
                [attributes(), use(), use(extra=True), use("hide", "Bonus Action")],
                {
                    "trace.0.ac": 15,
                    "trace.0.speed": 30,
                    "trace.1.allowed": True,
                    "trace.2.allowed": True,
                    "trace.3.allowed": False,
                },
            ),
            slowed(
                [use("hide", "Bonus Action"), use(extra=True), use()],
                yes(True, False, False),
            ),
            slowed(
                [mute(), attributes(), mute("restore"), attributes()],
                {"trace.1.speed": 60, "trace.3.speed": 30},
            ),
            slowed([use(extra=True), use(extra=True)]),
        ),
        "spell_summon_dragon": cases(
            pet(
                [
                    issue(),
                    test(actor="pet", target="a", faces=(5, 19)),
                    foe,
                    foe | dict(condition="Prone", effect="admitted"),
                    wound(),
                    act(),
                ],
                {
                    "trace.1.total": 19,
                    "trace.2.immune": True,
                    "trace.3.immune": False,
                    "actors.pet.conditions.admitted": "Prone",
                    "actors.pet.state.hp": 44,
                    "trace.5.order": "defend",
                },
            ),
            pet(
                [wound("c"), dict(kind="focus_lost", actor="c"), wound("c")],
                {
                    "actors.c.state.hp": 42,
                    "actors.pet.origin.present": False,
                    "sources.other.active": True,
                },
            ),
            pet(
                [mute(), wound("c"), mute("restore"), wound("c")],
                {"actors.c.state.hp": 42, "actors.pet.origin.present": True},
            ),
            pet([issue(), mute(), act()]),
        ),
        "spell_animate_dead": cases(
            risen(
                [group("pet", intent="enter"), enter, act()],
                {
                    "trace.1.allowed": False,
                    "trace.2.order": "enter",
                    "actors.pet.origin.present": True,
                },
            ),
            risen(
                [enter, remove(source="other"), enter],
                {"trace.0.allowed": False, "trace.2.allowed": True, "active": True},
            ),
            risen(
                [group("pet"), act(), act(turn=2, tick=14410)],
                {
                    "trace.1.order": "defend",
                    "trace.2.free": True,
                    "actors.pet.origin.controller": None,
                    "actors.pet.origin.present": True,
                },
            ),
            risen(
                [use(actor="c", owner="c", turn=0), group("pet")],
                {
                    "trace.0.allowed": True,
                    "trace.1.allowed": False,
                    "actors.pet.origin.controller": "c",
                },
                source("slow", 3, dc=14, start=1, **area(chosen("c"))),
            ),
            risen([group("pet"), enter | dict(paths={})]),
        ),
    }
