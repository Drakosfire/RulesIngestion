"""Independent event and roll oracles shared across both qualification stages."""

from copy import deepcopy


def suite(facts, previous):
    fixture = deepcopy(previous)
    fixture["bindings"]["POOL"]["when"] = ["crossing", "end", "entry", "initial"]
    cases = fixture["cases"]
    n = facts["dice"]
    high = facts["higher"]
    choice = dict(choice="east") if facts["choice"] else {}

    def row(who="a", face=4, roll=None):
        save = dict(
            ability=facts["ability"],
            faces=[face],
            modifier=0,
            advantage=False,
            disadvantage=False,
        )
        answer = dict(save=save)
        if roll is not None:
            answer["damage"] = roll
        return dict(actor=who, answers={"POOL": answer})

    def start(groups=None, members="", **extra):
        observation = dict(
            feet=10,
            away=True,
            groups=groups or [],
            members=[dict(actor=a, full=True) for a in members],
            **choice,
        )
        return dict(
            kind="turn_start", actor="c", owner="c", turn=1, motion=observation | extra
        )

    def single(who="a", face=4, roll=None):
        return dict(actors=[row(who, face, [2] * n if roll is None else roll)])

    def add(events, expected=None, **other):
        case = dict(events=events, **other)
        if expected:
            case["expect"] = expected
        cases.append(case)

    def initial(*ids):
        return dict(
            selected=[row(a) | dict(full=True) for a in ids],
            input=dict(shared={"POOL": [1] * n}),
        )

    end = dict(kind="turn_end", actor="a", owner="a", turn=2)
    enter = dict(kind="enter", actor="a", full=True, owner="c", turn=1)
    leave = dict(kind="exit", actor="a", owner="c", turn=1)
    sweep = start([single()], "a")
    bare = {k: v for k, v in sweep.items() if k != "motion"}
    shared = dict(actors=[row(), row("b", 17)], shared={"POOL": [2] * (n - 1) + [3]})
    root = "result.trace.0.motion."
    hp = "result.actors.a.state.hp"
    instruction = dict(
        when="caster_turn_start",
        feet=10,
        direction="away_from_caster",
        choice=facts["choice"],
        range_at_placement_only=True,
    )
    # Already at the placement limit. A later move can exceed that range.
    add(
        [start()],
        {
            root + "instruction": instruction,
            "result.members": {},
            "result.active": True,
        },
        origin=dict(feet=facts["range"]),
    )
    add(
        [sweep, leave, enter, end | row("a", 17, [2] * n)],
        {
            root + "members": {"a": True},
            "result.trace.2.steps": {},
            "result.trace.3.steps.POOL.damage.amount": n,
            hp: 60 - 3 * n,
        },
    )
    for group in (shared, shared | dict(actors=list(reversed(shared["actors"])))):
        add(
            [start([group], "b")],
            {
                root + "groups.0.a.steps.POOL.raw": 2 * n + 1,
                root + "groups.0.b.steps.POOL.raw": 2 * n + 1,
                root + "groups.0.a.steps.POOL.passed": False,
                root + "groups.0.b.steps.POOL.passed": True,
                hp: 59 - 2 * n,
                "result.actors.b.state.hp": 60 - n,
                "result.members": {"b": True},
            },
        )
    add(
        [start([single(), single("b", 17, [4] * n)], "ab")],
        {
            root + "groups.0.a.steps.POOL.raw": 2 * n,
            root + "groups.1.b.steps.POOL.raw": 4 * n,
            "result.actors.b.state.hp": 60 - 2 * n,
        },
    )
    # d stays, b exits, a passes completely through, then re-enters this turn.
    add(
        [start([single()], "d"), enter],
        {
            root + "members": {"d": True},
            "result.members": {"a": True, "d": True},
            "result.actors.d.state.hp": 60 - n,
            "result.actors.b.state.hp": 60 - n,
            hp: 60 - 2 * n,
            "result.trace.1.steps": {},
        },
        **initial("b", "d"),
    )
    add(
        [start([single(roll=[3] * high)], "a")],
        {
            root + "groups.0.a.steps.POOL.raw": 3 * high,
            root + "groups.0.a.steps.POOL.kind": facts["type"],
            "result.shape.radius": 20,
            hp: 60 - 3 * high,
        },
        slot=facts["slot"] + 1,
    )
    add(
        [start([single()]), start([single()], "a") | dict(turn=3, tick=1)],
        {hp: 60 - 4 * n, "result.active": True},
    )
    add(
        [
            start([single("c")], "c"),
            dict(kind="turn_end", turn=1, owner="c", actor="c"),
        ],
        {"result.trace.1.steps": {}, "result.actors.c.state.hp": 60 - 2 * n},
    )
    add(
        [start([single("c")])],
        {"result.members": {}, "result.active": False},
        actors={"c": dict(hp=1)},
    )
    for e in (
        dict(kind="wind", strong=True),
        dict(kind="concentration_end", actor="c", cast="z"),
    ):
        add([e, bare], {"result.active": False, "result.members": {}})
        add([e, sweep])
    add([bare | dict(tick=facts["rounds"])], {"result.active": False})
    for event in (
        bare,
        bare | dict(kind="elapse"),
        sweep | dict(turn=0),
        sweep | dict(tick=facts["rounds"]),
        sweep | dict(owner="a", actor="a"),
        sweep | dict(source="wrong"),
        start(feet=9),
        start(away=False),
        start(members="a"),
        start(members="ghost"),
        start([single()], "aa"),
        start([single(), single()]),
        start([single("unknown")]),
        start([dict(actors=[row()])]),
        start([dict(actors=shared["actors"])]),
        start([shared | dict(actors=[row(roll=[2] * n), row("b")])]),
        start([single(roll=[9] * n)]),
        start([single(roll=[2] * (n + 1))]),
        start([dict(actors=[])]),
        start(targets=["a"]),
    ):
        add([event])
    wrong = start()
    if facts["choice"]:
        del wrong["motion"]["choice"]
    else:
        wrong["motion"]["choice"] = "east"
    add([wrong])
    add([sweep, sweep])
    add([sweep, start() | dict(turn=3, id="0")])
    add([sweep, leave, enter | row(roll=[2] * n)])
    add([sweep], **initial("a"))
    add([sweep], origin=dict(feet=facts["range"] + 1))
    return fixture
