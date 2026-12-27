"""Behavioral oracles plus predeclared independent-source combinations."""

from .cases import run, ask, cases
from .movement import grant, jump_to, walk
from .communication import whisper, reading
from ..interaction.wards import path
from ..interaction.detection import source, hut
from ..linked.hit import roll


def subject(actor="a", score=8, **kw):
    return dict(actor=actor, visible=True, feet=20, save=roll("Wisdom", score)) | kw


def choose(who="a", turn=1, **kw):
    return dict(kind="decide", actor=who, owner=who, turn=turn) | kw


def word(option="halt", *people):
    return dict(
        subjects=list(people) or [subject(next_turn=1)], spoken=True, option=option
    )


def course(*people):
    return dict(
        subjects=list(people) or [subject(hears=True, understands=True)],
        instruction=dict(id="fetch", words=25, achievable=True, obvious_damage=False),
    )


def road(**kw):
    return (
        dict(
            mode="walk",
            feet=30,
            speed=30,
            qualifies=True,
            available=True,
            distance_after=5,
        )
        | kw
    )


def order(**kw):
    return (
        dict(
            kind="order",
            actor="c",
            to="a",
            same_plane=True,
            channel_open=True,
            intent="guard",
        )
        | kw
    )


def damage(**kw):
    return dict(kind="harm", taken=4, relation="other") | kw


def authority(category):
    data = dict(subjects=[subject(fighting=False)])
    actors = dict(a=dict(type=category))
    return data, actors


def controls():
    turn = choose()
    attack = dict(kind="permission", method="attack", target="c")
    return {
        "spell_command": cases(
            run(
                [turn, choose(kind="turn_end")],
                {
                    "trace.0.orders.z.moves": False,
                    "trace.0.orders.z.action": False,
                    "trace.0.orders.z.bonus_action": False,
                    "active": False,
                },
                data=word(),
            ),
            run(
                [turn],
                {
                    "trace.0.orders.z.drops_held_items": True,
                    "trace.0.orders.z.ends_turn": True,
                },
                data=word("drop"),
            ),
            run([turn], {"trace.0.orders.z.condition": "Prone"}, data=word("grovel")),
            run(
                [choose(route=road())],
                {"trace.0.move.ends_turn": True},
                data=word("approach"),
            ),
            run(
                [choose(route=road())],
                {"trace.0.orders.z.movement": "away_fastest_available"},
                data=word("flee"),
            ),
            run(
                [turn, choose("b", 2)],
                {"trace.0.free": False, "trace.1.free": True, "active": False},
                data=word("halt", subject(next_turn=1), subject("b", 14, next_turn=2)),
                slot=2,
            ),
            ask(choose(turn=2), data=word()),
            ask(turn, data=word("invent")),
            ask(
                turn,
                data=word("halt", subject(next_turn=1), subject(next_turn=1)),
                slot=2,
            ),
            ask(turn, data=word() | dict(spoken=False)),
        ),
        "spell_suggestion": cases(
            run(
                [attack, turn, choose(kind="completed", intent="fetch")],
                {
                    "trace.0.allowed": False,
                    "trace.0.social_advantage": ["c"],
                    "trace.1.orders.z.pursue": "fetch",
                    "active": False,
                },
                data=course(),
            ),
            run(
                [damage(), damage(relation="caster_ally"), turn],
                {"trace.0.active": True, "trace.1.ended": True, "trace.2.free": True},
                data=course(),
            ),
            run(
                [turn],
                {"trace.0.free": True},
                data=course(),
                actors={"a": {"immunities": ["Charmed"]}},
            ),
            run(
                [turn],
                {"trace.0.free": True},
                data=course(subject(score=14, hears=True, understands=True)),
            ),
            ask(turn, data=course(subject(hears=False, understands=True))),
            ask(turn, data=course(subject(hears=True, understands=False))),
            *(
                ask(
                    turn,
                    data=course() | dict(instruction=course()["instruction"] | update),
                )
                for update in [
                    dict(words=26),
                    dict(achievable=False),
                    dict(obvious_damage=True),
                    dict(achievable=None),
                ]
            ),
        ),
    }


def delegated(category, slot, rounds):
    data, actors = authority(category)

    def sample(events, checks=None, **kw):
        return run(events, checks, data=data | kw.pop("input", {}), actors=actors, **kw)

    command = order()
    reaction = order(
        kind="delegate", cycle=dict(a=1, c=1), reaction_ready=dict(a=True, c=True)
    )
    return cases(
        sample(
            [
                command,
                choose(),
                choose(kind="completed", intent="guard"),
                choose(turn=2),
            ],
            {
                "trace.0.cost": 0,
                "trace.1.orders.z.obey": "guard",
                "trace.3.free": True,
                "trace.3.guidance.z": "self_protection",
            },
        ),
        sample(
            [order(same_plane=False), choose()],
            {"trace.0.delivered": False, "trace.1.free": True, "expiry": rounds},
            slot=slot,
        ),
        sample([reaction], {"trace.0.use": ["c", "a"]}),
        sample(
            [damage(save=roll("Wisdom", 5)), damage(save=roll("Wisdom", 14)), choose()],
            {"trace.0.active": True, "trace.1.ended": True, "trace.2.free": True},
        ),
        sample(
            [choose()],
            {"active": False},
            input=dict(subjects=[subject(fighting=True, save=roll("Wisdom", 4, 18))]),
        ),
        sample([reaction, reaction]),
        sample([damage()]),
        sample([reaction | dict(reaction_ready=dict(a=False, c=True))]),
        sample([order(actor="d")]),
        sample([order()], input=dict(subjects=[subject(fighting=True)])),
    )


def candidates():
    mass = course(*(subject(k, hears=True, understands=True) for k in "ab"))
    direct = dict(
        kind="direct",
        actor="c",
        horizontal=True,
        action="Bonus Action",
        available=True,
        can_act=True,
        next=dict(a=1),
        direction="north",
    )
    moved = choose(
        kind="moved",
        direction="north",
        safest=True,
        maximum=True,
        save=roll("Wisdom", 15),
    )
    chosen = dict(subjects=[subject()])

    def comp(events, want=None):
        return run(events, want, data=chosen)

    contract = dict(
        subjects=[subject(hears=True, understands=True)],
        instruction=dict(id="guard", certain_death=False),
    )

    def geas(events, want=None, **kw):
        return run(
            events,
            want,
            mode="extended",
            progress=10,
            data=contract | kw.pop("input", {}),
            **kw,
        )

    breach = dict(kind="breach", counter_to_instruction=True, day=1, dice=[2] * 5)
    sphere = dict(complete=True, center_feet=90, subjects=[subject(radius_feet=10)])

    def table(face, want=None, **facts):
        return run(
            [
                choose(rolls=dict(z=dict(behavior=face, actor="a") | facts)),
                choose(kind="turn_end", save=roll("Wisdom", 15)),
            ],
            want,
            data=sphere,
        )

    return {
        "spell_mass_suggestion": cases(
            run(
                [damage(relation="caster"), choose("b")],
                {"trace.0.active": True, "trace.1.orders.z.pursue": "fetch"},
                data=mass,
            ),
            run(
                [
                    choose(kind="completed", intent="fetch"),
                    choose("b", 2, kind="completed", intent="fetch"),
                ],
                {"trace.0.active": True, "active": False},
                data=mass,
            ),
            run(
                [choose()],
                {"expiry": 366 * 14400, "trace.0.free": False},
                data=mass,
                slot=9,
            ),
            ask(choose(), data=course(subject(hears=False, understands=True))),
        ),
        "spell_dominate_beast": delegated("Beast", 7, 4800),
        "spell_dominate_person": delegated("Humanoid", 6, 100),
        "spell_dominate_monster": delegated("Dragon", 9, 4800),
        "spell_compulsion": cases(
            comp(
                [direct, choose(route=road()), moved],
                {"trace.1.orders.z.direction": "north", "trace.2.ended": True},
            ),
            comp([direct, moved | dict(save=roll("Wisdom", 3))], {"active": True}),
            comp([choose()], {"trace.0.free": True, "trace.0.social_advantage": ["c"]}),
            comp([direct, direct]),
            comp([direct | dict(horizontal=False)]),
            comp([direct, moved | dict(safest=False)]),
        ),
        "spell_geas": cases(
            geas(
                [breach, dict(kind="breach", counter_to_instruction=True, day=1)],
                {"trace.0.damage.amount": 10, "trace.1.damage": None},
            ),
            geas(
                [dict(kind="remedy", cause="spell_remove_curse")],
                {"expiry": None, "active": False},
                slot=9,
            ),
            geas(
                [choose()],
                {"expiry": 365 * 14400 + 10, "trace.0.guidance.z.risk": "guard"},
                slot=7,
            ),
            geas(
                [choose()],
                {"active": False},
                input=dict(subjects=[subject(hears=True, understands=False)]),
            ),
            geas(
                [choose()],
                {"active": False},
                input=dict(instruction=dict(id="x", certain_death=True)),
            ),
            geas([breach, breach]),
            geas([breach | dict(dice=[11] * 5)]),
        ),
        "spell_confusion": cases(
            table(
                1,
                {"trace.0.orders.z.direction": "north", "active": False},
                direction_die=1,
            ),
            table(5, {"trace.0.orders.z.action": False}),
            table(
                7, {"trace.0.orders.z.melee": "b"}, within_reach=["b"], random_index=0
            ),
            table(8, {"trace.0.orders.z.action": False}, within_reach=[]),
            table(
                10,
                {
                    "trace.0.orders.z.blocked": ["Bonus Action", "Reaction"],
                    "trace.0.orders.z.behavior": "target_chooses",
                },
            ),
            table(11),
            table(1, direction_die=0),
            table(7, within_reach=["b"], random_index=2),
        ),
    }


def combined():
    skill = source("comprehend_languages", 1, caster="a")
    language = course(subject(hears=True, understands=False)) | dict(sources=[skill])
    mute = dict(kind="suppress", source="other", by="x")
    restore = mute | dict(kind="restore")
    traveler = source("fly", 3, **grant("a"))
    hut_source = hut() | dict(
        cast="room",
        caster="b",
        placement=dict(distance=0, fits=True, occupants=["b"], color="blue"),
    )
    crossing = dict(room=path())
    flight = grant("a", sources=[hut_source])
    body, actors = authority("Humanoid")
    control = source("suggestion", 2, dc=14, **course())
    duel = body | dict(sources=[control])
    link = dict(kind="mute_link", actor="c", by="x")
    retry = damage(save=roll("Wisdom", 18))

    def sample(events, checks=None, info=body):
        return run(events, checks, data=info, actors=actors)

    def gate(event, checks=None, **kw):
        return run([event], checks, data=dict(sources=[hut_source]), **kw)

    return {
        "spell_command": cases(
            run(
                [choose(route=road(mode="fly"))],
                {"trace.0.move.possible": False},
                data=word("approach"),
            ),
            run(
                [choose(route=road(mode="fly", feet=60))],
                {"trace.0.move.possible": True, "trace.0.move.ends_turn": True},
                data=word("approach") | dict(sources=[traveler]),
            ),
            run(
                [
                    mute | dict(support=dict(a=dict(aloft=False))),
                    choose(route=road(mode="fly")),
                ],
                {"trace.1.move.possible": False},
                data=word("approach") | dict(sources=[traveler]),
            ),
            run(
                [choose(route=road(paths=crossing))],
                {"trace.0.move.possible": False},
                data=word(
                    "approach",
                    subject(next_turn=1, paths=dict(room=path(False, False, False))),
                )
                | dict(sources=[hut_source]),
            ),
            run([choose()], data=word("approach")),
            run(
                [walk(source="other"), walk(source="other", turn=2)],
                {"trace.0.allowed": False, "trace.1.left": 15, "active": False},
                data=word() | dict(sources=[traveler]),
            ),
            run(
                [dict(kind="suppress", by="x"), walk(source="other")],
                {"trace.1.left": 15},
                data=word() | dict(sources=[traveler]),
            ),
            run(
                [
                    dict(
                        kind="displace",
                        source="other",
                        observed=True,
                        feet=10,
                        turn=1,
                        owner="a",
                    )
                ],
                {"trace.0.movement_cost": 0},
                data=word() | dict(sources=[traveler]),
            ),
        ),
        "spell_dominate_person": cases(
            sample([order(), choose()], {"trace.1.decision": "host_required"}, duel),
            sample(
                [order(), choose(ruling=dict(source="z", reason="host ruling"))],
                {
                    "trace.1.selected": "z",
                    "trace.1.orders.z.obey": "guard",
                    "trace.1.orders.other.pursue": "fetch",
                },
                duel,
            ),
            sample(
                [order(), retry, choose()],
                {"trace.1.ended": True, "trace.2.free": True},
            ),
            sample(
                [order(), link, order(intent="new"), choose()],
                {"trace.2.delivered": False, "trace.3.orders.z.obey": "guard"},
            ),
            sample(
                [link, order(), link | dict(kind="unmute_link"), order(), choose()],
                {
                    "trace.1.delivered": False,
                    "trace.3.delivered": True,
                    "trace.4.orders.z.obey": "guard",
                },
            ),
            sample(
                [order(), choose(ruling=dict(source="missing", reason="x"))], None, duel
            ),
        ),
        "spell_suggestion": cases(
            run([mute, choose()], {"trace.1.orders.z.pursue": "fetch"}, data=language),
            run(
                [
                    mute,
                    reading(actor="a", source="other"),
                    restore,
                    reading(actor="a", source="other"),
                ],
                {"trace.1.available": False, "trace.3.literal": True},
                data=language,
            ),
            run(
                [mute, damage(relation="caster"), choose()],
                {"trace.2.free": True},
                data=language,
            ),
            ask(choose(), data=course(subject(hears=True, understands=False))),
            run([whisper(source="other")], data=language),
        ),
        "spell_message": cases(
            gate(whisper(paths=crossing), {"trace.0.delivered": False}),
            gate(
                whisper(paths=dict(room=path(False, False, False))),
                {"trace.0.delivered": True},
            ),
            run(
                [dict(kind="suppress", source="room", by="x"), whisper(paths=crossing)],
                {"trace.1.delivered": True},
                data=dict(sources=[hut_source]),
            ),
            gate(whisper()),
        ),
        "spell_misty_step": cases(
            gate(jump_to(paths=crossing), {"trace.0.allowed": False}, mode="bonus"),
            gate(
                jump_to(paths=dict(room=path(False, False, False))),
                {"trace.0.arrivals.c": "hill"},
                mode="bonus",
            ),
            run(
                [jump_to(paths=crossing)],
                {"trace.0.arrivals.c": "hill"},
                mode="bonus",
                slot=4,
                data=dict(sources=[hut_source]),
            ),
            gate(jump_to(paths=crossing, visible=False), mode="bonus"),
        ),
        "spell_fly": cases(
            run([walk(paths=crossing)], {"trace.0.allowed": False}, data=flight),
            run(
                [walk(paths=dict(room=path(False, False, False)))],
                {"trace.0.allowed": True},
                data=flight,
            ),
            run(
                [
                    dict(kind="suppress", source="room", by="x"),
                    walk(paths=crossing),
                    dict(kind="restore", source="room", by="x", owner="a", turn=1),
                    walk(paths=crossing, turn=2),
                ],
                {"trace.1.allowed": True, "trace.3.allowed": False},
                data=flight,
            ),
            run([walk()], data=flight),
        ),
    }
