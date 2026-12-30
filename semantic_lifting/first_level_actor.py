"""Read-only character projection. A route is not authority to mutate a sheet."""

import re
from semantic_lifting.first_level import AXES, FEATS, norm
from semantic_lifting.reviewed import require

LONG = "finish_long_rest"
SHORT = "finish_short_rest"
# Reviewed joins for first progression rows whose feature cells are display text.
FEATURES = {
    "Barbarian": "rage_entry rage_uses rage_resistance rage_strength_advantage rage_damage rage_duration rage_extend rage_no_spells barb_unarmored barb_weapon_mastery",
    "Bard": "bard_inspiration_grant bard_inspiration_target bard_inspiration_die_initial bard_inspiration_use bard_inspiration_uses bard_spellcasting",
    "Cleric": "cleric_spellcasting cleric_divine_order",
    "Druid": "druid_spellcasting_intro druid_spellcasting_scope druid_druidic druid_primal_order",
    "Fighter": "fighter_fighting_style fighter_second_wind fighter_second_wind_uses fighter_weapon_mastery",
    "Monk": "monk_martial_arts_scope monk_bonus_unarmed monk_martial_die monk_dexterous_attacks monk_unarmored_defense",
    "Paladin": "paladin_lay_hands_pool paladin_lay_hands_heal paladin_lay_hands_poison paladin_spellcasting paladin_weapon_mastery",
    "Ranger": "ranger_favored_enemy ranger_weapon_mastery ranger_spellcasting",
    "Rogue": "rogue_expertise rogue_sneak_attack rogue_thieves_cant rogue_weapon_mastery",
    "Sorcerer": "sorcerer_spellcasting sorcerer_innate_sorcery",
    "Warlock": "warlock_invocations_initial warlock_invocation_prerequisites warlock_pact_magic",
    "Wizard": "wizard_spellcasting starting_book wizard_ritual_adept wizard_arcane_recovery",
}
TRAITS = {
    "Dragonborn": "ancestry breath resistance darkvision",
    "Dwarf": "darkvision hp resilience stonecunning",
    "Elf": "lineage lineage_ability darkvision fey_ancestry keen_senses trance",
    "Gnome": "cunning lineage darkvision",
    "Goliath": "ancestry powerful_build",
    "Halfling": "brave luck nimbleness stealth",
    "Human": "resourceful skillful versatile",
    "Orc": "adrenaline_rush darkvision relentless_endurance",
    "Tiefling": "darkvision legacy otherworldly_presence",
}
SKILLS = {
    "STR": "Athletics",
    "DEX": "Acrobatics|Sleight of Hand|Stealth",
    "INT": "Arcana|History|Investigation|Nature|Religion",
    "WIS": "Animal Handling|Insight|Medicine|Perception|Survival",
    "CHA": "Deception|Intimidation|Performance|Persuasion",
}


def short(name):
    return name.upper()[:3]


def equipment(space, f, p, mod, job, kind, basket, order):
    """Project options. Carried equipment does not assert a loadout."""
    n = space.n
    core = dict(n[f["core"]]["rows"])
    kit = f["kit"]
    gear = {k: v for k, v in basket.items()}
    if job == "Wizard":
        gear["wizard_spellbook_properties"] = 1
    if p["background_kit"] == ["A"]:
        for label, quantity in n[f["origin"]]["mechanics"]["equipment"].items():
            if label == "Holy Symbol":
                label = p["origin_symbol"][0]
            if label == "Gaming Set":
                label = p["gaming"][0]
            gear[label] = gear.get(label, 0) + quantity
    # Include the package's arms and armor in the available loadout.
    for k, v in n.items():
        if not k.startswith(("equipment_weapon_", "equipment_armor_")):
            continue
        found = re.search(
            r"(?:^|, |\()(?:and )?(?:(\d+) )?"
            + re.escape(v["name"])
            + r"s?(?=[),]| and |$)",
            kit,
        )
        if found:
            gear[k] = gear.get(k, 0) + int(found[1] or 1)
        if v["name"] in gear:
            gear[k] = gear.get(k, 0) + gear.pop(v["name"])
    training = core.get("Armor Training", "") + " " + order.get("armor_training", "")
    weapon = core["Weapon Proficiencies"]
    permissions = []
    for key, v in space.weapons.items():
        if (
            "Simple" in v["category"]
            or order.get("weapon_proficiency") == "Martial"
            or (
                "Martial" in weapon
                and (
                    "property" not in weapon
                    or any(
                        x in weapon and x in v["properties"]
                        for x in ("Light", "Finesse")
                    )
                )
            )
        ):
            permissions.append(key)
    dex = mod["DEX"]
    ac = {"unarmored": n["sheet_armor_class"]["mechanics"]["unarmored_base"] + dex}
    if job == "Barbarian":
        ac["barb_unarmored"] = ac["unarmored"] + mod["CON"]
    if job == "Monk":
        ac["monk_unarmored_defense"] = ac["unarmored"] + mod["WIS"]
    for key in gear:
        if not key.startswith("equipment_armor_") or key == "equipment_armor_shield":
            continue
        v = n[key]
        category = v["category_and_don_doff"].split()[0]
        if category not in training:
            continue
        formula = v["armor_class"]
        base = int(formula.split()[0])
        if "Dex" in formula:
            base += min(2, dex) if "max 2" in formula else dex
        if "feat_defense" in p.get("style", ()):
            base += n["feat_defense"]["mechanics"]["ac_bonus"]
        ac[key] = base
    if "equipment_armor_shield" in gear and "Shield" in training:
        for key, value in list(ac.items()):
            if key != "monk_unarmored_defense":
                ac[key + "+shield"] = value + int(
                    n["equipment_armor_shield"]["armor_class"]
                )
    return dict(
        available=gear,
        weapon_training=permissions,
        armor_training=training.strip(),
        ac_options=ac,
    )


def identities(s, p, f, job):
    languages = [*s.lang["automatic"], *p["languages"]]
    if job == "Druid":
        languages.append(s.n["druid_druidic"]["mechanics"]["language"])
    if job == "Rogue":
        languages.extend(
            [s.n["rogue_thieves_cant"]["mechanics"]["fixed_language"], *p["language"]]
        )
    b = s.n[f["origin"]]
    tools = [
        b.get("tool_proficiency")
        or b["mechanics"].get("tool")
        or s.tools[p["gaming"][0]]
    ]
    for key in ("tool", "instruments", "skilled"):
        tools.extend(s.tools[k] for k in p.get(key, []) if k in s.tools)
    if job in ("Rogue", "Druid"):
        tools.append(dict(s.n[f["core"]]["rows"])["Tool Proficiencies"])
    return dict(tools=[norm(x) for x in tools], languages=languages)


class Projection:
    def __init__(self, space):
        self.s = space
        self.n = n = space.n
        self.hp = {
            j: r["base"] for r in n["level_one_hp_table"]["rows"] for j in r["classes"]
        }
        self.mods = {
            v: r["modifier"]
            for r in n["modifier_table"]["rows"]
            for v in range(r["min"], r["max"] + 1)
        }
        self.spells = {}
        for key, v in n.items():
            if v.get("level") in (0, 1) and v.get("name") and "casting_time" in v:
                label = norm(v["name"])
                require(label not in self.spells, label)
                self.spells[label] = key
        for (j, tier), pool in space.spells.items():
            for title in pool:
                require(n[self.spells[title]]["level"] == tier, title)
        require(
            set(FEATURES) == set(self.hp) == set(space.jobs)
            and set(TRAITS) == set(space.kinds),
            "class / species coverage",
        )
        require(
            set(space.skills) == {i for row in SKILLS.values() for i in row.split("|")},
            "skills",
        )

    def actor(self, build):
        inputs, f = self.s.build(**build)
        p = inputs["choices"]
        j, k = inputs["job"], inputs["kind"]
        low = j.lower()
        n = self.n
        level = f["progress"]
        pb = int(level["Proficiency Bonus"])
        attrs = {short(a): v for a, v in zip(AXES, f["scores"], strict=True)}
        mod = {key: self.mods[v] for key, v in attrs.items()}
        core = dict(n[f["core"]]["rows"])
        ancestry = p.get("ancestry", [""])[0]
        species = k.lower()
        speed = 35 if k == "Goliath" else 30
        feats = [f["feat"], *p.get("feat", [])]
        hp = (
            self.hp[j]
            + mod["CON"]
            + (n["dwarf_hp"]["additional_per_level"] if k == "Dwarf" else 0)
        )
        sight = (
            n.get(species + "_darkvision", {}).get("mechanics", {}).get("range_feet", 0)
        )
        if k == "Elf":
            line = n["elf_lineage"]["mechanics"]
            if ancestry == "Wood Elf":
                speed = line["wood_elf"]["speed_ft"]
            if ancestry == line["darkvision_range_override"]["lineage"]:
                sight = line["darkvision_range_override"]["range_feet"]
        sources = {
            f["core"],
            f["origin"],
            species,
            low + "_progression",
            *FEATURES[j].split(),
            *(species + "_" + x for x in TRAITS[k].split()),
            *(FEATS[x] for x in feats),
            *(x[0] for x in f["domains"].values()),
        }
        for field in ("order", "style", "invocation", "mastery"):
            sources.update(p.get(field, ()))
        if k == "Gnome":
            sources.add("gnome_" + ancestry.lower())
        if k == "Goliath":
            sources.add(ancestry)
        if j == "Wizard":
            sources.update(
                "wizard_spellbook_properties wizard_prepare wizard_copy_found_spell wizard_copy_book wizard_lost_spellbook".split()
            )
        if j == "Druid":
            sources.add("druid_hidden_message")
        if "Alert" in feats:
            sources.update(["alert_initiative_proficiency", "alert_initiative_swap"])
        if "Magic Initiate" in feats:
            sources.add("initiate_repeat")
        if p.get("tome") == ["conjured"]:
            sources.add("pact_tome_spells")
        training = set(f["trained"])
        checks = {
            skill: mod[axis]
            + pb * ((skill in training) + (skill in p.get("expertise", ())))
            for axis, group in SKILLS.items()
            for skill in group.split("|")
        }
        order = n[p["order"][0]]["mechanics"] if "order" in p else {}
        for skill in order.get("skills", []):
            checks[skill] += max(order["minimum_bonus"], mod["WIS"])
        prof = [short(t) for t in core["Saving Throw Proficiencies"].split(" and ")]
        abilities = {a: mod[a] + pb * (a in prof) for a in attrs}
        accounts = {}

        def stock(key, capacity, short_rest=None):
            require(key not in accounts and int(capacity) > 0, key)
            accounts[key] = dict(
                capacity=int(capacity),
                refresh={LONG: "full", **({SHORT: short_rest} if short_rest else {})},
            )
            return key

        slot = ability = None
        if "Prepared Spells" in level:
            provider = low + (
                "_pact_slots" if "Slot Level" in level else "_spell_slots"
            )
            source = "wizard_ability" if low == "wizard" else low + "_spell_ability"
            sources.update([provider, source, low + "_spell_focus"])
            av = n[source]
            a = (
                av.get("ability")
                or av.get("mechanics", {}).get("ability")
                or av["claim"].split()[0]
            )
            ability = short(a)
            require(ability in attrs, source)
            info = n[provider].get("mechanics", {})
            if "common_level_column" in info:
                require(
                    level[info["common_level_column"]] == "1"
                    and set(info["refresh"]) == {SHORT, LONG},
                    provider,
                )
                slot = stock(
                    info["resource"] + ":1", level[info["slot_count_column"]], "full"
                )
            else:
                slot = stock("slot:1", level["Spell Slots Level 1"])
        for rule, column, reset in [
            ("fighter_second_wind_uses", "Second Wind", "short_rest_recovery"),
            ("rage_uses", "Rages", "short_rest_restores"),
        ]:
            if rule in sources:
                stock(rule, level[column], n[rule]["mechanics"][reset])
        for rule, quantity in [
            ("goliath_ancestry", pb),
            ("dragonborn_breath", pb),
            ("dwarf_stonecunning", pb),
            ("bard_inspiration_uses", max(1, mod["CHA"])),
            (
                "paladin_lay_hands_pool",
                n["paladin_lay_hands_pool"]["mechanics"]["points_per_level"],
            ),
            (
                "sorcerer_innate_sorcery",
                n["sorcerer_innate_sorcery"]["mechanics"]["maximum_uses"],
            ),
            (
                "wizard_arcane_recovery",
                n["wizard_arcane_recovery"]["mechanics"]["uses_per_refresh"],
            ),
        ]:
            if rule in sources:
                stock(rule, quantity)
        if "orc_adrenaline_rush" in sources:
            stock("orc_adrenaline_rush", pb, "full")
        grants = []

        def grant(
            label,
            owner,
            stat,
            *,
            free=None,
            prepared=True,
            book=False,
            at_will=False,
            condition=None,
        ):
            key = self.spells[norm(label)]
            v = n[key]
            routes = []
            tier = v["level"]
            if prepared:
                if not tier or at_will:
                    routes.append("no slot")
                if free:
                    routes.append(free)
                if tier and slot and not at_will:
                    routes.append(slot)
            if "Ritual" in v["casting_time"] and (prepared or book) and not at_will:
                routes.append("read book ritual" if book and not prepared else "ritual")
            require(stat in attrs and owner in n and (book or routes), owner)
            grants.append(
                dict(
                    action=key,
                    label=v["name"],
                    via=owner,
                    ability=stat,
                    tier=tier,
                    attack=pb + mod[stat],
                    dc=8 + pb + mod[stat],
                    routes=routes,
                    condition=condition,
                    book=book,
                    prepared=prepared,
                )
            )

        for tier, field in enumerate(("cantrips", "prepared")):
            for spell in p.get(field, []):
                owner = self.s.spells[j, tier][spell][0]
                sources.add(owner)
                grant(spell, owner, ability, book=spell in p.get("book", []))
        for spell in p.get("book", []):
            if spell not in p["prepared"]:
                grant(spell, "starting_book", ability, prepared=False, book=True)
        if "ranger_favored_enemy" in sources:
            rule = n["ranger_favored_enemy"]["mechanics"]
            grant(
                n[rule["always_prepared_spell"]]["name"],
                "ranger_favored_enemy",
                ability,
                free=stock("ranger_favored_enemy", level["Favored Enemy"]),
            )
        if "druid_druidic" in sources:
            grant(
                n[n["druid_druidic"]["mechanics"]["always_prepared"]]["name"],
                "druid_druidic",
                ability,
            )
        for spell in self.s.lineage_spells(p):
            owner = {
                "Elf": "elf_lineage",
                "Tiefling": "tiefling_legacy",
                "Gnome": "gnome_" + ancestry.lower(),
            }[k]
            tier = n[self.spells[spell]]["level"]
            require(not tier or owner == "gnome_forest", owner)
            grant(
                spell,
                owner,
                short(p["lineage_ability"][0]),
                free=stock(owner, pb) if tier else None,
            )
        for field, owner in [("origin", f["origin"]), ("feat", "human_versatile")]:
            if field + "_ability" in p:
                stat = p[field + "_ability"][0]
                for spell in p[field + "_cantrips"]:
                    grant(spell, owner, stat)
                grant(
                    p[field + "_spell"][0],
                    owner,
                    stat,
                    free=stock(owner, n["initiate_spell"]["free_casts_per_long_rest"]),
                )
        if "invocation_armor_shadows" in sources:
            grant(
                n[n["invocation_armor_shadows"]["mechanics"]["spell"]]["name"],
                "invocation_armor_shadows",
                ability,
                at_will=True,
                condition="self",
            )
        if "invocation_pact_chain" in sources:
            grant(
                n[n["invocation_pact_chain"]["mechanics"]["learned_spell"]]["name"],
                "invocation_pact_chain",
                ability,
                at_will=True,
                condition="Magic action",
            )
        for field in ("tome_cantrip", "tome_ritual"):
            for spell in p.get(field, []):
                grant(spell, "pact_tome_spells", ability, condition="carrying book")
        require(sources <= n.keys(), str(sources - n.keys()))
        flags = []
        if len(training) != len(f["trained"]):
            flags.append("overlapping skill sources")
        if p["alignment"][0].endswith("_evil"):
            flags.append("check alignment with GM")
        if inputs["method"] == "roll" and inputs.get("rolls") is None:
            flags.append("reported rolls")
        return dict(
            job=j,
            kind=k,
            choices=p,
            background=inputs["bg"],
            base=inputs["base"],
            scores=attrs,
            modifiers=mod,
            hp=hp,
            initiative=mod["DEX"] + pb * ("Alert" in feats),
            skills=checks,
            saves=abilities,
            proficiency=pb,
            speed=speed,
            sight=sight,
            sources=sorted(sources),
            flags=flags,
            accounts=accounts,
            **identities(self.s, p, f, j),
            inventory=dict(
                **equipment(self.s, f, p, mod, j, k, inputs["basket"], order),
                kit=f["kit"],
                background=n[f["origin"]]["mechanics"]["equipment"]
                if p["background_kit"] == ["A"]
                else {},
                purchased=inputs["basket"],
                remaining_cp=f["remaining"],
            ),
            grants=grants,
        )
