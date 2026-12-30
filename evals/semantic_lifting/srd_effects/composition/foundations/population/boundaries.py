"""Domain boundary checks against a reopened graph. Also run on the gated path."""

from itertools import product

from semantic_lifting.selections import Illegal
from semantic_lifting.reviewed import require


def exercise(space):
    def make(job="Fighter", kind="Human", bg="Sage", choice=None, basket=None):
        data, info = space.build(
            job,
            kind,
            bg,
            "array",
            space.scores.array,
            space.boosts[bg][0],
            choice or {},
            basket or {},
            witness=True,
        )
        require(
            space.build(**data)[0] == data, "witness must validate without defaults"
        )
        return data, info

    rejected = 0

    def bad(data, key, values):
        nonlocal rejected
        try:
            space.build(**dict(data, choices={**data["choices"], key: values}))
        except Illegal:
            rejected += 1
        else:
            raise AssertionError(key)

    for j, k, b in product(space.jobs, space.kinds, space.origins):
        d, info = make(j, k, b)
        bad(d, "languages", ["Common", "Common"])
        bad(d, "skills", [])
        if j == "Wizard":
            missing = next(
                x for x in space.spells[j, 1] if x not in d["choices"]["book"]
            )
            bad(d, "prepared", [missing, *d["choices"]["prepared"][1:]])
        if k == "Elf":
            bad(d, "ancestry", ["Rock"])
    d, _ = make(choice={"feat": ["Magic Initiate"], "list": ["Druid"]})
    bad(d, "list", ["Wizard"])
    bad(d, "feat_cantrips", d["choices"]["feat_cantrips"][:1] * 2)
    bad(make(bg="Criminal")[0], "feat", ["Alert"])
    bad(
        make("Rogue")[0],
        "mastery",
        ["equipment_weapon_greatsword", "equipment_weapon_dagger"],
    )
    bad(
        make("Barbarian")[0],
        "mastery",
        ["equipment_weapon_longbow", "equipment_weapon_dagger"],
    )
    bad(make("Rogue")[0], "expertise", ["Athletics", "Survival"])
    d, _ = make(
        "Warlock",
        "Gnome",
        "Soldier",
        dict(invocation=["invocation_pact_tome"], tome=["conjured"]),
    )
    bad(d, "tome_ritual", ["Acid Splash", "Alarm"])
    bad(d, "invocation", ["invocation_devils_sight"])
    for j, opt, expected in [
        ("Cleric", "cleric_thaumaturge", 4),
        ("Druid", "druid_magician", 3),
    ]:
        require(
            len(make(j, choice={"order": [opt]})[0]["choices"]["cantrips"]) == expected,
            j,
        )
    return rejected
