"""Bind sensory channels, recognition, control and reporting to separate owners."""

from semantic_lifting.reviewed import require
from semantic_lifting.disclosure import strings, count
from semantic_lifting.interaction import extent
from semantic_lifting.subscriptions import take


def applies(m):
    return bool(
        {
            "alter_appearance",
            "alter_terrain_appearance",
            "discerned_appearance",
            "visual_illusion",
            "multisensory_illusion",
            "mask_creature_type",
        }
        & m.keys()
    )


def reporting(root, p, m):
    require(
        root["range"] == "Touch"
        and take(m, "requires_touch") is True
        and take(m, "normal_hours") * 600 == p["duration"]["rounds"],
        "touch and duration",
    )
    require(
        take(m, "scope") == "magical_aura_detection"
        and take(m, "mask_scope") == "spells_and_magical_effects",
        "scope",
    )
    for field in (
        "mask_creature_type",
        "requires_different_type",
        "object_must_not_be_worn_or_carried",
        "creature_requires_willing",
    ):
        require(take(m, field) is True, "eligibility")
    require(take(m, "persistent_duration") == "until_dispelled", "renewal")
    choices = strings(take(m, "choices"))
    flags = take(m, "required_status_by_choice")
    require(
        set(choices)
        == {"appears_magical", "appears_nonmagical", "appears_chosen_school"}
        and flags
        == dict(appears_magical="nonmagical_object", appears_nonmagical="magic_item"),
        "aura options",
    )
    return dict(
        report=dict(
            choices=choices,
            eligibility=flags,
            renew=count(take(m, "daily_same_target_casts_for_persistence")),
        )
    )


def discovery(r, m, fields):
    action = take(m, "examine_action", "discern_action", "action")
    check = (
        take(m, "check", "discern_check")
        if "check" in m or "discern_check" in m
        else take(m, "ability") + " (" + take(m, "skill") + ")"
    )
    owner = fields.get(
        "examine_action", fields.get("discern_action", fields.get("action"))
    )
    concepts = r.links(owner, "uses_concept")
    for concept in ("skill_investigation", "action_study"):
        require(concept in concepts, "unbound recognition")
        r.node(concept)
    r.node("spell_save_dc")
    require(
        action == "Study"
        and check == "Intelligence (Investigation)"
        and take(m, "dc_source") == "spell_save_dc",
        "examination",
    )
    return dict(action=action, check=check)


def project(r, p, root, m, fields):
    if "mask_creature_type" in m:
        return reporting(root, p, m)
    rule = dict(
        range=extent(root),
        study=discovery(r, m, fields),
        focus=p["duration"]["concentration"],
    )
    if "alter_appearance" in m:
        require(
            take(m, "alter_appearance") is True
            and root["range"] == "Self"
            and take(m, "same_limbs") is True
            and take(m, "includes_belongings") is True
            and take(m, "physical_inspection_exposes_mismatch") is True,
            "actor overlay",
        )
        rule.update(
            subject="self",
            channels=["sight"],
            height=count(take(m, "height_change_feet")),
            discovered="aware",
            contact="mismatch",
        )
    elif "alter_terrain_appearance" in m:
        require(
            take(m, "alter_terrain_appearance") is True
            and take(m, "range_feet") == rule["range"]
            and take(m, "obvious_touch_reveals") is True,
            "terrain",
        )
        rule.update(
            subject="terrain",
            channels=strings(take(m, "altered_senses")),
            unchanged=strings(take(m, "unchanged")),
            fixed=count(take(m, "cube_side_feet")),
            discovered=take(m, "discerned_view"),
            contact="obvious",
        )
    else:
        require(take(m, "physical_interaction_reveals") is True, "contact discovery")
        rule.update(
            subject="projection",
            contact="passes",
            side=count(take(m, "maximum_side_feet")),
        )
        if "modes" in m:
            require(
                take(m, "limits_to_object_image") is True
                and take(m, "other_sensory_effects") is False
                and take(m, "create_sound") is True
                and take(m, "ends_on_recast") is True,
                "exclusive channels",
            )
            rule.update(
                modes=strings(take(m, "modes")),
                patterns=strings(take(m, "sound_patterns")),
                volume=take(m, "volume"),
                depictions=["object"],
                recast=True,
                discovered=take(m, "discerned_appearance"),
            )
        else:
            require(take(m, "alter_during_movement") is True, "motion")
            rule.update(
                channels=strings(take(m, "channels")),
                depictions=strings(take(m, "depictions")),
                move=take(m, "move_action"),
                discovered=take(m, "discerned_image"),
            )
            if "multisensory_illusion" in m:
                require(
                    take(m, "multisensory_illusion") is True
                    and take(m, "can_damage") is False
                    and take(m, "can_cause_conditions") is False,
                    "inert depiction",
                )
                require(
                    take(m, "requires_concentration") == p["concentration"]
                    and take(m, "maximum_minutes") * 10 == p["duration"]["rounds"]
                    and take(m, "range_feet") == rule["range"],
                    "self-consistent duration",
                )
                require(
                    take(m, "upcast_concentration") is False
                    and take(m, "duration") == "until_dispelled"
                    and take(m, "visible_placement") is True
                    and take(m, "needs_caster_within_range") is True
                    and take(m, "needs_destination_within_range") is True,
                    "movement or lifetime",
                )
                rule.update(
                    permanent_at=count(take(m, "threshold_slot")),
                    visible=True,
                    nearby=True,
                    other_discovered=take(m, "discerned_other_senses"),
                )
            else:
                require(
                    take(m, "visual_illusion") is True
                    and rule["channels"] == ["sight"],
                    "visible channel",
                )
    return dict(appearance=rule)
