"""Bind reviewed SRD roles into a system-neutral expenditure port."""

from .common_program import SCHEMA
from .reviewed import canonical, digest, require
from .items import positive

# Extend the existing turn owner in the reviewed projection, never the archive.
ROLES = {
    "scope": "turn",
    "allowance": "action",
    "bonus": "bonus_action_limit",
    "timing": "bonus_action_timing",
    "grant": "bonus_action_grant",
    "trigger": "reaction_trigger",
    "response": "reaction_limit",
    "reactive": "marilith_reactive_306",
    "slot": "spell_one_slot_per_turn",
    "attack": "glossary_attack_action_base",
    "combination": "multiclass_extra_attack",
    "loading": "weapon_loading",
    "surge": "fighter_action_surge",
    "restriction": "spell_slow_effect",
    "opportunity": "spell_haste_benefits",
    "block": "glossary_incapacitated",
    "activation": "spell_casting_time",
    "potion": "gear_healing_potion_use",
    "replace": "ability_phb24_commander_strike_activation",
    "dice": "ability_phb24_commander_strike_pool",
    "offer": "ability_phb24_commander_strike_opportunity",
    "order": "action_statblock_commander_strike_activation",
}
ROOT = "turn_budget"


def bind(g):
    row = g.nodes[ROOT]
    require(
        "take one action" in row["claim"] and "On your turn" in row["claim"],
        "review ordinary turn quantity",
    )
    row["mechanics"] = dict(units=1, scope="own")
    g.nodes[ROLES["block"]]["mechanics"]["deny"] = [
        "action",
        "bonus",
        "response",
        "opportunity",
        "surge",
    ]
    for name, key in ROLES.items():
        if name not in ("scope", "allowance"):
            g.edges.append(
                dict(subject=ROOT, predicate="uses_concept", object=key, role=name)
            )
    for key, n in sorted(g.nodes.items()):
        if (
            n.get("trigger") == "attack_action_on_own_turn"
            and "attack_action_max_attacks" in n
        ):
            g.edges.append(
                dict(subject=ROOT, predicate="uses_concept", object=key, role="tier")
            )


def program(port):
    return dict(
        schema=SCHEMA, ports=dict(economy=port), proof=digest(canonical(port)), held=[]
    )


def compile_policy(g):
    links = [
        e for e in g.edges if e["subject"] == ROOT and e["predicate"] == "uses_concept"
    ]

    def node(key):
        require(
            key == ROLES["scope"] or g.links(key, "supported_by"),
            "missing evidence " + key,
        )
        return g.nodes[key]

    def role(name):
        keys = [e["object"] for e in links if e.get("role") == name]
        require(keys == [ROLES[name]], "missing or ambiguous " + name)
        return node(keys[0])

    def m(name):
        return role(name)["mechanics"]

    for name in ROLES:
        role(name)
    budget = node(ROOT)["mechanics"]
    require(
        budget["scope"] == "own"
        and m("timing")["own_turn_only"]
        and m("grant")["requires_explicit_grant"]
        and m("timing")["blocked_when_cannot_act"],
        "permissions",
    )
    require(
        m("response")["reset"] == "start_of_own_turn"
        and m("trigger")["requires_trigger"]
        and m("trigger")["any_turn"]
        and m("reactive")["reactions_per_turn"] == 1,
        "response",
    )
    require(
        m("loading")["shots_per_activation"] == 1
        and m("combination")["combine"] == "strongest_applicable_feature",
        "attack contract",
    )
    require(
        m("potion")["action"] == m("order")["action"] == "Bonus Action"
        and m("replace")["activation"] == "replace"
        and m("offer")["reaction"]
        and m("offer")["optional"],
        "grants",
    )
    require(
        m("block")["blocks_reactions"]
        and m("slot")["applies_to_slotless_casts"] is False,
        "restrictions",
    )
    tiers = {}
    for e in links:
        if e.get("role") == "tier":
            t = node(e["object"])
            require(t["trigger"] == "attack_action_on_own_turn", "trigger")
            key = f"{t['owner_class']}:{positive(t['class_level'])}"
            require(key not in tiers, "conflicting tier")
            tiers[key] = positive(t["attack_action_max_attacks"])
    require(
        len(tiers)
        == sum(
            n.get("trigger") == "attack_action_on_own_turn"
            and "attack_action_max_attacks" in n
            for n in g.nodes.values()
        )
        and tiers,
        "missing progression",
    )
    slow, haste, surge, die = m("restriction"), m("opportunity"), m("surge"), m("dice")
    require(
        slow["on_turn_action_or_bonus_only"]
        and slow["can_react"] is False
        and surge["on_own_turn"]
        and surge["maximum_per_turn"] == 1
        and surge["excluded_actions"] == ["Magic"],
        "exceptions",
    )

    def pool(label, n=1, window="own", **extra):
        return dict(label=label, units=positive(n), window=window, **extra)

    def op(*pools, own=True, **extra):
        return dict(pools=list(pools), own=own, units=1, **extra)

    # Rest windows here describe supplied balances, never inferred elapsed time.
    pools = dict(
        action=pool("Action", budget["units"]),
        bonus=pool("Bonus Action", m("bonus")["max_per_own_turn"]),
        response=pool("Reaction", refresh=dict(reactive="turn")),
        slot=pool("Spell slot", m("slot")["slot_spends_for_casting_per_turn"], "turn"),
        opportunity=pool(
            "Extra action",
            haste["additional_actions_per_own_turn"],
            requires="haste",
            only=haste["allowed_extra_actions"],
            cap=haste["maximum_attacks_on_extra_attack_action"],
        ),
        surge=pool(
            "Action Surge",
            surge["additional_actions"],
            requires="surge",
            costs=dict(reserve=1),
            **{"except": ["Magic", "paid"]},
        ),
        reserve=pool(
            "Surge use",
            surge["uses_by_minimum_fighter_level"]["2"],
            "rest",
            requires="surge",
        ),
        dice=pool("Superiority", die["capacity"], "rest", requires="maneuver"),
    )
    operations = dict(
        Attack=op(
            "action",
            "opportunity",
            "surge",
            children=positive(role("attack")["attack_action_max_attacks"]),
            tiers=tiers,
        ),
        Magic=op("action"),
        paid=op("action", costs=dict(slot=1)),
        bonus=op("bonus"),
        bonus_paid=op("bonus", costs=dict(slot=1)),
        respond=op("response", own=False, trigger=True),
        response_paid=op("response", own=False, trigger=True, costs=dict(slot=1)),
        replace=op(
            replaces="Attack",
            requires="maneuver",
            costs=dict(dice=positive(die["units"])),
        ),
        order=op("bonus", requires="order"),
    )
    for method in haste["allowed_extra_actions"]:
        if method != "Attack":
            operations[method] = op("action", "opportunity", "surge")
    modifiers = dict(
        incapacitated=dict(deny=m("block")["deny"]),
        slow=dict(
            deny=["response"],
            exclusive=["action", "bonus", "opportunity", "surge"],
            cap=slow["maximum_attacks_with_attack_action"],
        ),
    )
    result = program(dict(pools=pools, operations=operations, modifiers=modifiers))
    costs = {"Action": "Magic", "Bonus Action": "bonus"}
    result["casting"] = {
        k: costs[n["casting_time"]]
        for k, n in sorted(g.nodes.items())
        if n.get("casting_time") in costs
        and k.startswith("spell_")
        and g.links(k, "supported_by")
    }
    result["costs"] = {
        "attack": "Attack",
        "restore": "bonus",
        "slot": {"Magic": "paid", "bonus": "bonus_paid"},
    }
    result["sources"] = digest(
        canonical(
            sorted(
                (e["object"], sorted(g.links(e["object"], "supported_by")))
                for e in links
            )
        )
    )
    return result
