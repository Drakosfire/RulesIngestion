"""Derive recipient bindings and independent contextual contributions from cited fields."""

from semantic_lifting.communication import fixed
from semantic_lifting.interaction import extent
from semantic_lifting.reviewed import require
from semantic_lifting.subscriptions import take
from semantic_lifting.disclosure import count, strings


def selection(p, root, m):
    scope = take(m, "recipients_scope")
    reach = root["range"]
    out = dict(scope=scope)
    if reach == "Touch":
        if "target_requirements" in m:
            fixed(m, target_requirements=["willing", "touched"])
            out["willing"] = True
        else:
            fixed(m, requires_touch=True)
        out["touch"] = True
    else:
        out["range"] = extent(root)
        if "range_feet" in m:
            fixed(m, range_feet=out["range"])
    for field in ("willing", "visible", "unarmored_target"):
        if "requires_" + field in m:
            fixed(m, **{"requires_" + field: True})
            out[field] = True
    if scope == "chosen_cube":
        out.update(
            cube=count(take(m, "cube_feet")), limit=count(take(m, "maximum_targets"))
        )
    elif scope == "all_in_sphere":
        fixed(m, filter_humanoid=True, creature_kind="Humanoid")
        out.update(radius=count(take(m, "radius_feet")), creature="Humanoid")
    elif scope == "visible_selection":
        fixed(m, automatic_success="fighting_caster_side")
        out.update(visible=True, auto_fighting=True)
    elif scope == "touch_group":
        fixed(m, base_slot=p["level"], base_targets=1)
        out.update(
            base=p["level"], limit=1, extra=count(take(m, "extra_targets_per_slot"))
        )
    elif scope == "chosen_emanation":
        require(reach == "Self", "aura origin")
        out.update(radius=count(take(m, "emanation_feet")))
    elif scope == "self":
        require(reach == "Self", "self")
    else:
        require(scope == "single", "recipient set")
        out["limit"] = 1
    if "save" in m:
        val = take(m, "save")
        require(
            val
            in {
                "Wisdom",
                "Charisma",
                "Constitution",
                "Dexterity",
                "Strength",
                "Intelligence",
            },
            "save",
        )
        out["save"] = val
    if "repeat_save" in m:
        fixed(m, repeat_save="end_of_targets_turn")
        require("save" in out, "no retry save")
        out["retry"] = True
    return out


def lower(r, p, root, m, fields):
    if "recipients_scope" not in m:
        return
    require(p.get("duration") and not root.get("mechanics"), "recipient header")
    select = selection(p, root, m)
    if "save" in select:
        r.node("saving_throw")
    rules = []

    def add(kind, **attrs):
        rules.append(dict(kind=kind, **attrs))

    def adjust(name, field):
        v = take(m, name)
        require(type(v) is int and -100 <= v <= 100 and v != 0, "adjustment")
        add("adjust", field=field, amount=v)

    for field in ["ac_modifier", "ac_bonus"]:
        if field in m:
            adjust(field, "ac")
    for name, op in [("speed_multiplier", "multiply"), ("speed_divisor", "divide")]:
        if name in m:
            add(op, value=count(take(m, name)))
    if "dexterity_save_modifier" in m:
        if type(m["dexterity_save_modifier"]) is int:
            adjust("dexterity_save_modifier", "dexterity_save")
        else:
            fixed(m, dexterity_save_modifier="Advantage")
            add("advantage", test="save", ability="Dexterity")
    if "can_react" in m:
        fixed(m, can_react=False)
        add("deny", cost="Reaction")
    if "on_turn_action_or_bonus_only" in m:
        fixed(m, on_turn_action_or_bonus_only=True, slow_actions=True)
        add("exclusive", costs=["Action", "Bonus Action"])
    if "maximum_attacks_with_attack_action" in m:
        add("limit_attacks", value=count(take(m, "maximum_attacks_with_attack_action")))
    if "somatic_failure_percent" in m:
        chance = count(take(m, "somatic_failure_percent"))
        require(chance <= 100, "percent")
        add("failure", component="Somatic", percent=chance)
    if "all_d20_advantage" in m:
        fixed(m, all_d20_advantage=True, target_d20_test_modifier="Advantage")
        add("advantage", test="any")
    if "incoming_attack_modifier" in m:
        fixed(m, incoming_attack_modifier="Disadvantage")
        add("disadvantage", test="attack", direction="incoming")
    if "ends_on_caster_recast" in m:
        fixed(m, ends_on_caster_recast=True)
        add("release", event="recast")
    if "extra_action" in m:
        fixed(m, extra_action=True, additional_actions_per_own_turn=1)
        actions = strings(take(m, "allowed_extra_actions"))
        require(
            set(actions) == {"Attack", "Dash", "Disengage", "Hide", "Utilize"},
            "extra action scope",
        )
        add(
            "opportunity",
            actions=actions,
            attacks=count(take(m, "maximum_attacks_on_extra_attack_action")),
        )
    if "ends" in m:
        fixed(m, ends="end_of_targets_next_turn", condition="Incapacitated", speed=0)
        add("after", condition="Incapacitated", speed=0)
    if "affect_perception" in m:
        fixed(
            m,
            affect_perception=True,
            affected=["Wisdom (Perception)", "Passive Perception"],
        )
        adjust("penalty", "perception")
    if "apply_stealth_bonus" in m:
        fixed(m, apply_stealth_bonus=True, leaves_tracks=False)
        adjust("stealth_bonus", "stealth")
        add("deny", cost="tracks")
    if "charisma_minimum" in m:
        fixed(
            m,
            charisma_minimum=True,
            check_ability="Charisma",
            magical_truth_reading="truthful",
        )
        n = count(take(m, "optional_roll_value"))
        require(n <= 20, "replacement face")
        add("replace", test="check", ability="Charisma", face=n)
        add("truth", value=True)
    if "mental_immunity" in m:
        fixed(m, mental_immunity=True)
        effects = strings(take(m, "blocked_interactions"))
        require(
            set(effects)
            == {
                "Psychic_damage",
                "Charmed",
                "sense_emotions",
                "sense_alignment",
                "read_thoughts",
                "magically_detect_location",
                "spell_gather_information",
                "spell_observe_remotely",
                "spell_control_mind",
            },
            "unknown protection",
        )
        add("immunity", effects=effects)
    if "choice_per_recipient" in m:
        fixed(
            m,
            choice_per_recipient=True,
            suppresses_existing=True,
            indifference_initial_attitude="Hostile",
            replacement_attitude="Indifferent",
            end_indifference_events=[
                "takes_damage",
                "witnesses_ally_damage",
                "spell_ends",
            ],
        )
        add(
            "choice",
            conditions=strings(take(m, "condition_immunity")),
            attitude="Indifferent",
            events=["takes_damage", "witnesses_ally_damage"],
        )
    if "ignore_difficult_terrain" in m:
        fixed(
            m,
            ignore_difficult_terrain=True,
            immune_to_magical_speed_reduction=True,
            prevent_speed_loss=True,
            swim_equals_speed=True,
            optional=True,
        )
        add(
            "mobility",
            immune=strings(take(m, "magically_prevented_conditions")),
            escape=count(take(m, "nonmagical_escape_movement_feet")),
        )
    if "base_ac_constant" in m:
        fixed(
            m,
            base_ac_modifier="Dexterity",
            modifier="Dexterity",
            ends_on_donning_armor=True,
        )
        add(
            "base_ac", constant=count(take(m, "base_ac_constant")), modifier="Dexterity"
        )
        add("release", event="don_armor")
    require(rules, "no contribution")
    return dict(context=dict(select=select, rules=rules))
