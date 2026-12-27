"""Qualify native claims in place. Keep missing owners and unknown fields visible."""

from semantic_lifting.reviewed import require
from ..area_composition.transfer.graph import edge


def bind(g, key, family):
    owners = g.links(key, "has_rule")
    if not owners:
        return
    for owner in sorted(owners):
        node = g.nodes[owner]
        fields = node.get("mechanics", {})
        meta = node.setdefault("semantics", {})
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
