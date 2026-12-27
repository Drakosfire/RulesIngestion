"""Observer projections use complete host snapshots, never host-computed answers."""

from .wards import case, invalid, path


def item(name="a", **kw):
    return (
        dict(
            id=name,
            category="object",
            feet=10,
            layers=[],
            magical=True,
            spell=True,
            school="Illusion",
            line_of_sight=True,
            lit=True,
            invisible=False,
            ethereal=False,
            appearance="box",
            private="withheld",
        )
        | kw
    )


def query(*observations, **kw):
    return (
        dict(kind="query", actor="c", complete=True, observations=list(observations))
        | kw
    )


def inspect(*observations, **kw):
    return (
        query(
            *observations, kind="inspect", action="Magic", available=True, can_act=True
        )
        | kw
    )


def probe(events, answers=None, data=None, **kw):
    return case(
        data or {},
        events,
        None
        if answers is None
        else {f"trace.{i}.answer": v for i, v in enumerate(answers)},
        **kw,
    )


def layers(material, n=1):
    return [dict(material=material, inches=n)]


def source(action, slot, **kw):
    return (
        dict(
            action="spell_" + action,
            revision=1,
            start=0,
            cast="other",
            slot=slot,
            caster="b",
        )
        | kw
    )


def hut():
    return source(
        "tiny_hut",
        3,
        placement=dict(distance=0, fits=True, occupants=["b"], color="red"),
    )


def controls():
    a = item()
    b = item("b", spell=False)
    hidden = item("d", invisible=True, invisible_suppressed=False)
    yes, no = {"presence": True}, {"presence": False}
    enclosed = item(paths={"other": path()})
    magic = [
        probe(
            [query(a, b), inspect(a, b, hidden)],
            [yes, [dict(aura="a", school="Illusion"), dict(aura="b")]],
        ),
        probe(
            [
                query(item(feet=31)),
                query(item(layers=layers("wood", 12))),
                query(item(layers=layers("metal", 0.5))),
                query(item(layers=layers("thin_lead_sheet"))),
            ],
            [no, no, yes, no],
        ),
        probe(
            [query(hidden, tick=100), inspect(hidden, tick=100)],
            [yes, []],
            mode="ritual",
            progress=100,
        ),
        case(
            {"sources": [hut()]},
            [
                query(enclosed),
                dict(source="other", kind="suppress", by="x"),
                query(enclosed),
                dict(source="other", kind="restore", by="x"),
                query(enclosed),
            ],
            {"trace.0.answer": no, "trace.2.answer": yes, "trace.4.answer": no},
        ),
        probe([query(a, actor="b")]),
        probe([query(a, a)]),
        probe([query(a, complete=False)]),
        probe([inspect(a), inspect(a)]),
        probe([query(item(layers=None))]),
        probe([inspect(item(magical=False))]),
        probe([query(a, tick=100)]),
    ]
    seek = dict(seek=dict(id="a", familiar=True, seen_feet=30))
    group = dict(seek=dict(kind="key", familiar=True))
    key = item(kind="key", direction="east", moving=False)
    far = key | dict(id="b", feet=1000, direction="west", moving=True, motion="south")
    east = dict(direction="east")
    west = dict(direction="west", motion="south")
    locate = [
        probe([query(key, far)], [east], seek),
        probe(
            [query(far, key), query(far), query(key | dict(feet=1001))],
            [east, west, None],
            group,
        ),
        probe(
            [
                query(key | dict(layers=layers("lead", 0.001))),
                query(key | dict(layers=layers("stone", 24))),
            ],
            [None, east],
            seek,
        ),
        probe([query(key)], data=dict(seek=seek["seek"] | dict(seen_feet=31))),
        probe([query(key)], data=dict(seek=dict(kind="key", familiar=False))),
        probe([query(key, far | dict(feet=10))], data=group),
        probe([query(key | dict(direction=None))], data=seek),
        probe([query(key | dict(moving=True))], data=seek),
    ]
    return {"spell_detect_magic": magic, "spell_locate_object": locate}


def candidates():
    def suite(positive, *bad):
        return positive + list(bad) + list(invalid(positive[0]))

    def locate(category, result):
        x = item(category=category, kind="venom", location="arch")
        return suite(
            [
                probe([query(x)], [[result]]),
                probe(
                    [
                        query(x | dict(category="ineligible")),
                        query(x | dict(layers=layers("dirt", 12))),
                    ],
                    [[], []],
                ),
                probe(
                    [query(x | dict(feet=30)), query(x | dict(feet=31))], [[result], []]
                ),
            ],
            probe([query(x | dict(location=None))]),
        )

    t = item(created_for_danger=True, general_danger="heat", location="private")
    safe = dict(presence=False, general_danger=[])
    traps = suite(
        [
            probe([query(t)], [dict(presence=True, general_danger=["heat"])]),
            probe([query(t | dict(created_for_danger=False))], [safe]),
            probe([query(t | dict(line_of_sight=False))], [safe]),
        ],
        probe([query(t), query(t)]),
    )
    life = item(category="Beast", kind="fox", direction="north", feet=26400)
    seek = dict(seek=dict(kind="fox"))
    animals = suite(
        [
            probe([query(life)], [dict(direction="north", distance=26400)], seek),
            probe([query(life | dict(feet=26401))], [None], seek),
            probe(
                [query(life, life | dict(id="b", feet=1, direction="west"))],
                [dict(direction="west", distance=1)],
                seek,
            ),
        ],
        probe([query(life)], data=dict(seek=dict(id="a"))),
    )
    eye = dict(origin=dict(feet=30, site="arch"))
    move = dict(
        kind="move_sensor",
        actor="c",
        action="Bonus Action",
        can_act=True,
        available=True,
        feet=30,
        solid=True,
        opening_inches=1,
        to="room",
        **{"from": "arch"},
    )
    dark = item(lit=False, feet=30)
    sensor = suite(
        [
            probe([query(dark, site="arch")], [[dict(appearance="box")]], eye),
            case(
                eye,
                [move, query(dark | dict(feet=31), site="room")],
                {"trace.0.origin": "room", "trace.1.answer": []},
            ),
            case(eye, [move | dict(opening_inches=0)], {"trace.0.origin": "arch"}),
        ],
        case(eye, [move | dict(feet=31)]),
        case(eye, [move, query(dark, site="arch")]),
    )
    seen = suite(
        [
            probe([query(item(invisible=True))], [[dict(appearance="box")]]),
            probe(
                [query(item(ethereal=True))],
                [[dict(appearance="box", aspect="ghostly")]],
            ),
            probe([query(item(line_of_sight=False))], [[]]),
        ],
        probe([query(item(ethereal=None))]),
    )
    target = dict(id="a", kind="creature", touch=True, willing=True)
    material = dict(owner="c", revision=1, eligible=True, id="dust", gp=25)

    def protect(x, events, expected=None):
        return case(
            dict(protected=x, material=material, sources=[source("detect_magic", 1)]),
            events,
            expected,
        )

    scan = query(item(), actor="b", source="other")
    shield = suite(
        [
            protect(target, [scan], {"trace.0.answer": {"presence": False}}),
            protect(
                target,
                [dict(kind="suppress", by="ward"), scan],
                {"trace.1.answer": {"presence": True}},
            ),
            protect(
                dict(id="a", kind="object", touch=True, largest_feet=10),
                [scan],
                {"trace.0.answer": {"presence": False}},
            ),
        ],
        protect(target | dict(willing=False), []),
        protect(target | dict(kind="place", largest_feet=11), []),
    )
    return {
        "spell_detect_poison_and_disease": locate(
            "poison", dict(location="arch", kind="venom")
        ),
        "spell_detect_evil_and_good": locate("Fey", dict(location="arch")),
        "spell_find_traps": traps,
        "spell_locate_animals_or_plants": animals,
        "spell_arcane_eye": sensor,
        "spell_see_invisibility": seen,
        "spell_nondetection": shield,
    }
