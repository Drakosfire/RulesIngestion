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


def composition(pr):
    space = pr.s

    def actor(job, kind, bg, **kwargs):
        data, _ = space.build(
            job,
            kind,
            bg,
            "array",
            space.scores.array,
            space.boosts[bg][0],
            kwargs,
            {},
            witness=True,
        )
        return pr.actor(data)

    a = actor("Fighter", "Human", "Sage", feat=["Magic Initiate"], list=["Cleric"])
    paid = [g for g in a["grants"] if g["tier"]]
    require(
        len(paid) == 2
        and {tuple(g["routes"][:1]) for g in paid}
        == {("human_versatile",), ("sage_origin",)},
        "independent free uses",
    )
    require(not any("slot:1" in g["routes"] for g in paid), "invented slot")
    a = actor(
        "Warlock",
        "Human",
        "Acolyte",
        feat=["Magic Initiate"],
        list=["Wizard"],
        invocation=["invocation_pact_tome"],
        tome=["conjured"],
    )
    require(
        len([g for g in a["grants"] if g["condition"] == "carrying book"]) == 5, "tome"
    )
    require(
        all("pact_magic:1" in g["routes"] for g in a["grants"] if g["tier"]),
        "shared pact",
    )
    require(
        a["accounts"]["pact_magic:1"]["refresh"]["finish_short_rest"] == "full",
        "pact rest",
    )
    require(
        all(
            "finish_short_rest" not in a["accounts"][s]["refresh"]
            for s in ("human_versatile", "background_acolyte")
        ),
        "independent recovery",
    )
    a = actor("Druid", "Gnome", "Soldier", ancestry=["Forest"])
    sources = {
        g["via"]: g["routes"]
        for g in a["grants"]
        if g["action"] == "spell_speak_with_animals"
    }
    require(
        "gnome_forest" in sources["gnome_forest"]
        and "gnome_forest" not in sources["druid_druidic"],
        "grant locality",
    )
    a = actor(
        "Wizard",
        "Orc",
        "Criminal",
        book=["Alarm", "Sleep", "Shield", "Mage Armor", "Burning Hands", "Thunderwave"],
        prepared=["Sleep", "Shield", "Mage Armor", "Burning Hands"],
    )
    require(
        {g["label"]: g["routes"] for g in a["grants"] if not g["prepared"]}
        == {"Alarm": ["read book ritual"], "Thunderwave": []},
        "book",
    )
    require(
        a["accounts"]["orc_adrenaline_rush"]["capacity"] == a["proficiency"],
        "recipient",
    )
    for order in ("cleric_protector", "cleric_thaumaturge"):
        a = actor("Cleric", "Dwarf", "Criminal", order=[order])
        require(
            ("equipment_weapon_greatsword" in a["inventory"]["weapon_training"])
            == (order == "cleric_protector"),
            "training",
        )
    require(
        actor("Monk", "Elf", "Soldier", ancestry=["Drow"])["sight"] == 120, "override"
    )
    require(
        actor("Monk", "Elf", "Soldier", ancestry=["Wood Elf"])["speed"] == 35, "speed"
    )
