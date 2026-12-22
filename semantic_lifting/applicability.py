"""Evidence-bound selectors. No roster, fixture answers or spell-name dispatch."""

from semantic_lifting.derive import Route
from semantic_lifting.reviewed import canonical, digest, require


def compile_selectors(graph, meta, sub, allocation, damage, life, rev):
    r = Route(graph, {})
    root = sub["decision"]["routes"][0]["id"]
    check = r.concept(root, "damage_check")
    policy = r.concept(check, "damage_policy")
    termination = r.single(root, "interruption_evidence")
    mode = r.single(root, "defines")
    require(
        check == sub["rule_id"] and policy == allocation["rule_id"], "policy ownership"
    )
    require(
        r.field(termination, "mechanics.end_events")
        == sub["decision"]["routes"][0]["steps"][0]["interrupts"],
        "termination",
    )
    entry = r.concept(policy, "statblock_interactions")
    require(
        r.field(entry, "selector") == "damage_types"
        and r.field(entry, "recipient") == "self",
        "entry scope",
    )
    routes = []

    def emit(rule, source, kind, tests, **options):
        r.node(rule)
        routes.append(
            {"rule": rule, "source": source, "kind": kind, "tests": tests, **options}
        )

    for kind in ("resistance", "immunity", "vulnerability"):
        rule = r.concept(policy, kind)
        emit(
            rule,
            "entry",
            kind,
            [["eq", "kind", kind], ["in", "damage_type", "@types"]],
            provider=entry,
        )
        for grant in sorted(r.links(rule, "uses_concept", "active_grant")):
            action = r.concept(grant, "grant_source")
            require(
                grant in r.links(action, "has_rule")
                and rule == r.concept(grant, "one_chosen_damage_type"),
                "grant ownership",
            )
            require(
                r.field(grant, "recipient") == "target"
                and r.field(grant, "lifetime") == "active_effect",
                "grant lifetime",
            )
            require(mode in r.links(action, "uses_concept"), "duration")
            r.node(action)
            choices = r.field(grant, "eligible_types")
            require(
                isinstance(choices, list)
                and choices
                and all(isinstance(c, str) and c for c in choices)
                and len(set(choices)) == len(choices),
                "choices",
            )
            emit(
                grant,
                "effect",
                kind,
                [
                    ["eq", "action", action],
                    ["in", "actor", "@targets"],
                    ["in", "choice", choices],
                    ["eq", "damage_type", "@choice"],
                ],
                provider=rule,
            )
    require(any(item["source"] == "effect" for item in routes), "no active grant")
    exceptions = {
        e["subject"]
        for e in graph.edges
        if e["predicate"] == "exception_to" and e["object"] == check
    }
    require(exceptions, "no exceptions")
    for rule in sorted(exceptions):
        action = r.concept(rule, "protected_action")
        require(
            check == r.single(rule, "exception_to")
            and r.field(rule, "recipient") == "holder",
            "exception scope",
        )
        require(
            action == r.field(rule, "mechanics.spell")
            and mode in r.links(action, "uses_concept"),
            "maintenance",
        )
        r.node(action)
        cause = r.field(rule, "mechanics.prevents_break_from")
        require(
            cause == "damage"
            and cause not in r.field(termination, "mechanics.end_events"),
            "exception cause",
        )
        emit(
            rule,
            "feature",
            "prevent_break",
            [
                ["eq", "cause", cause],
                ["eq", "action", action],
                ["in", "feature", "@features"],
            ],
            provider=check,
        )
    action = damage["rule_id"]
    effect = r.single(action, "deals_damage")
    require(
        effect in r.links(action, "has_rule")
        and r.field(effect, "mechanics.type")
        == damage["decision"]["routes"][0]["steps"][0]["damage_type"],
        "amount",
    )
    for node in (action, root, check, mode, policy):
        r.node(node)
    pins = {
        key: art["canonical_sha256"]
        for key, art in (
            ("subscription", sub),
            ("allocation", allocation),
            ("damage", damage),
            ("life", life),
        )
    }
    step = {
        "op": "select_sources",
        "selectors": routes,
        "pins": pins,
        "termination": termination,
    }
    units = {i: graph.evidence[i] for ids in r.proof.values() for i in ids}
    body = {
        "schema_version": "rules_formal_artifact_v2",
        "rule_id": policy,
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
        "compiler": {"id": "rulesingestion.applicability", "revision": rev},
        "review": meta["review"],
    }
    return dict(body, canonical_sha256=digest(canonical(body)))
