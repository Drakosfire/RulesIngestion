"""Turn independent, cited Gold table rows into attack modes. No actor dispatch."""

import re
from .offers import dice
from .reviewed import require
from .disclosure import count


def specification(row):
    category, delivery, unit = row["category"].split()
    require(
        unit == "Weapons"
        and category in ("Simple", "Martial")
        and delivery in ("Melee", "Ranged"),
        "category",
    )
    raw, kind = row["damage"].split()
    stats = dict(fixed=count(int(raw))) if raw.isdecimal() else dice(raw)
    traits = []
    for part in row["properties"].split(", "):
        if part == "—":
            require(row["properties"] == part, "empty property")
            continue
        name, _, tail = part.partition(" (")
        require(name not in traits, "duplicate property")
        traits.append(name)
        if name in ("Ammunition", "Thrown"):
            m = re.fullmatch(r"Range (\d+)/(\d+)(?:; (\w+))?\)", tail)
            require(
                m and "long" not in stats and bool(m[3]) == (name == "Ammunition"),
                "delivery",
            )
            near, far = map(int, m.groups()[:2])
            require(0 < near <= far, "range")
            stats.update(range=near, long=far, ammo=m[3])
        elif name == "Versatile":
            require(tail.endswith(")") and delivery == "Melee", "grip")
            stats["alternate"] = dice(tail[:-1])
        elif name == "Two-Handed" and tail:
            require(tail == "unless mounted)", "grip exception")
            stats["mounted"] = True
        else:
            require(
                not tail
                and name
                in ("Light", "Heavy", "Two-Handed", "Reach", "Loading", "Finesse"),
                "property",
            )
    require(
        (delivery != "Ranged" or "long" in stats)
        and ("Loading" not in traits or stats.get("ammo"))
        and ("Ammunition" not in traits or delivery == "Ranged"),
        "missing delivery",
    )
    require(kind in ("Slashing", "Bludgeoning", "Piercing"), "damage type")
    return dict(
        **stats,
        category=category,
        delivery=delivery,
        kind=kind,
        traits=traits + [delivery],
        mastery=row["mastery"],
    )


def compile_table(roles, node):
    require(node("action_kind")["kind"] == "Encounter concept", "activation")
    table = {}
    for name in sorted(k for k in roles if k.startswith("item_")):
        row = node(name)
        require(row["name"] not in table, "ambiguous table")
        table[row["name"]] = specification(row)
    require(table, "empty table")
    rules = {
        k[5:]: node(k)["mechanics"] for k in sorted(roles) if k.startswith("rule_")
    }
    # Require the semantics implemented by the consumer. A property label
    # alone never supplies a rule. Quantities come from the graph.
    require(
        rules["permission"] == dict(requires_feature_unlock=True)
        and rules["proficiency"] == dict(requires_proficiency_for_attack_bonus=True)
        and rules["damage"]
        == dict(ability_basis="attack_ability", default_add_to_fixed_damage=False)
        and rules["bonus"]["permits_weapon_property_override"] is True
        and rules["bonus"]["proficient_attack_adds_proficiency"] is True
        and rules["finesse"]["same_for_attack_and_damage"] is True
        and rules["versatile"]["alternative_damage_requires_melee_attack_and_two_hands"]
        is True
        and rules["thrown"]["thrown_melee_uses_melee_ability"] is True
        and rules["loading"]["shots_per_activation"] == 1
        and rules["ammunition"]["one_handed_requires_free_hand_to_load"] is True
        and "attack_with_weapon" in rules["reach"]["contexts"]
        and rules["light"]["requires_different_weapon"]
        and rules["light"]["requires_own_turn"]
        and rules["light"]["extra_attacks"] == 1,
        "property policy",
    )
    for key, field in [
        ("heavy", "minimum_score"),
        ("hands", "hands_required_when_attacking"),
        ("ammunition", "per_ranged_attack"),
        ("reach", "added_feet"),
    ]:
        count(rules[key][field])
    tiers = []
    for name in sorted(k for k in roles if k.startswith("attack_tier_")):
        t = node(name)
        require(t["trigger"] == "attack_action_on_own_turn", "attack clock")
        tiers.append(
            dict(
                level=count(t["class_level"]),
                count=count(t["attack_action_max_attacks"]),
                **{"class": t["owner_class"]},
            )
        )
    mods = {}
    for r in node("modifiers")["rows"]:
        for i in range(r["min"], r["max"] + 1):
            require(str(i) not in mods, "overlapping score")
            mods[str(i)] = r["modifier"]
    require(len(mods) == 30 and tiers, "incomplete advancement")
    effects = {
        k[8:]: node(k)["mechanics"] for k in sorted(roles) if k.startswith("mastery_")
    }
    for spec in table.values():
        require(spec["mastery"] in effects, "missing mastery")
    return dict(
        weapons=table,
        rules=rules,
        effects=effects,
        modifiers=mods,
        tiers=tiers,
        base=count(node("attack_base")["attack_action_max_attacks"]),
    )


def bind(t, sheet):
    """Trusted host projection. Compare the independently printed totals."""
    result = {}
    rules = t["rules"]
    proficiency = sheet["proficiencies"].split(", ")
    for row in sheet["rows"]:
        label = " ".join(reversed(row["label"].split(", ")))
        if label == "Unarmed Strike":
            spec = t["unarmed"]
            mod = t["modifiers"][str(sheet["scores"]["Strength"])]
            require(
                "unarmed" not in result
                and row["kind"] == spec["kind"]
                and row["bonus"] == mod + sheet["proficiency"]
                and row["damage"] == str(max(0, spec["base"] + mod)),
                "unarmed discrepancy",
            )
            result["unarmed"] = dict(
                ability="Strength", bonus=row["bonus"], modifier=mod
            )
            continue
        require(label in t["weapons"], "unresolved occurrence")
        spec = t["weapons"][label]
        trained = (
            spec["category"] + " Weapons" in proficiency
            or label in proficiency
            or (
                len(label.split()) == 2
                and (", " + ", ".join(reversed(label.split())) + ", ")
                in (", " + sheet["proficiencies"] + ", ")
            )
        )
        selected = [x["property"] for x in sheet["training"] if x["label"] == label]
        require(selected in ([], [spec["mastery"]]), "ambiguous training")
        abilities = (
            rules["finesse"]["choices"]
            if "Finesse" in spec["traits"]
            else [rules["bonus"]["default_ability"][spec["delivery"].lower()]]
        )
        values = {a: t["modifiers"][str(sheet["scores"][a])] for a in abilities}
        matches = [
            (a, m)
            for a, m in values.items()
            if m + (sheet["proficiency"] if trained else 0) == row["bonus"]
        ]
        require(len(matches) == 1, "ambiguous or inconsistent ability")
        a, m = matches[0]
        damage = (
            str(spec["fixed"])
            if "fixed" in spec
            else f"{spec['dice']}d{spec['sides']}" + (f"{m:+d}" if m else "")
        )
        require(
            row["kind"] == spec["kind"] and damage == row["damage"],
            "damage discrepancy",
        )
        key = str(row["line"])
        require(key not in result, "duplicate occurrence")
        result[key] = dict(
            item=label, trained=trained, mastered=bool(selected), ability=a
        )
    return dict(
        choices=result,
        revision=sheet["revision"],
        version=sheet["version"],
        scores=sheet["scores"],
        proficiency=sheet["proficiency"],
        **{"class": sheet["owner"], "class_level": sheet["level"]},
    )
