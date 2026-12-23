"""Bind existing save programs to the shared composition and selection operators."""

from semantic_lifting.damage import Damage
from semantic_lifting.reviewed import canonical, digest, require


def compile_batch(g, meta, programs, rolls, rev):
    routes = []
    units = {}
    for program in sorted(programs, key=lambda p: p["rule_id"]):
        action = program["rule_id"]
        reader = Damage(g, {})
        step = reader.lower(action)
        require(
            canonical([step]) == canonical(program["decision"]["routes"][0]["steps"])
            and step["resolution"] == rolls["rule_id"]
            and program["ruleset_id"] == meta["ruleset"] == rolls["ruleset_id"],
            "incompatible save program",
        )
        units.update({i: g.evidence[i] for ids in reader.proof.values() for i in ids})
        routes.append(
            {
                "id": action,
                "steps": [
                    {
                        "op": "compose_cast",
                        **(
                            {"type_save": step["type_save"]}
                            if "type_save" in step
                            else {}
                        ),
                        "scope": step["scope"],
                        "ability": step["ability"],
                        "damage": program["canonical_sha256"],
                        "composition": rolls["canonical_sha256"],
                    }
                ],
                "edges": sorted(reader.edges),
                "proof": reader.proof,
            }
        )
    require(len({r["id"] for r in routes}) == len(routes) > 0, "duplicate action")
    body = {
        "schema_version": "rules_formal_artifact_v2",
        "rule_id": rolls["rule_id"],
        "rule_version": str(meta["revision"]),
        "ruleset_id": meta["ruleset"],
        "decision": {"routes": routes},
        "evidence": {"graph": meta, "units": units},
        "compiler": {"id": "rulesingestion.multitarget", "revision": rev},
        "review": meta["review"],
    }
    return {**body, "canonical_sha256": digest(canonical(body))}
