"""Compose existing operators. No actor facts or fixture names enter the compiler."""

from semantic_lifting.damage import Damage
from semantic_lifting.reviewed import canonical, digest, require
from semantic_lifting.srd_program import one


def lower(graph, key, life=None):
    r = Damage(graph, {})
    require(r.field(key, "kind") == "Spell", "not a spell")
    level = r.field(key, "level")
    require(type(level) is int and 0 <= level <= 9, "level")
    if level:
        cost = r.mechanics("spell_slot_expenditure")
        limit = r.mechanics(r.single("spell_slot_expenditure", "turn_limit"))
        require(
            cost["requires_slot_at_least_spell_level"]
            and not limit["applies_to_slotless_casts"],
            "cost scope",
        )
        price = cost["slots_spent_on_cast"]
        cap = limit["slot_spends_for_casting_per_turn"]
    else:
        price = r.mechanics("spell_cantrip_no_slot")["slots_spent"]
        require(price == 0, "cantrip")
        cap = None
    modes = r.links(key, "uses_concept", "duration_mode")
    for mode in modes:
        r.node(mode)
    spec = {
        "level": level,
        "price": price,
        "turn_limit": cap,
        "concentration": "concentration" in modes,
    }
    if life is None:
        op = r.lower(key)
        effect = r.single(key, "deals_damage")
        if op["scope"] == "simultaneous":
            require({"sphere", "creature"} <= r.links(effect, "uses_concept"), "area")
            r.node("sphere")
            r.node("creature")
            spec.update(
                target="area_members", radius=r.field(effect, "mechanics.radius_feet")
            )
        else:
            spec.update(target="single")
        require(not modes, "unsupported damage duration")
        spec.update(op=op["op"], damage=op, ability=op["ability"])
    else:
        rules = r.links(key, "has_rule")
        select = one([i for i in rules if "choice" in graph.nodes[i]], "target choice")
        require(
            r.field(select, "choice") == "caster_selects_eligible_creatures"
            and r.concept(select, "eligible_target") == "creature"
            and r.concept(select, "duration_mode") == life["maintenance"]["mode"]
            and spec["concentration"],
            "selection scope",
        )
        entry = life["entry"]
        stage = life["stages"][entry]
        require(
            entry in rules and r.concept(entry, "save_ability") == stage["ability"],
            "entry",
        )
        r.node(entry)
        spec.update(
            op="lifecycle",
            target="choose_eligible",
            radius=r.field(select, "radius_ft"),
            ability=stage["ability"],
            exceptions=stage["exceptions"],
        )
    return {"id": key, "steps": [spec], "proof": r.proof, "edges": sorted(r.edges)}


def compile_factory(graph, meta, batch, life, rev):
    routes = []
    for route in batch["decision"]["routes"]:
        row = lower(graph, route["id"])
        binding = route["steps"][0]
        spec = row["steps"][0]
        require(
            binding["scope"] == spec["damage"]["scope"]
            and binding["ability"] == spec["ability"],
            "batch mismatch",
        )
        spec["program"] = binding["damage"]
        routes.append(row)
    row = lower(graph, life["rule_id"], life["decision"]["lifecycle"])
    row["steps"][0]["program"] = life["canonical_sha256"]
    routes.append(row)
    units = {
        i: graph.evidence[i]
        for row in routes
        for ids in row["proof"].values()
        for i in ids
    }
    body = {
        "schema_version": "rules_formal_artifact_v2",
        "rule_id": "action_factory",
        "rule_version": str(meta["revision"]),
        "ruleset_id": meta["ruleset"],
        "decision": {"routes": routes, "batch": batch["canonical_sha256"]},
        "evidence": {"graph": meta, "units": units},
        "compiler": {"id": "rulesingestion.action_factory", "revision": rev},
        "review": meta["review"],
    }
    return {**body, "canonical_sha256": digest(canonical(body))}
