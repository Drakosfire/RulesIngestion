"""Bind reviewed level-one choices to the first ruleset and check printed lists."""

from collections import Counter

from builds import BACK, CLASS, GEAR, ORIGIN, SKILLS, TRAITS, WEAPON


def check(test, message):
    if not test:
        raise ValueError(message)


def distinct(values, n, options):
    check(
        len(values) == len(set(values)) == n and set(values) <= set(options),
        f"invalid choices {values}",
    )


def label(key):
    return key.replace("_", " ")


LIST = {
    "Bard": 33,
    "Cleric": 38,
    "Druid": 44,
    "Paladin": 55,
    "Ranger": 60,
    "Sorcerer": 67,
    "Warlock": 75,
    "Wizard": 79,
}


def spell_list(book, owner, level):
    page = LIST[owner]
    text = " ".join(book[page : page + 2])
    start = "Level " + str(level) + " " + owner + " Spells"
    stop = "Level " + str(level + 1) + " " + owner + " Spells"
    check(start in text and stop in text, start)
    return text.split(start)[1].split(stop)[0]


def derive(b, book, catalog):
    job = b.job
    p, die, saves, cash, training, options, casting, n0, n1 = CLASS[job]
    allowed, background_skills, tool, feat = BACK[b.background]
    size, speed, sight, languages = ORIGIN[b.origin]
    species = b.origin.split()[-1]
    order = "SDCIWH"
    base = list(map(int, b.array.split()))
    distinct(base, 6, [15, 14, 13, 12, 10, 8])
    distinct(b.increases, 2, allowed)
    scores = dict(zip(order, base, strict=True))
    for k, v in zip(b.increases, (2, 1), strict=True):
        scores[k] += v
    mod = {k: (v - 10) // 2 for k, v in scores.items()}
    pb = 2
    skill_map = {s: k for k, group in SKILLS.items() for s in group.split()}
    chosen = b.skills.split()
    distinct(
        chosen,
        {"Rogue": 4, "Ranger": 3, "Bard": 3}.get(job, 2),
        skill_map if options == "*" else options.split(),
    )
    skills = chosen + background_skills.split()
    if species == "Human":
        skills.append("Insight")
    if species == "Elf":
        skills.append("Perception")
    distinct(skills, len(skills), skill_map)
    expertise = ["Stealth", "Perception"] if job == "Rogue" else []
    distinct(expertise, len(expertise), skills)
    mods = {
        s: mod[k] + pb * ((s in skills) + (s in expertise))
        for s, k in skill_map.items()
    }
    tools = [tool] + {
        "Bard": ["Flute", "Drum", "Lute"],
        "Monk": ["Flute"],
        "Rogue": ["Thieves’ tools"],
        "Druid": ["Herbalism kit"],
    }.get(job, [])
    langs = languages.split()
    distinct(
        langs, 2, "Dwarvish Elvish Halfling Giant Orc Draconic Gnomish Goblin".split()
    )
    langs = (
        ["Common"]
        + langs
        + {"Rogue": ["Thieves’ Cant", "Goblin"], "Druid": ["Druidic"]}.get(job, [])
    )
    check(b.alignment in "LG NG CG LN N CN".split(), "alignment")
    gear = b.kit.split() + ["Clothes"] + (["Component_Pouch"] if casting else [])
    distinct(gear, len(gear), GEAR)
    check(
        ("Shortbow" in gear) == ("Quiver" in gear) == ("Arrows" in gear), "ammunition"
    )
    check(("Spellbook" in gear) == (job == "Wizard"), "book")
    coins = cash + 50 - sum(GEAR[x][0] for x in gear)
    weight = sum(GEAR[x][1] for x in gear) + coins / 50
    carry = scores["S"] * (30 if species == "Goliath" else 15)
    check(coins >= 0 and weight <= carry, "inventory")
    ac = 10 + mod["D"]
    if "Chain_Mail" in gear:
        check(
            training.endswith(" heavy")
            and scores["S"] >= 13
            and "Leather_Armor" not in gear,
            "heavy",
        )
        ac = 16
    if "Leather_Armor" in gear:
        check(not training.endswith(" none"), "light")
        ac += 1
    if job == "Fighter":
        check("Chain_Mail" in gear, "Defense")
        ac += 1
    if job in ("Barbarian", "Monk"):
        check(not set(gear) & {"Chain_Mail", "Leather_Armor"}, "unarmored")
        ac += mod["C" if job == "Barbarian" else "W"]
    master = b.master.split()
    distinct(
        master,
        {"Fighter": 3, "Barbarian": 2, "Paladin": 2, "Ranger": 2, "Rogue": 2}.get(
            job, 0
        ),
        set(gear) & WEAPON.keys(),
    )
    attacks = []
    for w in gear:
        if w not in WEAPON:
            continue
        dice, kind, rider = WEAPON[w]
        v = (
            mod["D"]
            if w == "Shortbow"
            else max(mod["D"], mod["S"])
            if w == "Dagger"
            else mod["S"]
        )
        if job == "Monk":
            dice = "d6"
        attacks.append(
            f"{w} {v + pb:+} · 1{dice}{v:+} {kind}"
            + (f" · {rider}" if w in master else "")
        )
    v = mod["D" if job == "Monk" else "S"]
    attacks.append(
        f"Unarmed {v + pb:+} · "
        + (f"1d6{v:+}" if job == "Monk" else str(max(0, 1 + v)))
        + f" Bludgeoning · grapple/shove DC {8 + v + pb}"
    )
    check(job == "Wizard" or not b.extra, "book only")
    grants = []

    def grant(source, stat, can, first, owner=None, extra=""):
        keys = can.split() + first.split() + extra.split()
        distinct(keys, len(keys), catalog)
        for level, items in enumerate([can.split(), first.split() + extra.split()]):
            for x in items:
                row = catalog[x]
                check(row["level"] == str(level), x)
                if owner:
                    import re

                    check(
                        re.search(
                            r"(?<!\w)" + re.escape(label(x)) + r"(?!\w)",
                            spell_list(book, owner, level),
                        ),
                        owner + " " + x,
                    )
                check(
                    "5+ GP" not in row["components"] or "Amulet" in gear,
                    "priced component",
                )
                check("GP" not in row["components"] or x == "Bless", "review material")
        grants.append(
            dict(
                source=source,
                ability=stat,
                attack=mod[stat] + pb,
                dc=8 + mod[stat] + pb,
                cantrips=can.split(),
                prepared=first.split(),
                book_only=extra.split(),
            )
        )

    check(
        len(b.cantrips.split()) == n0
        and len(b.prepared.split()) == n1
        and len(b.extra.split()) == (2 if job == "Wizard" else 0),
        "spell counts",
    )
    if casting:
        grant(job, casting, b.cantrips, b.prepared, job, b.extra)
    if b.background == "Acolyte":
        grant("Magic Initiate", "H", "Guidance Sacred_Flame", "Guiding_Bolt", "Cleric")
    if b.background == "Sage":
        grant("Magic Initiate", "W", "Fire_Bolt Light", "Mage_Armor", "Wizard")
    if b.origin in TRAITS:
        grant(b.origin, *TRAITS[b.origin])
    if job == "Druid":
        grant("Druidic", "W", "", "Speak_with_Animals", "Druid")
    if job == "Ranger":
        grant("Favored Enemy", "W", "", "Hunter’s_Mark", "Ranger")
    return dict(
        name=b.name,
        job=job,
        origin=b.origin,
        species=species,
        background=b.background,
        feat=feat,
        alignment=b.alignment,
        size=size,
        speed=speed,
        sight=sight,
        base=base,
        increases=b.increases,
        scores=scores,
        mod=mod,
        pb=pb,
        saves={k: m + pb * (k in saves) for k, m in mod.items()},
        trained_saves=saves,
        skills=skills,
        expertise=expertise,
        skill_values=mods,
        tools=tools,
        languages=langs,
        training=training,
        hp=die + mod["C"] + int(species == "Dwarf"),
        die=die,
        ac=ac,
        initiative=mod["D"] + pb * int(feat == "Alert" or species == "Human"),
        passive=10 + mods["Perception"],
        cash=cash + 50,
        gp=coins,
        gear={w: 20 if w == "Arrows" else 1 for w in gear},
        weight=weight,
        carry=carry,
        attacks=attacks,
        master=master,
        grants=grants,
        slots=(1 if job == "Warlock" else 2) if casting else 0,
    )


def validate(sheets):
    distinct([s["job"] for s in sheets], 12, CLASS)
    distinct([s["origin"] for s in sheets], 12, ORIGIN)
    check(len(set(s["species"] for s in sheets)) == 9, "species")
    check(len(set(s["name"] for s in sheets)) == 12, "name")
    for s in sheets:
        counts = Counter(
            x
            for g in s["grants"]
            for k in ("prepared", "cantrips", "book_only")
            for x in g[k]
        )
        check(
            {x: n for x, n in counts.items() if n > 1} == {"Speak_with_Animals": 2}
            if s["job"] == "Druid"
            else all(n == 1 for n in counts.values()),
            "unexpected grant overlap",
        )


def routes(s):
    """Inventory of leveled payment alternatives only. No spend or spell execution."""
    from vocabulary import Option, verify_options

    capacities = {"slots": s["slots"]}
    extra = {"Magic Initiate": 1, "Forest Gnome": s["pb"], "Favored Enemy": 2}
    if not s["slots"]:
        return {}
    options = []
    for grant in s["grants"]:
        src = grant["source"]
        for name in grant["prepared"]:
            options.append(Option(s["name"], src, name, "slots", 1))
            if src in extra:
                capacities[src] = extra[src]
                options.append(Option(s["name"], src, name, src, 1))
    return dict(
        capacities=capacities,
        options=[vars(o) for o in verify_options(capacities, options)],
    )
