"""Independent grant clauses. Refuse any unbound source field or extra role."""

from semantic_lifting import target_scaling
from semantic_lifting.reviewed import require

EVENTS = frozenset(("attack_roll", "deals_damage", "casts_spell"))


def clauses(r, root, owner, roles, attrs):
    require(
        {"recipient", "maintains"} <= roles.keys() and "condition" in attrs,
        "grant roles",
    )
    require(r.g.nodes[root]["range"] == "Touch", "grant reach")
    parents = [
        e["subject"]
        for e in r.g.edges
        if e["predicate"] == "has_rule" and e["object"] == owner
    ]
    require(parents == [root], "ambiguous grant owner")
    links = [
        e
        for e in r.g.edges
        if e["subject"] == owner
        and e.get("role") == "target_condition"
        and e["predicate"] == "uses_concept"
    ]
    require(
        len(links) == 1 and set(links[0]) == {"subject", "predicate", "object", "role"},
        "condition dependency",
    )
    fields = set(attrs) - {"condition"}
    bindings = set(roles) - {"maintains", "recipient"}
    result = {}
    if "ends" in fields:
        require(attrs["ends"] == "spell_end", "unknown release")
        fields.remove("ends")
    else:
        require(roles.get("lifetime") == "spell_end", "missing lifetime")
        bindings.remove("lifetime")
    if "release" in bindings or "end_events" in fields:
        events = attrs.get("end_events")
        require(
            isinstance(events, list)
            and events
            and all(isinstance(k, str) and k in EVENTS for k in events)
            and len(set(events)) == len(events),
            "release events",
        )
        binding = roles.get("release")
        require(
            binding == dict(timing="after", scope="cast", triggers=sorted(events)),
            "release binding",
        )
        result["release"] = dict(
            scope=binding["scope"], timing=binding["timing"], events=sorted(events)
        )
        bindings.remove("release")
        fields.remove("end_events")
    if "capacity" in bindings or fields.intersection(target_scaling.FIELDS):
        require(
            roles.get("capacity") == "slot" and set(target_scaling.FIELDS) <= fields,
            "capacity binding",
        )
        scale = target_scaling.project(r.g, root)
        require(scale["policy_links"] == [owner], "growth dependency")
        r.proof.update(scale["proof"])
        result["capacity"] = {k: scale[k] for k in target_scaling.FIELDS}
        bindings.remove("capacity")
        fields.difference_update(target_scaling.FIELDS)
    require(not fields and not bindings, "unconsumed grant obligations")
    return result
