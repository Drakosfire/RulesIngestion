"""Read instantaneous self grants separately from HP recovery."""

from semantic_lifting.action_factory import casting_terms
from semantic_lifting.damage import Damage, pool, positive
from semantic_lifting.reviewed import require
from semantic_lifting.srd_program import Review

GRANT = "instantaneous_temporary_hp_grant"
REPLACE = "temporary_hit_points_replacement_context"


def policy(r, owner):
    resource = r.concept(owner, GRANT)
    r.node(resource)
    replacement = r.concept(owner, REPLACE)
    absorption = r.concept(resource, "absorption")
    boundary = r.concept(resource, "healing_boundary")
    expiration = r.concept(absorption, "expiration")
    for rule in (replacement, absorption, boundary, expiration):
        require(
            resource in r.links(rule, "uses_concept", "context"), "different resource"
        )
    choice = r.mechanics(replacement)
    ends = r.mechanics(expiration)
    healing = r.mechanics(boundary)
    require(
        healing.keys() == {"restored_by_healing", "counts_as_healing"},
        "unmodeled healing",
    )
    order = r.mechanics(absorption).get("damage_order")
    require(
        choice == {"choices": ["keep_old", "take_new"]}
        and ends == {"end_events": ["depletion", "finish_long_rest"]}
        and healing.get("counts_as_healing") is False
        and healing.get("restored_by_healing") is False
        and order == ["temporary_hit_points", "actual_hit_points"],
        "buffer policy",
    )
    return {**choice, **ends, "damage_order": order, **healing}


def lower(graph, key):
    r = Damage(graph, {})
    owner = r.single(key, "has_rule")
    root = r.node(key)
    spec, modes = casting_terms(r, key)
    node = r.node(owner)
    require(
        root.keys()
        <= {
            "id",
            "kind",
            "name",
            "type",
            "level",
            "casting_time",
            "duration",
            "range",
            "classes",
            "school",
            "components",
            "claim",
        }
        and not modes
        and spec["level"] > 0
        and spec["price"] == spec["turn_limit"] == 1
        and root.get("casting_time") == "Action"
        and root.get("components")
        and root.get("range") == "Self"
        and root.get("duration") == "Instantaneous"
        and node.keys() == {"id", "type", "claim", "mechanics", "recipients"}
        and node.get("recipients") == "caster",
        "self grant",
    )
    data = r.mechanics(owner)
    count, sides = pool(data)
    scale = r.concept(owner, "scale_basis")
    growth = r.mechanics(scale)
    require(
        data.keys()
        == {f"base_d{sides}", "base_slot", "extra_temporary_hp_per_slot", "flat_base"}
        and positive(data.get("base_slot")) == spec["level"]
        and growth.get("effective_level_source") == "slot_level"
        and growth.get("scope") == "this_casting",
        "grant growth",
    )
    spec.update(
        op="grant_temporary_hp",
        target=node["recipients"],
        range=root["range"],
        components=root["components"],
        casting_time=root["casting_time"],
        base=count,
        sides=sides,
        flat=positive(data["flat_base"]),
        extra_per_slot=positive(data["extra_temporary_hp_per_slot"]),
        policy=policy(r, owner),
    )
    return {"id": key, "steps": [spec], "proof": r.proof, "edges": sorted(r.edges)}


def extend(graph, found):
    result = found.copy()
    for key, (routes, holds) in found.items():
        if not any(
            graph.links(owner, "uses_concept", GRANT)
            for owner in graph.links(key, "has_rule")
        ):
            continue
        require(not routes, "competing grant")
        try:
            result[key] = ({"temporary": lower(graph, key)}, holds)
        except Review as exc:
            result[key] = (routes, {**holds, "temporary": str(exc)})
    return result
