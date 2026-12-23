"""An offline target ceiling. No action, target permission or payment."""

from semantic_lifting.derive import Route
from semantic_lifting.reviewed import require

FIELDS = ("base_targets", "base_slot", "extra_targets_per_slot")


def ceiling(profile, slot):
    base = profile["base_slot"]
    require(type(slot) is int and base <= slot <= 9, "illegal slot")
    return profile["base_targets"] + (slot - base) * profile["extra_targets_per_slot"]


def project(graph, key):
    route = Route(graph, {})
    require(route.node(key).get("kind") == "Spell", "not a spell")
    level = route.field(key, "level")
    require(type(level) is int and 1 <= level <= 9, "not leveled")
    rules = route.links(key, "has_rule")
    facts = {}
    policy = "spell_higher_slot_level"
    links = []
    for owner in sorted({key, *rules}):
        fields = route.node(owner).get("mechanics", {})
        require(isinstance(fields, dict), "untyped mechanics")
        if policy in graph.links(owner, "uses_concept"):
            links.append(owner)
        for field in FIELDS:
            if field in fields:
                require(field not in facts, "multiple providers for " + field)
                value = route.field(owner, "mechanics." + field)
                require(type(value) is int and value > 0, "invalid " + field)
                facts[field] = value
    for field in reversed(FIELDS):
        require(field in facts, "missing " + field)
    require(facts["base_slot"] == level, "level mismatch")
    require(links, "missing slot policy")
    for rule in rules:
        parents = {
            e["subject"]
            for e in graph.edges
            if e["predicate"] == "has_rule" and e["object"] == rule
        }
        require(parents == {key}, "ambiguous rule owner")
    require(
        route.field(policy, "mechanics.effective_level_source") == "slot_level"
        and route.field(policy, "mechanics.scope") == "this_casting",
        "wrong slot policy",
    )
    return {
        **facts,
        "policy_links": links,
        "proof": route.proof,
        "fields": route.values,
    }
