"""Evidence examples. Only graph relationships reach the consumer."""

from copy import deepcopy


def path(start=False, end=True, crosses=True):
    return dict(**{"from": start}, to=end, crosses=crosses)


def intent(channel="physical", who="a", route=None, **kw):
    return (
        dict(kind="attempt", subject=who, channel=channel, paths={"z": route or path()})
        | kw
    )


def case(data, events, expect=None, **kw):
    return dict(input=data, events=events, **kw) | (
        {"expect": {"result." + k: v for k, v in expect.items()}} if expect else {}
    )


def cast(place, events, expect=None, **kw):
    return case({"placement": place}, events, expect, **kw)


def invalid(good):
    """Independent stale state, eligibility, event and funding refusals."""
    for patch in (
        dict(expected=0),
        dict(eligible=False),
        dict(grant={}),
        dict(ledger={}),
        dict(turn=-1),
    ):
        x = deepcopy(good)
        x.pop("expect")
        x["input"].update(patch)
        yield x


def controls():
    wall = dict(
        distance=120,
        form="panels",
        orientation="angled",
        panels=10,
        side=10,
        contiguous=True,
        intersections=[dict(actor="b", side="outside")],
    )
    dome = dict(
        distance=0, form="dome", orientation="free", radius=10, intersections=[]
    )
    w = [
        cast(
            wall,
            [intent(), intent("ethereal"), intent("sight")],
            {
                "initial.displacement.b": "outside",
                "trace.0.allowed": False,
                "trace.1.allowed": False,
                "trace.2.allowed": True,
            },
        ),
        cast(
            dome,
            [
                dict(kind="impact", cause=c)
                for c in ("damage", "dispel", "disintegration")
            ]
            + [intent()],
            {
                "trace.0.active": True,
                "trace.1.active": True,
                "trace.2.active": False,
                "trace.3.allowed": True,
            },
        ),
        cast(
            dome | dict(form="globe"),
            [
                dict(kind="suppress", by="y"),
                dict(kind="suppress", by="x"),
                dict(kind="restore", by="y"),
                intent(),
                dict(kind="restore", by="x"),
                intent(),
                intent(tick=100),
            ],
            {
                "trace.3.allowed": True,
                "trace.5.allowed": False,
                "trace.6.allowed": True,
                "active": False,
            },
        ),
        cast(wall | dict(contiguous=False), []),
        cast(wall | dict(distance=121), []),
        cast(dome | dict(radius=11), []),
        cast(wall, [intent(), intent(kind="occurred")]),
        cast(wall, [intent(paths={})]),
        cast(wall, [intent(route=path(crosses=False))]),
        cast(wall, [dict(kind="restore", by="x")]),
    ]
    room = dict(distance=0, fits=True, occupants=["c", "b", "pack"], color="gold")

    def hut(events, expected=None, mode="extended", place=room):
        return cast(
            place,
            events,
            expected,
            mode=mode,
            progress=10 if mode == "extended" else 110,
        )

    h = [
        hut(
            [
                intent(),
                intent(who="pack"),
                intent(who="b"),
                intent("sight"),
                intent("sight", route=path(True, False)),
                dict(kind="lighting", mode="Darkness", actor="c"),
                dict(kind="leave", actor="c"),
                intent(),
            ],
            {
                "initial.climate": ["comfortable", "dry"],
                "trace.0.allowed": False,
                "trace.1.allowed": True,
                "trace.2.allowed": True,
                "trace.3.allowed": False,
                "trace.4.allowed": True,
                "trace.5.light": "Darkness",
                "trace.7.allowed": True,
                "active": False,
            },
        ),
        hut(
            [
                intent("casting", level=3),
                intent("effect", level=4),
                intent("effect", route=path(True, False), level=2),
                dict(kind="recast", actor="c"),
            ],
            {
                "trace.0.allowed": False,
                "trace.1.allowed": True,
                "trace.2.allowed": True,
                "active": False,
            },
            "ritual",
        ),
        hut(
            [],
            {"initial.failed": "fit", "active": False},
            place=room | dict(fits=False),
        ),
        hut(
            [
                intent("detection", level=1),
                intent("casting", level=4),
                intent(tick=4810),
            ],
            {"trace.0.allowed": False, "trace.1.allowed": True, "active": False},
        ),
        hut([dict(kind="lighting", actor="a", mode="Darkness")]),
        hut([intent(level=None, channel="casting")]),
        hut([], place=room | dict(occupants=["a"])),
        hut([dict(kind="leave", actor="d")]),
        hut([dict(kind="lighting", actor="c", mode="Bright")]),
    ]
    return {"spell_wall_of_force": w, "spell_tiny_hut": h}


def candidates():
    point = dict(distance=0)

    def aura(events, expected=None, **kw):
        return cast(
            point,
            events,
            expected,
            actors={"a": {"type": "Beast"}, "b": {"type": "Undead"}},
            **kw,
        )

    a = [
        aura(
            [
                intent(),
                intent(who="b"),
                intent("reach", method="natural"),
                intent("reach", method="ranged_weapon"),
                intent("reach", method="reach_weapon"),
                intent("casting", level=2),
            ],
            {
                "trace.0.allowed": False,
                "trace.1.allowed": True,
                "trace.2.allowed": False,
                "trace.3.allowed": True,
                "trace.4.allowed": True,
                "trace.5.allowed": True,
            },
        ),
        aura(
            [intent(kind="occurred", moved_by="c", moving_source="z"), intent()],
            {"active": False, "trace.0.released": ["z"], "trace.1.allowed": True},
        ),
        aura(
            [intent(route=path(True, True, False)), intent(tick=600)],
            {"trace.0.allowed": True, "active": False},
        ),
        aura([intent("reach")]),
        aura([intent(who="d")]),
        aura([intent(kind="occurred")]),
        aura([intent("reach", method="???")]),
        aura([intent(kind="occurred", moved_by="c", moving_source="other")]),
    ]
    g = [
        aura(
            [
                intent("targeting", level=5),
                intent("effect", level=5),
                intent("effect", level=6),
            ],
            {
                "trace.0.allowed": True,
                "trace.1.allowed": False,
                "trace.2.allowed": True,
            },
        ),
        aura(
            [intent("effect", level=6), intent("effect", level=7)],
            {"trace.0.allowed": False, "trace.1.allowed": True},
            slot=7,
        ),
        aura(
            [
                intent("effect", level=5, route=path(True, True, False)),
                intent("effect", level=1, tick=10),
            ],
            {"trace.0.allowed": True, "trace.1.allowed": True, "active": False},
        ),
        aura([intent("effect")]),
        aura([intent("effect", level=10)]),
        aura([intent("detection", level=-1)]),
        aura([intent("effect", paths={}, level=1)]),
        aura([intent("unknown")]),
    ]
    return {"spell_antilife_shell": a, "spell_globe_of_invulnerability": g}
