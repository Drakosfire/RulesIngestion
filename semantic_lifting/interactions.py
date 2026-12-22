"""Lower saving throw roles from reviewed Gold Graph sources."""

import re

from semantic_lifting.derive import Route
from semantic_lifting.reviewed import canonical, digest, require


def compile_interactions(graph, meta, selectors, damage, sub, rev):
    r = Route(graph, {})

    def step(art):
        return art["decision"]["routes"][0]["steps"][0]

    pins = step(selectors)["pins"]
    require(
        all(
            pins[k] == a["canonical_sha256"]
            for k, a in [("damage", damage), ("subscription", sub)]
        ),
        "parents",
    )
    root = step(damage)["resolution"]
    require(root == step(sub)["resolution"] == "saving_throw", "save family")
    r.node(root)
    roll = r.concept(root, "roll")
    modifiers = r.single(roll, "precedes")
    r.node(modifiers)
    compare = r.single(modifiers, "precedes")
    overlap = r.concept(root, "competing_effects")
    ranking = r.field(overlap, "mechanics")
    require(
        ranking
        == {
            "distinct_spell_effects_add": True,
            "incomparable_potency": "unresolved",
            "same_spell_combines": False,
            "same_spell_priority": ["potency", "recency"],
        }
        and r.field(overlap, "window") == "start_inclusive_end_exclusive",
        "overlap contract",
    )
    tie = r.field(r.concept(overlap, "simultaneous"), "mechanics.decision_owner_fact")
    require(
        r.field(r.concept(root, "precedence"), "scope_policy") == "local"
        and r.field(r.concept(roll, "stack"), "aggregation") == "presence",
        "scope",
    )
    modes = r.field(roll, "mechanics.roll_modes")
    keep = r.field(roll, "keep")
    opposed = r.field(r.concept(roll, "cancellation"), "mechanics.opposed_mode")
    require(
        opposed == "normal"
        and set(modes) == set(keep) == {"normal", "advantage", "disadvantage"}
        and r.field(compare, "success_operator") == "gte",
        "roll protocol",
    )
    contributions = []
    for role in (
        "bonus_die",
        "penalty_die",
        "save_mode",
        "save_offset",
        "impaired",
        "forced_failure",
    ):
        rule = r.concept(compare if role == "forced_failure" else modifiers, role)
        abilities = []
        if role in ("impaired", "forced_failure"):
            source = r.concept(rule, "condition_source")
            kind = "condition"
            key = (
                "disadvantage_saves"
                if role == "impaired"
                else "automatic_fail_abilities"
            )
            abilities = [a.lower() for a in r.field(rule, "mechanics." + key)]
            op = "disadvantage" if role == "impaired" else "fail"
            value = 0
        else:
            owners = {
                e["subject"]
                for e in graph.edges
                if e["predicate"] == "has_rule" and e["object"] == rule
            }
            require(len(owners) == 1, "ownership")
            source = owners.pop()
            require(rule in r.links(source, "has_rule"), "membership")
            kind = "effect"
            if role in ("bonus_die", "penalty_die"):
                bonus = role == "bonus_die"
                require(
                    root
                    in r.field(
                        rule, "mechanics." + ("roll_kinds" if bonus else "roll_types")
                    ),
                    "save scope",
                )
                die = r.field(rule, "mechanics." + ("adds" if bonus else "subtract"))
                require(re.fullmatch("1d[1-9][0-9]*", die), "single die")
                op = "die"
                value = int(die[2:]) * (1 if bonus else -1)
            else:
                ability = r.field(rule, "save_ability")
                abilities = [ability]
                item = r.field(rule, "mechanics." + ability + "_save_modifier")
                op, value = (
                    (item.lower(), 0) if role == "save_mode" else ("offset", item)
                )
                require(
                    op in ("advantage", "disadvantage", "offset")
                    and type(value) is int,
                    "modifier",
                )
        r.node(source)
        contributions.append(
            {
                "source": source,
                "kind": kind,
                "rule": rule,
                "abilities": abilities,
                "op": op,
                "value": value,
            }
        )
    plan = {
        "op": "compose_saves",
        "selectors": selectors["canonical_sha256"],
        "ranking": ranking,
        "authority": tie,
        "modes": modes,
        "keep": keep,
        "opposed": opposed,
        "ability": step(damage)["ability"],
        "contributions": contributions,
    }
    units = {i: graph.evidence[i] for ids in r.proof.values() for i in ids}
    body = {
        "schema_version": "rules_formal_artifact_v2",
        "rule_id": root,
        "rule_version": str(meta["revision"]),
        "ruleset_id": meta["ruleset"],
        "decision": {
            "routes": [
                {
                    "id": root,
                    "steps": [plan],
                    "proof": r.proof,
                    "edges": sorted(r.edges),
                }
            ]
        },
        "evidence": {"graph": meta, "units": units},
        "compiler": {"id": "rulesingestion.interactions", "revision": rev},
        "review": meta["review"],
    }
    return dict(body, canonical_sha256=digest(canonical(body)))
