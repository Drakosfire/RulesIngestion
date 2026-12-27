"""Qualify native claims in place. Keep missing owners and unknown fields visible."""

from semantic_lifting.reviewed import require
from ..area_composition.transfer.graph import edge


def bind(g, key, family, facts=None):
    owners = g.links(key, "has_rule")
    if not owners:
        return
    for owner in sorted(owners):
        node = g.nodes[owner]
        fields = node.get("mechanics", {})
        meta = node.setdefault("semantics", {})
        if family in {"grant", "light", "combined"}:
            patch = (facts or {}).get(owner, {})
            if patch:
                require(
                    g.links(owner, "supported_by") & g.evidence.keys()
                    and not fields.keys() & patch.keys(),
                    "unverified owner change",
                )
                fields.update(patch)
            if family == "grant":
                grant_roles(g, owner, fields)
            else:
                light_roles(g, owner, fields, meta)
        meta["linked_fields"] = sorted(fields)
        meta["domain"] = family
        if family == "hit":
            if fields.get("helper_within_reach") and fields.get("check"):
                for role, concept in [
                    ("escape_cost", "action_general"),
                    ("escape_dc", "spell_save_dc"),
                    ("escape_skill", "skill_athletics"),
                ]:
                    edge(g, owner, "uses_concept", concept, role=role)
            # Reuse the dice policy even when the hit occurred before casting.
            if any(
                f in fields
                for f in (
                    "weapon_damage_rider",
                    "hit_rider",
                    "repeat_burn",
                    "hit_damage",
                    "base_radiant_d6",
                    "per_caster_hit",
                )
            ):
                edge(
                    g,
                    owner,
                    "uses_concept",
                    "critical_damage",
                    role="additional_attack_dice",
                )
            if fields.get("target_turn_event_order"):
                require("save" in fields, "order without save")
                edge(
                    g, owner, "uses_concept", "saving_throw", role="release_on_success"
                )


def grant_roles(g, owner, m):
    # A point inside an origin has its own radius. Preserve the native units.
    if "radius_feet" in m and "height_feet" in m:
        g.nodes[owner]["semantics"]["radius_role"] = "origin"
    if "radius_feet" in m and "repeat_strike" in m:
        g.nodes[owner]["semantics"]["radius_role"] = "impact"
    if m.get("repeat_attack") and not g.links(
        owner, "uses_concept", "melee_spell_attack"
    ):
        edge(
            g, owner, "uses_concept", "glossary_spell_attack", role="melee_spell_attack"
        )
    if "hit_damage" in m and not g.links(
        owner, "uses_concept", "additional_attack_dice"
    ):
        edge(g, owner, "uses_concept", "critical_damage", role="additional_attack_dice")
    if "later_cost" in m or "prior_target_dropped_to_hp" in m:
        edge(g, owner, "uses_concept", "bonus_action_limit", role="activation_limit")


def light_roles(g, o, m, meta):
    if m.get("shape") in ("Emanation", "Sphere"):
        meta["geometry_owner"] = m["shape"].lower()
    roles = {}
    for names, role, target in [
        (("bright_feet", "bright_radius_feet"), "inner_brightness", "bright_light"),
        (("additional_dim_feet", "dim_light_feet"), "outer_brightness", "dim_light"),
        (
            ("blocks_invisible_benefits",),
            "suppressed_benefits",
            "glossary_invisible_effect",
        ),
        (("later_hurl",), "attack_procedure", "glossary_spell_attack"),
        (("component_gp", "consume_gp"), "price_policy", "spell_component_material"),
    ]:
        if any(f in m for f in names):
            roles[role] = target
    if roles or "magical_darkness" in m:
        roles["observer_sense"] = "glossary_darkvision"
    for role, target in roles.items():
        if not g.links(o, "uses_concept", role):
            edge(g, o, "uses_concept", target, role=role)
