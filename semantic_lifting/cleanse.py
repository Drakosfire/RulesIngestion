"""Read condition membership from its owning role, with optional flat recovery."""

from semantic_lifting.action_factory import casting_terms
from semantic_lifting.damage import Damage, positive
from semantic_lifting.reviewed import require


def lower(graph, key):
    r = Damage(graph, {})
    owner = r.single(key, "ends_conditions")
    spec, modes = casting_terms(r, key)
    root = r.node(key)
    rule = r.node(owner)
    data = r.mechanics(owner)
    require(
        r.links(key, "has_rule") == {owner}
        and not modes
        and root.get("duration") == "Instantaneous"
        and root.get("casting_time") in ("Action", "Bonus Action")
        and root.get("components")
        and root.keys()
        <= {
            "id",
            "type",
            "kind",
            "claim",
            "level",
            "classes",
            "school",
            "components",
            "casting_time",
            "range",
            "name",
            "duration",
        }
        and spec["level"] > 0
        and spec["turn_limit"] == spec["price"] == 1
        and rule.keys()
        == {
            "id",
            "type",
            "claim",
            "mechanics",
            "recipients",
            "requires_visibility",
            "requires_touch",
        }
        and rule["recipients"] == "one"
        and r.concept(owner, "recipient") == "creature",
        "condition removal ownership",
    )
    r.node("creature")
    all_ids = r.links(owner, "uses_concept", "ends_condition")
    one_ids = r.links(owner, "uses_concept", "choose_one_condition_to_end")
    require(bool(all_ids) != bool(one_ids), "removal mode")
    labels = [r.field(i, "label") for i in all_ids | one_ids]
    declared = data.get("conditions_ended" if all_ids else "removable")
    require(
        isinstance(declared, list)
        and all(isinstance(x, str) and x.strip() == x and x for x in labels + declared)
        and len({x.casefold() for x in labels}) == len(labels)
        and sorted(declared) == sorted(labels),
        "condition identity",
    )
    fields = {"conditions_ended"} if all_ids else {"removable", "maximum_removed"}
    if one_ids:
        require(positive(data.get("maximum_removed")) == 1, "choice")
    if rule["requires_touch"] is True:
        require(
            root.get("range") == "Touch" and rule["requires_visibility"] is False,
            "touch",
        )
    else:
        fields.add("range_feet")
        require(
            rule["requires_touch"] is False
            and rule["requires_visibility"] is True
            and root.get("range") == f"{positive(data.get('range_feet'))} feet",
            "visibility",
        )
    recovery = r.links(key, "restores_hit_points")
    if recovery:
        fields.update(("base_healing", "base_slot", "extra_healing_per_slot"))
        require(
            recovery == {owner} and positive(data.get("base_slot")) == spec["level"],
            "flat recovery owner",
        )
        scale = r.mechanics(r.concept(owner, "scale_basis"))
        cap = r.mechanics(r.concept(owner, "healing_cap_context"))
        temp = r.mechanics(r.concept(owner, "temporary"))
        require(
            scale.get("effective_level_source") == "slot_level"
            and scale.get("scope") == "this_casting"
            and cap == {"cap": "maximum_hp", "excess": "lost"}
            and temp.get("restored_by_healing") is False
            and temp.get("counts_as_healing") is False,
            "recovery policy",
        )
        spec.update(
            flat=positive(data.get("base_healing")),
            increment=positive(data.get("extra_healing_per_slot")),
            policy=cap,
            restore_temporary=False,
        )
    require(data.keys() == fields, "unknown removal consequence")
    spec.update(
        op="end_conditions",
        target="single",
        casting_time=root["casting_time"],
        components=root["components"],
        range=root["range"],
        visible=rule["requires_visibility"],
        removal={"mode": "one" if one_ids else "all", "names": sorted(labels)},
    )
    return {"id": key, "steps": [spec], "proof": r.proof, "edges": sorted(r.edges)}
