"""Bind the reviewed choice semantics once across all source tracks."""

from semantic_lifting.reviewed import require, digest, canonical
from semantic_lifting.srd_program import one


def attach(g):
    root = one([k for k, n in g.nodes.items() if "rank_policy" in n], "root")
    scope = g.nodes[root]["rank_policy"]
    require("branches" not in scope, "duplicate branch policy")
    scope["branches"] = True
    upgraded = []
    for table, node in sorted(g.nodes.items()):
        if "feature_index" not in node:
            continue
        ix = node["feature_index"]
        job, branch = ix["job"], ix["branch"]
        # The branch can refer to its own features as well. Require a class-owned rule.
        linked = g.links(branch, "uses_concept")
        rule = one(
            [
                e["subject"]
                for e in g.edges
                if e["predicate"] == "feature_evidence_for"
                and e["object"] == job
                and e["subject"] in linked
                and job in g.links(e["subject"], "uses_concept")
            ],
            "choice owner",
        )
        detail = g.nodes[rule]
        terms = dict(
            choice_count=1,
            feature_level_source=job + "_level",
            grant_features_at_or_below_level=True,
        )
        if "mechanics" not in detail:
            upgraded.append(rule)
            detail["mechanics"] = terms
        require(
            canonical(detail["mechanics"]) == canonical(terms),
            "conflicting instruction",
        )
        g.edges.append(
            dict(
                subject=job,
                object=branch,
                predicate="branch_choice",
                rule=rule,
                table=table,
                witness=digest(canonical([job, branch, rule, detail, ix])),
            )
        )
    require(len(upgraded) == 7, "role drift")
    return root, upgraded
