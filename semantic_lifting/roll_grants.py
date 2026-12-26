"""Compile existing signed d20 roles with explicit recipient activation."""

import blake3
from semantic_lifting.action_factory import casting_terms
from semantic_lifting.damage import Damage, positive
from semantic_lifting.elapsed_speed import duration
from semantic_lifting.reviewed import Review, canonical, require
from semantic_lifting.target_scaling import project


def lower(graph, key, units):
    r = Damage(graph, {})
    rules = r.links(key, "has_rule")
    require(len(rules) == 2, "unbound rider")
    contributions = [
        (e["object"], e["role"])
        for e in graph.edges
        if e["subject"] == "d20_modifiers"
        and e["predicate"] == "uses_concept"
        and e["object"] in rules
        and e.get("role") in ("bonus_die", "penalty_die")
    ]
    require(len(contributions) == 1, "signed contribution")
    owner, role = contributions[0]
    attack_role = "roll_bonus" if role == "bonus_die" else "roll_penalty"
    r.node("attack_determine_modifiers")
    require(
        r.concept("attack_determine_modifiers", attack_role) == owner
        and owner
        not in graph.links(
            "attack_determine_modifiers",
            "uses_concept",
            "roll_bonus" if attack_role == "roll_penalty" else "roll_penalty",
        ),
        "attack sign",
    )
    r.node("d20_modifiers")
    r.links("d20_modifiers", "uses_concept", role)
    recipients = [
        e
        for e in graph.edges
        if e["subject"] == key
        and e["predicate"] == "uses_concept"
        and e.get("role", "").startswith("recipient_")
    ]
    require(len(recipients) == 1, "activation")
    activation = recipients[0]["role"]
    require(
        activation in ("recipient_on_cast", "recipient_on_failed_save")
        and r.concept(key, activation) == "creature",
        "recipient",
    )
    scale = r.concept(owner, "higher_slot_additional_targets")
    require(
        rules == {owner, scale}
        and set(r.mechanics(scale)) == {"extra_targets_per_slot", "base_slot"},
        "scaling owner",
    )
    for node in rules:
        require(
            set(r.node(node)) == {"claim", "id", "type", "mechanics"}
            and r.node(node)["type"] == "Rule",
            "extra rule",
        )
    limits = project(graph, key)
    fields = r.mechanics(owner)
    bonus = role == "bonus_die"
    amount, scope = ("adds", "roll_kinds") if bonus else ("subtract", "roll_types")
    gated = activation == "recipient_on_failed_save"
    require(
        set(fields)
        == {amount, scope, "base_targets"}
        | ({"requires_visible", "save"} if gated else set()),
        "unsupported effect",
    )
    require(
        fields[amount] == "1d4" and fields[scope] == ["attack_roll", "saving_throw"],
        "die and scope",
    )
    require(
        not gated
        or (fields["save"] == "Charisma" and fields["requires_visible"] is True),
        "save",
    )
    deps = r.links(owner, "uses_concept")
    needed = {key, scale, *fields[scope]}
    require(
        needed <= deps <= needed | {"creature", "spell_effect_overlap"},
        "effect references",
    )
    root = r.node(key)
    require(
        set(root) - {"material_requirement"}
        == {
            "id",
            "kind",
            "type",
            "claim",
            "name",
            "school",
            "components",
            "classes",
            "duration",
            "level",
            "range",
            "casting_time",
            "mechanics",
        },
        "root rider",
    )
    feet = positive(r.field(key, "mechanics.range_feet"))
    require(
        set(root["mechanics"]) == {"range_feet"}
        and root["range"] == f"{feet} feet"
        and root["casting_time"] == "Action",
        "range or action",
    )
    bound = duration(graph, key, units)
    require(
        bound["concentration"]
        and bound["maximum"]
        and "concentration" in r.links(key, "uses_concept"),
        "maintenance",
    )
    header = [
        f"Casting Time: {root['casting_time']}",
        f"Range: {root['range']}",
        f"Components: {root['components']}",
        f"Duration: {root['duration']}",
    ]
    texts = [units.get(ref, "") for ref in r.proof[key]]
    parts = sorted(
        t for t in texts if t.startswith(tuple(h.split(":")[0] + ":" for h in header))
    )
    require(parts in [sorted(header), [" ".join(header)]], "header")
    component = "spell_component_material"
    require(
        component in r.links(key, "uses_concept")
        and r.field(component, "mechanics.consumed_only_if_description_says") is True,
        "material policy",
    )
    material = root.get("material_requirement")
    components = root["components"]
    require(
        components.startswith("V, S, M (") and "consum" not in components, "component"
    )
    if material is None:
        require("GP" not in components, "missing cost")
    else:
        require(
            set(material) == {"minimum_gp", "consumed"}
            and material["consumed"] is False
            and components.endswith(f"worth {positive(material['minimum_gp'])}+ GP)"),
            "material",
        )
    table = r.concept(key, "cleric_list_membership_preparation_not_asserted")
    require(
        "cleric" in root["classes"]
        and r.node(table)["columns"][:2] == ["Spell", "School"]
        and [row[:2] for row in r.node(table)["rows"] if row[0] == root["name"]]
        == [[root["name"], root["school"]]],
        "membership",
    )
    ability = r.field("cleric_spell_ability", "mechanics.ability")
    require(ability == "Wisdom", "class ability")
    spec, modes = casting_terms(r, key)
    require(
        not modes and canonical([spec["price"], spec["turn_limit"]]) == b"[1,1]", "cost"
    )
    for node in [key, owner, scale, component]:
        for ref in r.proof[node]:
            require(
                ref in units
                and blake3.blake3(units[ref].encode()).hexdigest()
                == graph.evidence[ref]["content_hash"],
                "evidence",
            )
    spec.update(
        op="grant_roll_die",
        concentration=True,
        seconds=bound["seconds"],
        rounds=bound["rounds"],
        casting_time=root["casting_time"],
        components=components,
        material=material,
        range_feet=feet,
        base_targets=limits["base_targets"],
        extra_targets_per_slot=limits["extra_targets_per_slot"],
        visible=fields.get("requires_visible", False),
        save=fields.get("save"),
        rolls=fields[scope],
        signed_die=int(fields[amount][2:]) * (1 if bonus else -1),
        ability=ability,
    )
    return dict(
        id=key,
        steps=[spec],
        proof={**r.proof, **limits["proof"], **bound["proof"]},
        edges=sorted(r.edges),
    )


def discover(graph, roots, units):
    result = {}
    for key in sorted(roots):
        try:
            result[key] = lower(graph, key, units)
        except Review:
            continue
    return result
