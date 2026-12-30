"""Translate prior reviewed selections by source. No character name dispatch."""

from semantic_lifting.first_level import ALIGNMENTS, AXES, norm
from semantic_lifting.reviewed import require
from collections import Counter

CODE = "SDCIWH"
STATS = {k: v[:3].upper() for k, v in zip(CODE, AXES, strict=True)}


def labels(items):
    return [norm(x.replace("_", " ")) for x in items]


def prior(s, a):
    j, k, b = a["job"], a["species"], a["background"]
    p = dict(
        alignment=[
            next(
                x
                for x in ALIGNMENTS
                if "".join(t[0] for t in x.split("_")).upper() == a["alignment"]
            )
        ],
        languages=a["languages"][1:3],
        size=[dict(M="Medium", S="Small")[a["size"]]],
        kit=["C" if j == "Fighter" else "B"],
        background_kit=["B"],
    )
    basket = {}
    for item, amount in a["gear"].items():
        if item == "Spellbook":
            continue
        key = {
            "Amulet": "equipment_holy_focus_amulet",
            "Clothes": "equipment_gear_clothes_traveler_s",
        }.get(item)
        if not key:
            (key,) = [x for x in s.prices if x.split("_", 2)[-1] == item.lower()]
        width = s.n[key].get("amount", 1)
        require(amount % width == 0, item)
        basket[key] = amount // width
    m = s.n[s.origins[b]]
    trained = labels(a["skills"])
    for val in m.get("skills") or m["mechanics"]["skills"]:
        trained.remove(val)
    if k in ("Human", "Elf"):
        p["ancestry_skill"] = [trained.pop()]
    if k == "Human":
        p["feat"] = ["Alert"]
    if k == "Goliath":
        p["ancestry"] = [
            next(
                o
                for o in s.n
                if o.startswith("goliath_" + a["origin"].split()[0].lower() + "_")
            )
        ]
    if k in ("Elf", "Tiefling", "Dragonborn", "Gnome"):
        p["ancestry"] = [a["origin"] if k == "Elf" else a["origin"].split()[0]]
    p["skills"] = trained
    if a["master"]:
        p["mastery"] = ["equipment_weapon_" + x.lower() for x in a["master"]]
    if j == "Rogue":
        p.update(expertise=labels(a["expertise"]), language=[a["languages"][-1]])
    if j == "Fighter":
        p["style"] = ["feat_defense"]
    if j == "Cleric":
        p["order"] = ["cleric_protector"]
    if j == "Druid":
        p["order"] = ["druid_warden"]
    if j == "Warlock":
        p["invocation"] = ["invocation_eldritch_mind"]
    if b == "Soldier":
        p["gaming"] = ["equipment_tool_gaming_set/dice"]
    if j in ("Bard", "Monk"):
        p["instruments" if j == "Bard" else "tool"] = [
            "equipment_tool_musical_instrument/" + t.lower() for t in a["tools"][1:]
        ]
    for g in a["grants"]:
        if g["source"] == j:
            if g["cantrips"]:
                p["cantrips"] = labels(g["cantrips"])
            p["prepared"] = labels(g["prepared"])
            if g["book_only"]:
                p["book"] = p["prepared"] + labels(g["book_only"])
        elif g["source"] == "Magic Initiate":
            p.update(
                origin_ability=[STATS[g["ability"]]],
                origin_cantrips=labels(g["cantrips"]),
                origin_spell=labels(g["prepared"]),
            )
        elif g["source"] == a["origin"]:
            p["lineage_ability"] = [AXES[CODE.index(g["ability"])]]
    return dict(
        job=j,
        kind=k,
        bg=b,
        method="array",
        base=a["base"],
        delta=[a["scores"][k] - v for k, v in zip(CODE, a["base"], strict=True)],
        choices=p,
        basket=basket,
    )


def compare(pr, crew):
    require(len(crew) == len({a["job"] for a in crew}) == 12, "original party")
    for a in crew:
        x = pr.actor(prior(pr.s, a))
        require(a["ac"] in x["inventory"]["ac_options"].values(), (a["job"], "loadout"))
        for key in ("hp", "speed", "initiative", "sight"):
            require(x[key] == a[key], (a["job"], key))
        require(x["inventory"]["remaining_cp"] == a["gp"] * 100, a["job"])
        for key in ("saves", "scores"):
            require(x[key] == {STATS[k]: v for k, v in a[key].items()}, (a["job"], key))
        require(
            x["skills"]
            == {k.replace("_", " "): v for k, v in a["skill_values"].items()},
            (a["job"], "skills"),
        )
        expected = Counter(
            (title, STATS[g["ability"]], g["attack"], g["dc"], field != "book_only")
            for g in a["grants"]
            for field in ("cantrips", "prepared", "book_only")
            for title in labels(g[field])
        )
        observed = Counter(
            (norm(g["label"]), g["ability"], g["attack"], g["dc"], g["prepared"])
            for g in x["grants"]
        )
        require(
            expected == observed, (a["job"], expected - observed, observed - expected)
        )
    return len(crew)
