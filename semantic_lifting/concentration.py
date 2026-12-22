"""Join the reviewed maintenance rule to the already pinned lifecycle routes."""

from semantic_lifting.derive import Route
from semantic_lifting.reviewed import canonical, digest, require
from semantic_lifting.srd_program import one


def formula(data):
    require(data.get("basis") == "damage_taken_before_hp_allocation", "damage basis")
    low, high, divisor = (data.get(k) for k in ("minimum_dc", "maximum_dc", "divisor"))
    require(
        all(type(n) is int and 0 < n < 2**31 for n in (low, high, divisor))
        and low <= high,
        "DC bounds",
    )
    return {"minimum": low, "maximum": high, "divisor": divisor}


def bindings(r, life):
    local = []
    for event, rule in life["stops"].items():
        if r.node(rule).get("damage_boundary") == event:
            require(event in r.field(rule, "any_of"), "unbound stop")
            local.append(("stop", event))
    for key, stage in life["stages"].items():
        event = r.node(key).get("damage_boundary")
        if event:
            require(
                any(
                    b["event"] == event and b["owner"] == "recipient"
                    for b in stage["boundaries"]
                ),
                "unbound repeat",
            )
            local.append(("repeat", event))
    kind, name = one(local, "ambiguous or missing recipient trigger")
    return {"kind": kind, "event": name}


def compile_subscription(g, meta, effects, allocation, rev):
    r = Route(g, {})
    programs = {}
    roots = []
    for effect in effects:
        life = effect["decision"]["lifecycle"]
        roots.append(life["maintenance"]["rule"])
        programs[effect["canonical_sha256"]] = bindings(r, life)
    root = one(roots, "maintenance source")
    mode = r.single(root, "defines")
    r.node(mode)
    check = r.concept(root, "damage_check")
    termination = r.single(root, "interruption_evidence")
    duration = r.concept(root, "duration_evidence")
    require(
        {check, termination, duration} <= r.links(mode, "has_rule")
        and root in r.links(duration, "uses_concept"),
        "ownership",
    )
    r.node(duration)
    require(
        r.field(root, "interrupt_subject") == r.field(check, "subject") == "holder"
        and r.field(root, "on_termination") == "release_dependents"
        and r.field(check, "on_failure") == "end_maintenance",
        "release",
    )
    policy = r.concept(check, "damage_policy")
    require(policy == allocation["rule_id"], "allocation mismatch")
    r.node(policy)
    ability = r.concept(check, "save_ability")
    r.node(ability)
    roll = r.concept(check, "resolution")
    r.node(roll)
    require(
        r.field(r.concept(check, "comparison"), "success_operator") == "gte"
        and r.field(r.concept(check, "rounding"), "rounding") == "down",
        "save semantics",
    )
    causes = r.field(termination, "mechanics.end_events")
    require(
        set(causes) == {"incapacitated", "dies"}
        and "incapacitated" in r.links(root, "uses_concept", "termination_condition"),
        "terminal causes",
    )
    require(
        r.field(
            r.concept(termination, "incapacity_evidence"), "inherited_lifetimes"
        ).get("incapacitated")
        == "source",
        "unconscious implication",
    )
    step = {
        "op": "damage_subscriptions",
        "programs": programs,
        "allocation": allocation["canonical_sha256"],
        "ability": ability,
        "resolution": roll,
        "dc": formula(r.field(check, "mechanics")),
        "interrupts": causes,
        "failure": r.field(check, "on_failure"),
    }
    units = {i: g.evidence[i] for ids in r.proof.values() for i in ids}
    body = {
        "schema_version": "rules_formal_artifact_v2",
        "rule_id": check,
        "rule_version": str(meta["revision"]),
        "ruleset_id": meta["ruleset"],
        "decision": {
            "routes": [
                {
                    "id": root,
                    "steps": [step],
                    "proof": r.proof,
                    "edges": sorted(r.edges),
                }
            ]
        },
        "evidence": {"graph": meta, "units": units},
        "compiler": {"id": "rulesingestion.subscriptions", "revision": rev},
        "review": meta["review"],
    }
    return dict(body, canonical_sha256=digest(canonical(body)))
