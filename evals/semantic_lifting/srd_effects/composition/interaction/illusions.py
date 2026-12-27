"""Behavior oracles compare observer responses separately from privileged state."""

from .wards import case, invalid, intent, path
from .detection import query, inspect, item, source, hut


def view(who="a", channel="sight", **kw):
    return (
        dict(
            kind="perceive",
            subject="x",
            actor=who,
            channel=channel,
            can_sense=True,
            true_sight=False,
            actual="stone",
        )
        | kw
    )


def touch(**kw):
    return view(channel="touch", kind="contact") | kw


def study(n=14, **kw):
    return (
        view(
            kind="study",
            actor="a",
            turn=1,
            owner="a",
            action="Study",
            skill="Intelligence (Investigation)",
            available=True,
            can_act=True,
            roll=dict(advantage=False, disadvantage=False, modifier=0, faces=[n]),
        )
        | kw
    )


def figure(**kw):
    return (
        dict(
            subject="x",
            presentation=dict(sight="door"),
            feet=10,
            side=5,
            depicts="object",
        )
        | kw
    )


def cast(f, events, expected=None, **kwargs):
    return case(dict(figure=f), events, expected, **kwargs)


def observe(f, events, values, **kw):
    return cast(f, events, {f"trace.{i}": v for i, v in enumerate(values)}, **kw)


def movement(feet, **kw):
    return (
        view(
            "c",
            kind="move_image",
            can_act=True,
            available=True,
            action="Magic",
            feet=feet,
            presentation=dict(sight="swinging"),
            natural_movement=True,
        )
        | kw
    )


def suite(first, *cases):
    negative = list(invalid(first))
    # A cantrip needs no ledger. An invalid opportunity still blocks the cast.
    for c in negative:
        if "ledger" in c["input"]:
            c["input"].pop("ledger")
            c["casting"] = {"available": False}
    return [first, *cases, *negative]


def controls():
    image = figure(mode="image")
    audio = dict(
        subject="x",
        presentation=dict(sound="whisper"),
        feet=30,
        mode="sound",
        pattern="discrete",
        within_volume=True,
    )
    minor = suite(
        observe(
            image,
            [view(), touch(), view(), view("b")],
            [
                dict(view="door"),
                dict(discerned=True),
                dict(view="door", faint=True),
                dict(view="door"),
            ],
        ),
        cast(
            audio,
            [
                view(channel="sound"),
                view("c", "sound", kind="sound", within_volume=True, content="roar"),
                view(channel="sound"),
                dict(kind="recast", actor="c"),
                view(channel="sound", actual=None),
            ],
            {
                "trace.0.view": "whisper",
                "trace.2.view": "roar",
                "trace.4.view": None,
                "active": False,
            },
        ),
        cast(
            audio | dict(pattern="continuous"),
            [study(channel="sound"), view(channel="sound", owner="a", turn=1)],
            {"trace.0.discerned": True, "trace.1.faint": True},
        ),
        cast(image, [view(tick=10)], {"active": False, "trace.0.view": "stone"}),
        cast(audio, [touch()]),
        cast(image | dict(side=6), []),
        cast(image | dict(depicts="creature"), []),
        cast(image | dict(presentation=dict(sight="oak", sound="noise")), []),
        cast(audio | dict(within_volume=False), []),
    )
    silent = suite(
        observe(
            figure(),
            [
                study(13),
                view(owner="a", turn=1),
                study(14, turn=2),
                view(owner="a", turn=2),
                view("b", owner="a", turn=2),
            ],
            [
                dict(discerned=False),
                dict(view="door"),
                dict(discerned=True),
                dict(view="stone", through=True),
                dict(view="door"),
            ],
        ),
        cast(
            figure(depicts="creature", side=15),
            [movement(60), view(), touch(), view()],
            {
                "trace.0.position": 60,
                "trace.1.view": "swinging",
                "trace.3.through": True,
            },
        ),
        cast(
            figure(),
            [view(true_sight=True), view(), dict(kind="focus_lost", actor="c"), view()],
            {
                "trace.0.view": "stone",
                "trace.1.view": "door",
                "trace.3.view": "stone",
                "active": False,
            },
        ),
        cast(figure(), [movement(61)]),
        cast(figure(), [movement(5), movement(10)]),
        cast(figure(), [study(), study()]),
        cast(figure(), [study(skill="Perception")]),
        cast(figure(), [movement(10, natural_movement=False)]),
    )
    return {"spell_minor_illusion": minor, "spell_silent_image": silent}


def candidates():
    actor = dict(
        subject="c",
        feet=0,
        same_limbs=True,
        height_delta=1,
        presentation={"sight": "guard"},
    )
    look = view(subject="c", actual="mage")
    disguise = suite(
        cast(
            actor,
            [look, touch(subject="c"), look],
            {
                "trace.0.view": "guard",
                "trace.1.mismatch": True,
                "trace.2": {"view": "guard"},
            },
        ),
        cast(
            actor,
            [
                study(subject="c"),
                look | dict(owner="a", turn=1),
                look | dict(actor="b", turn=1, owner="a"),
            ],
            {"trace.1.disguise": True, "trace.2": {"view": "guard"}},
        ),
        cast(actor, [look | dict(tick=600)], {"trace.0.view": "mage", "active": False}),
        cast(actor | dict(height_delta=2), []),
        cast(actor | dict(same_limbs=False), []),
    )
    terrain = figure(
        natural=True,
        side=150,
        presentation=dict(sight="lake", smell="marsh", sound="frogs"),
    )
    ground = view(object="natural")

    def patch(events, want=None, **kw):
        return cast(terrain | kw, events, want, mode="extended", progress=100)

    landscape = suite(
        patch(
            [ground, view(channel="smell", object="natural"), view(object="equipment")],
            {"trace.0.view": "lake", "trace.1.view": "marsh", "trace.2.view": "stone"},
        ),
        patch(
            [touch(obvious=True), ground, ground | dict(actor="b")],
            {"trace.1": {"view": "stone", "overlay": "lake"}, "trace.2.view": "lake"},
        ),
        patch(
            [touch(obvious=False), study(), ground | dict(turn=1, owner="a")],
            {"trace.0.discerned": False, "trace.2.overlay": "lake"},
        ),
        patch([], natural=False),
        patch([], side=100),
    )
    scene = figure(
        side=20,
        visible=True,
        presentation=dict(
            sight="flame", sound="crackle", temperature="warm", smell="wood"
        ),
    )
    major = suite(
        cast(
            scene,
            [view(channel="temperature"), touch(), view(), view(channel="sound")],
            {
                "trace.0.view": "warm",
                "trace.2.through": True,
                "trace.3.faint": True,
                "initial.focus": True,
            },
        ),
        cast(
            scene,
            [movement(120, current_feet=60), view(tick=100)],
            {"trace.0.position": 120, "trace.1.view": "stone", "active": False},
        ),
        cast(
            scene,
            [view(tick=101), dict(kind="end", tick=102)],
            {
                "trace.0.view": "flame",
                "initial.focus": False,
                "expiry": None,
                "active": False,
            },
            slot=4,
        ),
        cast(scene, [movement(30, current_feet=121)]),
        cast(scene | dict(visible=False), []),
        cast(scene, [dict(kind="focus_lost", actor="c")], slot=5),
    )
    return {
        "spell_disguise_self": disguise,
        "spell_hallucinatory_terrain": landscape,
        "spell_major_image": major,
    }


def convergence():
    obj = dict(
        id="a",
        touch=True,
        kind="object",
        worn=False,
        carried=False,
        choice="appears_chosen_school",
        school="Abjuration",
        consecutive_same_target_days=1,
    )
    magic = source("detect_magic", 1)
    magic["slot"] = 1
    room = hut() | dict(
        cast="hut",
        caster="d",
        placement=dict(distance=0, fits=True, occupants=["d"], color="red"),
    )

    def read(x, turn, **kw):
        return inspect(x, actor="b", owner="b", turn=turn, source="other") | kw

    original = item(school="Evocation")
    changed = [dict(aura="a", school="Abjuration")]
    stream = [
        read(original, 1),
        dict(kind="suppress", by="y", turn=1, owner="b"),
        read(original, 2),
        dict(kind="restore", by="y", turn=2, owner="b"),
        read(original, 3),
    ]

    def report(overlay, events, expected=None, sources=None, **kw):
        return case(
            dict(overlay=overlay, sources=[magic] if sources is None else sources),
            events,
            expected,
            **kw,
        )

    barred = original | dict(paths={"hut": path()})
    hidden = query(barred, actor="b", source="other")
    mask = dict(
        id="a",
        kind="creature",
        touch=True,
        willing=True,
        mask="Fey",
        consecutive_same_target_days=1,
    )
    creature = source("detect_evil_and_good", 1)
    shell = source(
        "antilife_shell", 5, cast="shell", caster="d", placement=dict(distance=0)
    )
    nonmagic = obj | dict(choice="appears_nonmagical", status="magic_item")
    fake = obj | dict(choice="appears_magical", status="nonmagical_object")
    attempt = intent(paths={"shell": path()})
    return {
        "spell_arcanists_magic_aura": suite(
            report(
                obj,
                stream,
                {
                    "trace.0.answer": changed,
                    "trace.2.answer": [dict(aura="a", school="Evocation")],
                    "trace.4.answer": changed,
                },
            ),
            report(
                obj,
                [
                    hidden,
                    dict(source="hut", kind="suppress", by="x"),
                    read(barred, 1),
                    dict(source="hut", kind="restore", by="x", owner="b", turn=1),
                    hidden | dict(owner="b", turn=1),
                ],
                {
                    "trace.0.answer.presence": False,
                    "trace.2.answer": changed,
                    "trace.4.answer.presence": False,
                },
                [magic, room],
            ),
            report(
                nonmagic,
                [query(original, actor="b", source="other")],
                {"trace.0.answer.presence": False},
            ),
            report(
                fake,
                [query(original | dict(magical=False), actor="b", source="other")],
                {"trace.0.answer.presence": True},
            ),
            report(
                mask,
                [
                    query(
                        item(
                            category="Undead", location="lake", paths={"shell": path()}
                        ),
                        actor="b",
                        source="other",
                    ),
                    attempt,
                    dict(kind="suppress", by="x"),
                    attempt,
                ],
                {
                    "trace.0.answer": [dict(location="lake")],
                    "trace.1.allowed": False,
                    "trace.3.allowed": True,
                },
                [creature, shell],
                actors={"a": {"type": "Undead"}},
            ),
            report(
                obj | dict(consecutive_same_target_days=30),
                [dict(kind="elapse", tick=14401)],
                {"active": True, "expiry": None},
                [],
            ),
            report(obj, [dict(kind="elapse", tick=14400)], {"active": False}, []),
            report(obj | dict(worn=True), []),
            report(fake | dict(status="magic_item"), []),
            report(mask | dict(willing=False), []),
            report(
                obj,
                [read(original, 1)],
                sources=[
                    magic,
                    source(
                        "arcanists_magic_aura",
                        2,
                        cast="competing",
                        overlay=obj | dict(school="Illusion"),
                    ),
                ],
            ),
        )
    }
