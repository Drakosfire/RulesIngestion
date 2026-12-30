"""First-level SRD choices from one reopened Gold revision. No execution authority."""

import re
from collections import defaultdict
from itertools import chain
from semantic_lifting.selections import (
    Scores,
    Selections,
    adjustments,
    ensure,
    purchase,
)
from semantic_lifting.reviewed import require

AXES = "Strength Dexterity Constitution Intelligence Wisdom Charisma".split()
# Reviewed qualifiers where a Gold claim has no typed collection. Source IDs
# are keys into the same revision, never new runtime actions.
SPECIES = "Dragonborn Dwarf Elf Gnome Goliath Halfling Human Orc Tiefling".split()
BACKGROUND = dict(
    Acolyte="background_acolyte",
    Criminal="background_criminal",
    Sage="sage_origin",
    Soldier="background_soldier",
)
GIANTS = "cloud_jaunt fire_burn frost_chill hill_tumble stone_endurance storm_thunder".split()
STYLES = "archery defense great_weapon_fighting two_weapon_fighting".split()
INVOCATIONS = "armor_shadows eldritch_mind pact_blade pact_chain pact_tome".split()
FEATS = dict(
    Alert="feat_alert",
    **{
        "Savage Attacker": "feat_savage_attacker",
        "Magic Initiate": "magic_initiate",
        "Skilled": "feat_skilled",
    },
)
ALIGNMENTS = "lawful_good neutral_good chaotic_good lawful_neutral neutral chaotic_neutral lawful_evil neutral_evil chaotic_evil".split()


def copper(cost):
    n, unit = cost.split()
    return int(n.replace(",", "")) * dict(CP=1, SP=10, EP=50, GP=100, PP=1000)[unit]


def norm(name):
    return name.replace("’", "'")


def market(nodes):
    prices = {}
    tools = {}
    for k, v in sorted(nodes.items()):
        if not k.startswith("equipment_") or "cost" not in v:
            continue
        if v["cost"] != "Varies":
            prices[k] = copper(v["cost"])
            if k.startswith("equipment_tool_"):
                tools[k] = norm(v["name"])
        elif "variants" in v:
            rows = re.findall(r"([^(),]+?) \(([0-9]+ [SG]P)[^)]*\)", v["variants"])
            require(rows and len(rows) == v["variants"].count("("), k)
            for label, price in rows:
                key = k + "/" + label.strip().lower()
                prices[key] = copper(price)
                tools[key] = label.strip().title()
    return prices, tools


def skill_domain(text, skills):
    if text.startswith("Choose any "):
        return int(text.split()[2]), tuple(skills)
    header, values = text.split(": ")
    pool = tuple(values.replace(", or ", ", ").replace(" or ", ", ").split(", "))
    require(set(pool) <= set(skills), text)
    return int(header.split()[1]), pool


def lists(nodes):
    spells = defaultdict(dict)
    for k, v in sorted(nodes.items()):
        found = re.fullmatch(
            r"([a-z]+)_(cantrip|level[01])_(?:spell_)?list(?:_p\d+)?", k
        )
        if k == "wizard_list":
            job, tier = "Wizard", 1
        elif found:
            job, tier = found[1].title(), int(found[2] == "level1")
        else:
            continue
        for name, _, flags in v["rows"]:
            label = norm(name)
            pool = spells[job, tier]
            require(label not in pool, k)
            pool[label] = (k, "R" in flags)
    return dict(spells)


def packages(row):
    segments = re.split(r"\(([ABC])\) ", row)[1:]
    result = {}
    for code, part in zip(segments[::2], segments[1::2], strict=True):
        part = part.split(";")[0]
        gp = re.search(r"(\d+) GP$", part)
        require(gp is not None, part)
        result[code] = (part, int(gp[1]))
    require(set(result) in ({"A", "B"}, {"A", "B", "C"}), row)
    return result


def mastery_domain(job, weapons):
    return [
        k
        for k, v in weapons.items()
        if (job != "Barbarian" or "Melee" in v["category"])
        and (
            job != "Rogue"
            or "Simple" in v["category"]
            or any(prop in v["properties"] for prop in ("Finesse", "Light"))
        )
    ]


class Space:
    def __init__(self, nodes):
        self.n = n = nodes
        self.jobs = tuple(r[0] for r in n["class_overview_table"]["rows"])
        self.kinds = tuple(SPECIES)
        self.origins = BACKGROUND
        self.skills = tuple(
            v["label"]
            for k, v in sorted(n.items())
            if k.startswith("skill_") and "label" in v
        )
        self.prices, self.tools = market(n)
        self.weapons = {
            k: v for k, v in sorted(n.items()) if k.startswith("equipment_weapon_")
        }
        self.spells = lists(n)
        require(
            n["initiate_repeat"]["mechanics"]["requires_different_list"]
            and n["feat_repeatability"]["mechanics"]["default_max_instances"] == 1,
            "feat multiplicity",
        )
        require(
            len(self.prices) == 207
            and len(self.tools) == 37
            and sum(map(len, self.spells.values())) == 211,
            "SRD equipment and memberships",
        )
        self.lang = n["origin_languages"]["mechanics"]
        self.languages = tuple(
            r[1]
            for r in n[self.lang["table"]]["rows"]
            if r[1] not in self.lang["automatic"]
        )
        self.rare = tuple(
            norm(x.rstrip("*"))
            for x in chain.from_iterable(n["rare_languages_table"]["rows"])
            if x
        )
        require(
            (
                len(set(self.jobs)),
                len(self.skills),
                len(self.weapons),
                len(self.languages),
            )
            == (12, 18, 38, 9),
            "SRD tables",
        )
        for key in [
            *FEATS.values(),
            *BACKGROUND.values(),
            *(s.lower() for s in SPECIES),
            *("feat_" + i for i in STYLES),
            *("invocation_" + i for i in INVOCATIONS),
            *("goliath_" + i for i in GIANTS),
            *("alignment_" + i for i in ALIGNMENTS),
        ]:
            require(key in n, key)
        for j in self.jobs:
            for tier, count in enumerate(self.counts(j)):
                require(not count or len(self.spells[j, tier]) >= count, j)
        point = n["score_point_cost"]
        dice = n["score_random_generation"]["mechanics"]
        boosts = n["score_background_adjustment"]["mechanics"]
        self.scores = Scores(
            tuple(n["array"]["values"]),
            {int(k): v for k, v in n[point["mechanics"]["table"]]["costs"].items()},
            point["budget"],
            dice["keep_highest"],
            dice["die_sides"],
            dice["dice_per_score"],
            boosts["score_cap"],
        )
        self.boosts = {}
        for bg, k in BACKGROUND.items():
            b = n[k]
            self.boosts[bg] = adjustments(
                AXES,
                b.get("ability_scores") or b["mechanics"]["ability_scores"],
                boosts["patterns"],
            )
            require(len(self.boosts[bg]) == 7, k)

    def level(self, j):
        v = self.n[j.lower() + "_progression"]
        row = dict(zip(v["columns"], v["rows"][0], strict=True))
        require(row["Level"] == "1" and int(row["Proficiency Bonus"]) == 2, j)
        return row

    def counts(self, j):
        row = self.level(j)
        return int(row.get("Cantrips", 0)), int(row.get("Prepared Spells", 0))

    def ancestry(self, kind, p):
        n = self.n
        root = kind.lower()
        size = (
            ["Small", "Medium"]
            if kind in ("Human", "Tiefling")
            else ["Small" if kind in ("Gnome", "Halfling") else "Medium"]
        )
        p.one("size", root, size)
        if kind == "Dragonborn":
            rows = n["dragonborn_ancestry"]["rows"]
            p.one(
                "ancestry",
                "dragonborn_ancestry",
                [color for row in rows for color in row[::2]],
            )
        if kind == "Goliath":
            p.one("ancestry", "goliath_ancestry", ["goliath_" + i for i in GIANTS])
        if kind in ("Tiefling", "Elf", "Gnome"):
            table = root + ("_legacy" if kind == "Tiefling" else "_lineage")
            v = n[table]
            names = (
                [r[0] for r in v["rows"]] if "rows" in v else v["mechanics"]["choices"]
            )
            p.one("ancestry", table, names)
            key = "elf_lineage_ability" if kind == "Elf" else table
            info = n[key]["mechanics"]
            p.one(
                "lineage_ability", key, info.get("ability_choices") or info["choices"]
            )

    def initiate(self, p, role, owner):
        c = self.n["initiate_cantrips"]
        p.one(role + "_ability", "initiate_cantrips", c["ability_choices"])
        for tier, count in enumerate(
            (c["cantrip_count"], self.n["initiate_spell"]["count"])
        ):
            p.pick(
                role + ("_spell" if tier else "_cantrips"),
                "initiate_spell" if tier else "initiate_cantrips",
                self.spells[owner, tier],
                count,
            )

    def magic(self, p, job, order):
        n = self.n
        low = job.lower()
        source = low + "_progression"
        can, prep = self.counts(job)
        if order:
            can += n[order]["mechanics"].get("extra_" + low + "_cantrips", 0)
        if can:
            p.pick("cantrips", source, self.spells[job, 0], can)
        if prep:
            pool = self.spells[job, 1]
            if job == "Wizard":
                pool = p.pick(
                    "book", "starting_book", pool, n["starting_book"]["count"]
                )
            p.pick("prepared", source, pool, prep)
        if job == "Warlock":
            option = p.one(
                "invocation",
                "warlock_invocations_initial",
                ["invocation_" + i for i in INVOCATIONS],
            )
            # The tome choices take effect on conjuring the book, not at creation.
            if option == "invocation_pact_tome":
                if p.one("tome", option, ["absent", "conjured"]) == "conjured":
                    rule = n["pact_tome_spells"]["mechanics"]
                    excluded = set(
                        chain.from_iterable(
                            p.values.get(i, ())
                            for i in (
                                "prepared",
                                "origin_spell",
                                "feat_spell",
                                "cantrips",
                                "origin_cantrips",
                                "feat_cantrips",
                            )
                        )
                    )
                    excluded.update(self.lineage_spells(p.values))
                    for tier, key in enumerate(("cantrip", "ritual")):
                        eligible = sorted(
                            {
                                spell
                                for (_, rank), pool in self.spells.items()
                                if tier == rank
                                for spell, (_, ritual) in pool.items()
                                if not tier or ritual
                            }
                        )
                        p.pick(
                            "tome_" + key,
                            "pact_tome_spells",
                            eligible,
                            rule[key + "_count"],
                            exclude=excluded,
                        )

    def lineage_spells(self, choice):
        ancestry = choice.get("ancestry", [None])[0]
        for source in ("tiefling_legacy", "elf_lineage"):
            for row in self.n[source]["rows"]:
                if row[0] == ancestry:
                    (spell,) = re.findall("know the ([A-Za-z ]+) cantrip", row[1])
                    return [spell] + (
                        [self.n["tiefling_otherworldly_presence"]["mechanics"]["spell"]]
                        if source == "tiefling_legacy"
                        else []
                    )
        if ancestry == "Rock":
            return self.n["gnome_rock"]["mechanics"]["known_cantrips"]
        if ancestry == "Forest":
            return ["Minor Illusion", "Speak with Animals"]
        return []

    def build(
        self,
        job,
        kind,
        bg,
        method,
        base,
        delta,
        choices,
        basket,
        *,
        rolls=None,
        witness=False,
    ):
        ensure(job in self.jobs and kind in self.kinds and bg in self.origins, "origin")
        self.scores.check(method, base, rolls)
        scores = self.scores.apply(base, delta)
        ensure(tuple(delta) in self.boosts[bg], "adjustment")
        p = Selections(choices, witness=witness)
        n = self.n
        job_id = job.lower()
        core = "wizard_traits" if job == "Wizard" else job_id + "_core"
        traits = dict(n[core]["rows"])
        progress = self.level(job)
        p.one("alignment", "alignment_record", ALIGNMENTS)
        p.pick(
            "languages",
            "origin_languages",
            self.languages,
            self.lang["additional_standard_count"],
        )
        self.ancestry(kind, p)
        origin = BACKGROUND[bg]
        b = n[origin]
        info = b["mechanics"]
        trained = list(b.get("skills") or info["skills"])
        feat = info.get("feat") or "Magic Initiate"
        if feat == "Magic Initiate":
            self.initiate(
                p, "origin", info.get("feat_list") or b["entitlement"]["list"].title()
            )
        count, domain = skill_domain(traits["Skill Proficiencies"], self.skills)
        trained.extend(
            p.pick(
                "skills",
                core,
                domain,
                count,
                exclude=trained if witness and "skills" not in choices else (),
            )
        )
        if kind in ("Elf", "Human"):
            elf = kind == "Elf"
            key = "elf_keen_senses" if elf else "human_skillful"
            trained.append(
                p.one(
                    "ancestry_skill",
                    key,
                    n[key]["mechanics"]["choices"] if elf else self.skills,
                    exclude=trained
                    if witness and "ancestry_skill" not in choices
                    else (),
                )
            )
        if kind == "Human":
            extra = p.one(
                "feat",
                "human_versatile",
                FEATS,
                exclude=[feat] if feat != "Magic Initiate" else [],
            )
            if extra == "Skilled":
                added = p.pick(
                    "skilled",
                    "feat_skilled",
                    (*self.skills, *self.tools),
                    n["feat_skilled"]["mechanics"]["choices"],
                )
                trained.extend(x for x in added if x in self.skills)
            if extra == "Magic Initiate":
                lst = p.one(
                    "list",
                    "initiate_repeat",
                    n["initiate_cantrips"]["available_lists"],
                    exclude=[info.get("feat_list") or b["entitlement"]["list"].title()]
                    if feat == extra
                    else [],
                )
                self.initiate(p, "feat", lst)
        if job == "Rogue":
            p.pick(
                "expertise",
                "rogue_expertise",
                list(dict.fromkeys(trained)),
                n["rogue_expertise"]["mechanics"]["choices_by_rogue_level"]["1"],
            )
            p.one(
                "language",
                "rogue_thieves_cant",
                [*self.languages, *self.rare],
                exclude=(*p.values["languages"], "Thieves' Cant"),
            )
        if job == "Fighter":
            p.one("style", "fighter_fighting_style", ["feat_" + s for s in STYLES])
        order = None
        if job in ("Cleric", "Druid"):
            key = "cleric_divine_order" if job == "Cleric" else "druid_primal_order"
            order = p.one("order", key, n[key]["mechanics"]["options"])
        if "Weapon Mastery" in progress["Class Features"]:
            key = ("barb" if job == "Barbarian" else job_id) + "_weapon_mastery"
            m = n[key].get("mechanics", {})
            count = (
                progress.get("Weapon Mastery")
                or m.get("kind_count")
                or m.get("weapon_kinds")
                or m["weapon_kind_count"]
            )
            filtered = mastery_domain(job, self.weapons)
            p.pick("mastery", key, filtered, int(count))
        self.magic(p, job, order)
        packages_by_id = packages(traits["Starting Equipment"])
        pack, cash = packages_by_id[p.one("kit", core, packages_by_id)]
        pkg = p.one("background_kit", origin, ["A", "B"])
        if (
            pkg == "A"
            and bg == "Acolyte"
            or job in ("Paladin", "Cleric")
            and p.values["kit"] == ("A",)
        ):
            for scope, enabled in [
                ("origin", pkg == "A" and bg == "Acolyte"),
                ("class", job in ("Paladin", "Cleric") and p.values["kit"] == ("A",)),
            ]:
                if enabled:
                    p.one(
                        scope + "_symbol",
                        origin if scope == "origin" else core,
                        [
                            k
                            for k in self.prices
                            if k.startswith("equipment_holy_focus_")
                        ],
                    )
        instruments = [
            k for k in self.tools if k.startswith("equipment_tool_musical_instrument/")
        ]
        games = [k for k in self.tools if k.startswith("equipment_tool_gaming_set/")]
        if job == "Monk":
            artisan = [
                k for k in self.tools if "Artisan" in n.get(k, {}).get("claim", "")
            ]
            p.one("tool", core, artisan + instruments)
        if job == "Bard":
            p.pick("instruments", core, instruments, 3)
            if p.values["kit"] == ("A",):
                p.one("instrument", core, instruments)
        if bg == "Soldier":
            p.one("gaming", origin, games)
        remaining = purchase(
            self.prices,
            (
                cash
                + (
                    info["package_gp"]
                    if pkg == "A"
                    else n["background_equipment_choice"]["mechanics"]["cash_gp"]
                )
            )
            * 100,
            basket,
        )
        for tier, key in enumerate(("cantrip", "level_1")):
            count = basket.get("equipment_gear_spell_scroll_" + key, 0)
            if count:
                pool = sorted(
                    {
                        spell
                        for (_, rank), pool in self.spells.items()
                        if rank == tier
                        for spell in pool
                    }
                )
                for i in range(count):
                    p.one(
                        f"scroll_{tier}_{i}", "equipment_gear_spell_scroll_" + key, pool
                    )
        return dict(
            job=job,
            kind=kind,
            bg=bg,
            base=list(base),
            method=method,
            delta=list(delta),
            choices=p.finish(),
            basket=basket,
            rolls=rolls,
        ), dict(
            scores=scores,
            trained=trained,
            domains=p.domains,
            remaining=remaining,
            kit=pack,
            origin=origin,
            feat=feat,
            progress=progress,
            core=core,
        )
