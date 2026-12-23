"""Compile a single post-save damage event from reviewed effect ownership."""

import itertools
import re

from semantic_lifting.consequences import movement_terms
from semantic_lifting.derive import Route
from semantic_lifting.direct_save import direct_policy
from semantic_lifting.mixed_save import mixed
from semantic_lifting.next_attack import modifier
from semantic_lifting.reviewed import canonical, digest, require
from semantic_lifting.secondary import selected
from semantic_lifting.srd_program import Review
from semantic_lifting.type_save import typed


def positive(n):
    require(type(n) is int and 0 < n <= 100, "invalid quantity")
    return n


def pool(fields):
    flat = [
        (positive(value), positive(int(key[6:])))
        for key, value in fields.items()
        if re.fullmatch(r"base_d[1-9][0-9]*", key)
    ]
    if "base_dice" in fields or "die_sides" in fields:
        flat.append(
            (positive(fields.get("base_dice")), positive(fields.get("die_sides")))
        )
    require(len(flat) == 1 and flat[0][1] >= 2, "ambiguous pool")
    return flat[0]


def scaling(level, fields, policy, count, sides, *, fixed=False):
    require(type(level) is int and 0 <= level <= 9, "spell level")
    table = fields.get("dice_at_minimum_character_level")
    increments = [k for k in fields if k.startswith(("extra_", "additional_"))]
    if level:
        require(
            policy.get("effective_level_source") == "slot_level"
            and policy.get("scope") == "this_casting"
            and table is None,
            "slot policy",
        )
        if fixed:
            require(not increments and "base_slot" not in fields, "conflicting growth")
            return {"basis": "fixed", "base": level}
        require(
            positive(fields.get("base_slot")) == level
            and len(increments) == 1
            and increments[0]
            in {
                "extra_dice_per_slot",
                f"extra_d{sides}_per_slot",
                f"additional_d{sides}_per_slot",
            },
            "slot increment",
        )
        return {
            "basis": "slot",
            "base": level,
            "increment": positive(fields[increments[0]]),
        }
    require(
        policy.get("level_basis") == "total_character_level"
        and not increments
        and "base_slot" not in fields
        and isinstance(table, dict)
        and table.get("1") == count,
        "tier policy",
    )
    require(
        all(re.fullmatch(r"[1-9][0-9]?", k) and int(k) <= 20 for k in table), "tier key"
    )
    tiers = sorted((int(k), positive(n)) for k, n in table.items())
    require(
        len(tiers) > 1 and all(a[1] < b[1] for a, b in itertools.pairwise(tiers)),
        "tier counts",
    )
    return {"basis": "character", "tiers": tiers}


class Damage(Route):
    def mechanics(self, key):
        value = self.node(key).get("mechanics")
        require(isinstance(value, dict), "missing mechanics")
        return value

    def failed_roll(self, action, effect):
        rule = self.node(effect)
        rider = modifier(self, action, effect, hit=False)
        level = self.field(action, "level")
        continuations = [
            edge["role"]
            for edge in self.g.edges
            if edge["subject"] == action
            and edge["predicate"] == "uses_concept"
            and (edge.get("role") or "").endswith("_effect_continuation")
        ]
        require(
            rule.keys()
            == {
                "id",
                "claim",
                "type",
                "attack_role",
                "trigger",
                "damage_type",
                "die",
                "dice_by_level",
                "perception",
                "deadline",
                "successful_save",
                "range_feet",
            }
            and level == 0
            and rule["successful_save"] == "none"
            and rule["damage_type"]
            in [row[0] for row in self.field("glossary_damage_types_table", "rows")]
            and not self.links(action, "scales_damage_by")
            and len(continuations) == 1
            and self.concept(action, continuations[0]) == effect,
            "failed save terms",
        )
        ability = self.concept(effect, "save_ability")
        require(
            self.g.nodes.get(ability, {}).get("kind") == "Ability"
            and ability in {"wisdom", "constitution", "dexterity"},
            "ability",
        )
        self.node("saving_throw")
        table = rule["dice_by_level"]
        require(
            isinstance(table, dict) and set(table) == {"1", "5", "11", "17"},
            "cantrip bands",
        )
        count = positive(table["1"])
        die = positive(rule["die"])
        require(die >= 2, "die")
        growth = scaling(
            level,
            {"dice_at_minimum_character_level": table},
            self.mechanics(self.concept(effect, "character_level_scaling")),
            count,
            die,
        )
        return {
            "op": "save_damage",
            "ability": ability,
            "resolution": "saving_throw",
            "damage_type": rule["damage_type"],
            "base": count,
            "sides": die,
            "growth": growth,
            "scope": "one",
            "success": {"kind": "none"},
            "on_failure": rider,
            "perception": rule["perception"],
        }

    def lower(self, action):
        root = self.node(action)
        effect = self.single(action, "deals_damage")
        if self.g.links(
            effect, "uses_concept", "later_amount"
        ) or "growth_scope" in self.g.nodes.get(effect, {}):
            from semantic_lifting.delayed_damage import lower as delayed

            return delayed(self, action, effect, attack=False)
        if "attack_role" in self.g.nodes.get(effect, {}) or self.g.links(
            effect, "uses_concept", "failed_save_next_attack"
        ):
            return self.failed_roll(action, effect)
        scale = self.single(action, "scales_damage_by")
        consequence = self.links(action, "uses_concept", "area_consequence")
        require(len(consequence) <= 1, "ambiguous area consequence")
        rule = self.node(effect)
        data = self.mechanics(effect)
        extra = {}
        require(root.get("kind") == "Spell", "spell")
        selection = self.links(action, "uses_concept", "target_selection")
        if "fraction_scope" in rule or self.g.links(
            effect, "uses_concept", "component_domain"
        ):
            require(
                not selection
                and not consequence
                and not self.g.links(effect, "uses_concept", "save_type_domain"),
                "mixed scope",
            )
            data, extra = mixed(self, action, effect, scale)
        elif (
            self.g.links(effect, "uses_concept", "save_type_domain")
            or (
                {"automatic_failure_type", "disadvantaged_creature_types"} & data.keys()
            )
            or "object_damage" in rule
        ):
            require(not selection and not consequence, "competing scope")
            data, extra = typed(self, action, effect, scale)
        elif selection:
            require(
                len(selection) == 1 and scale == effect and not consequence,
                "competing owners",
            )
            data, extra = selected(self, action, effect, next(iter(selection)))
        else:
            require(
                self.links(action, "has_rule") == {effect, scale} | consequence,
                "unsupported ownership",
            )
        require(
            rule.get("area_consequence", False) is bool(consequence),
            "unbound area consequence",
        )
        if consequence:
            (owner,) = consequence
            node = self.node(owner)
            flag = "ignites_flammable_not_worn_or_carried"
            condition = self.concept(owner, "object_condition")
            self.node(condition)
            flags = [
                src[flag] for src in (node, node.get("mechanics", {})) if flag in src
            ]
            require(
                condition == "glossary_burning"
                and rule.get("recipients") == "simultaneous"
                and len(flags) == 1
                and flags[0] is True,
                "unsupported object consequence",
            )
            extra["area_effect"] = {
                "condition": "burning",
                "requires": ["flammable"],
                "exclude": ["worn", "carried"],
            }
        if (
            "damage_terms" in rule
            or "ignored_save_cover" in data
            or self.links(effect, "uses_concept", "cover_policy")
        ):
            require(rule.get("recipients") == "one" and scale == effect, "direct owner")
            data = rule.get("damage_terms")
            extra["direct"] = direct_policy(self, effect, data)
        if "killed_result" in data or self.g.links(
            effect, "uses_concept", "on_damage_death"
        ):
            death = self.concept(effect, "on_damage_death")
            require(
                not extra
                and not selection
                and not consequence
                and self.links(action, "has_rule") == {effect, scale}
                and effect != scale
                and self.concept(effect, "recipient_kind") == "creature"
                and self.concept(effect, "higher_slot_damage") == scale
                and self.concept(effect, "successful_save_rounding_context")
                == "fraction_round_down"
                and self.concept(effect, "resolution") == "saving_throw"
                and death == "glossary_dead_spirit"
                and self.field(death, "requires_revival") is True
                and self.field(action, "duration") == "Instantaneous"
                and self.field(action, "casting_time") == "Action"
                and self.field(action, "components")
                and rule.get("recipients") == "simultaneous"
                and rule.get("successful_save") == "fraction"
                and self.field(effect, "mechanics.killed_result")
                == "frozen_until_thawed",
                "unsupported death consequence",
            )
            # Native rounding has mixed evidence IDs. It identifies context only.
            # The reviewed half-save policy supplies the actual rounding rule.
            self.node("creature")
            policy_id = self.concept(effect, "success_policy")
            require(
                "fraction_round_down"
                in self.links(policy_id, "uses_concept", "context"),
                "rounding policy context",
            )
            _, die = pool(data)
            base = {"id", "type", "claim", "mechanics"}
            require(
                rule.keys() == base | {"recipients", "successful_save"}
                and self.node(scale).keys() == base
                and root.keys()
                <= {
                    "id",
                    "type",
                    "claim",
                    "kind",
                    "name",
                    "level",
                    "school",
                    "classes",
                    "components",
                    "casting_time",
                    "range",
                    "duration",
                }
                and data.keys()
                == {
                    f"base_d{die}",
                    "cone_feet",
                    "killed_result",
                    "save",
                    "success_divisor",
                    "type",
                }
                and self.mechanics(scale).keys()
                == {"base_slot", f"additional_d{die}_per_slot"},
                "unreviewed damage terms",
            )
            extra["on_death"] = {"kind": "frozen_statue", "until": "thawed"}
        if "push_feet" in data or "push_on" in rule or "audible_feet" in rule:
            require(
                scale == effect
                and rule.get("recipients") == "simultaneous"
                and not extra,
                "movement scope",
            )
            data, extra["consequences"] = movement_terms(self, effect, rule, data)
        amount = self.mechanics(self.concept(effect, "amount"))
        require(amount == {"minimum_damage": 0}, "damage policy")
        resolution = self.concept(effect, "resolution")
        self.node(resolution)
        ability = self.concept(effect, "save_ability")
        label = self.node(ability).get("ability_label")
        require(label and data.get("save") == label, "ability conflict")
        fixed = "slot_damage_policy" in rule
        if fixed:
            require(
                rule["slot_damage_policy"] == "fixed"
                and effect == scale
                and root.get("level")
                and "base_dice" not in data,
                "fixed slot policy",
            )
            data = {**data, "base_dice": positive(data.get("dice"))}
        count, sides = pool(data)
        kinds = [data[k] for k in ("damage_type", "type") if k in data]
        require(
            len(kinds) == 1 and isinstance(kinds[0], str) and kinds[0].strip(),
            "damage type",
        )
        growth = scaling(
            root.get("level"),
            data if effect == scale or "pools" in extra else self.mechanics(scale),
            self.mechanics(self.concept(scale, "scale_basis")),
            count,
            sides,
            fixed=fixed,
        )
        scope = rule.get("recipients")
        if scope == "simultaneous":
            policy = self.mechanics(self.concept(effect, "distribution"))
            require(
                policy
                == {
                    "min_targets": 2,
                    "requires_simultaneous_saves": True,
                    "roll_count": 1,
                },
                "unsupported distribution",
            )
        else:
            require(
                scope == "one"
                and not self.links(effect, "uses_concept", "distribution"),
                "scope",
            )
        success = rule.get("successful_save")
        if success == "fraction":
            policy = self.mechanics(self.concept(effect, "success_policy"))
            require(
                policy.get("rounding") == "down"
                and policy.get("requires_effect_permission") is True
                and positive(data.get("success_divisor")) == policy.get("divisor")
                and data["success_divisor"] > 1,
                "fraction",
            )
            result = {"kind": "floor", "divisor": data["success_divisor"]}
        else:
            require(
                success == "none"
                and "success_divisor" not in data
                and not self.links(effect, "uses_concept", "success_policy"),
                "unspecified success",
            )
            result = {"kind": "none"}
        return {
            **extra,
            "op": "save_damage",
            "ability": ability,
            "resolution": resolution,
            "damage_type": kinds[0],
            "base": count,
            "sides": sides,
            "growth": growth,
            "scope": scope,
            "success": result,
        }


def compile_damage(graph, meta, action, revision):
    route = Damage(graph, {})
    try:
        step = route.lower(action)
    except (KeyError, TypeError, ValueError) as exc:
        raise Review("malformed damage graph") from exc
    units = {i: graph.evidence[i] for ids in route.proof.values() for i in ids}
    body = {
        "schema_version": "rules_formal_artifact_v2",
        "rule_id": action,
        "rule_version": str(meta["revision"]),
        "ruleset_id": meta["ruleset"],
        "decision": {
            "routes": [
                {
                    "id": action,
                    "steps": [step],
                    "proof": route.proof,
                    "edges": sorted(route.edges),
                }
            ]
        },
        "evidence": {"graph": meta, "units": units},
        "compiler": {"id": "rulesingestion.damage", "revision": revision},
        "review": meta["review"],
    }
    return dict(body, canonical_sha256=digest(canonical(body)))
