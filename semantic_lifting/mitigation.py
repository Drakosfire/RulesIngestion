"""Follow reviewed relationships from a shared amount to HP allocation."""

from semantic_lifting.derive import Route
from semantic_lifting.reviewed import canonical, digest, require
from semantic_lifting.srd_program import one


def positive(n):
    require(type(n) is int and n > 0, "invalid factor")
    return n


def compile_policy(graph, meta, actions, revision):
    r = Route(graph, {})
    amounts = []
    for action in actions:
        r.node(action)
        effect = r.single(action, "deals_damage")
        r.node(effect)
        require(effect in r.links(action, "has_rule"), "ownership")
        amounts.append(r.concept(effect, "amount"))
    roll = one(amounts, "inconsistent damage roots")
    order = r.concept(roll, "mitigation")

    def mechanics(key):
        fields = r.field(key, "mechanics")
        require(isinstance(fields, dict), "mechanics")
        return fields

    def rule(role):
        return mechanics(r.concept(order, role))

    stages = mechanics(order).get("stages")
    require(
        isinstance(stages, list)
        and sorted(stages) == ["adjustments", "resistance", "vulnerability"],
        "stage coverage",
    )
    resist = rule("resistance")
    require(resist.get("rounding") == "down", "rounding")
    cap = positive(rule("stacking").get("max_each_category_per_damage_type"))
    immune = rule("immunity").get("damage_taken")
    minimum = mechanics(roll).get("minimum_damage")
    require(
        type(immune) is int and type(minimum) is int and immune == minimum == 0,
        "damage bounds",
    )
    allocation = r.concept(order, "allocation")
    require(mechanics(allocation).get("change") == "subtract", "HP operation")
    bounds = mechanics(r.concept(allocation, "bounds"))
    require(bounds == {"lower": 0, "upper": "maximum_hp"}, "HP bounds")
    require(
        mechanics(r.concept(allocation, "remainder")).get("damage_basis")
        == "remainder_after_drop",
        "excess",
    )
    buffer = mechanics(r.concept(allocation, "damage_allocation_context"))
    require(
        buffer.get("damage_order") == ["temporary_hit_points", "actual_hit_points"],
        "allocation",
    )
    holds = buffer.get("adjudication_at_zero")
    require(
        isinstance(holds, dict)
        and set(holds)
        == {"fully_absorbed_damage_trigger", "lethal_threshold_damage_basis"}
        and all(isinstance(v, list) and len(v) > 1 for v in holds.values()),
        "missing alternatives",
    )
    step = {
        "op": "allocate_damage",
        "stages": stages,
        "divisor": positive(resist.get("divisor")),
        "multiplier": positive(rule("vulnerability").get("multiplier")),
        "cap": cap,
        "immune": immune,
        "minimum": minimum,
        "bounds": bounds,
        "order": buffer["damage_order"],
        "holds": holds,
    }
    units = {i: graph.evidence[i] for ids in r.proof.values() for i in ids}
    body = {
        "schema_version": "rules_formal_artifact_v2",
        "rule_id": order,
        "rule_version": str(meta["revision"]),
        "ruleset_id": meta["ruleset"],
        "decision": {
            "routes": [
                {
                    "id": order,
                    "steps": [step],
                    "proof": r.proof,
                    "edges": sorted(r.edges),
                }
            ]
        },
        "evidence": {"graph": meta, "units": units},
        "compiler": {"id": "rulesingestion.allocation", "revision": revision},
        "review": meta["review"],
    }
    return dict(body, canonical_sha256=digest(canonical(body)))
