"""Scoring-side structural interventions. No changes to the archived graph."""

from copy import deepcopy

from semantic_lifting.derive import derive
from semantic_lifting.reviewed import canonical, digest, require
from semantic_lifting.srd_program import Slice


def variants(g, meta, compiler, baseline):
    action = baseline["rule_id"]
    shuffled = Slice(
        dict(reversed(list(g.nodes.items()))), list(reversed(g.edges)), g.evidence
    )
    require(derive(shuffled, meta, action, compiler) == baseline, "order dependence")
    for case in (
        "missing",
        "conflict",
        "unbound",
        "formula",
        "terms",
        "redirect",
        "renamed",
        "tier",
        "cycle",
    ):
        graph = Slice(dict(g.nodes), list(g.edges), g.evidence)

        def edit(key, graph=graph):
            graph.nodes[key] = deepcopy(graph.nodes[key])
            return graph.nodes[key]

        def replace(subject, predicate, target, graph=graph):
            graph.edges = [
                dict(e, object=target)
                if (e["subject"], e["predicate"]) == (subject, predicate)
                else e
                for e in graph.edges
            ]

        if case == "missing":
            graph.edges = [
                e
                for e in graph.edges
                if (e["subject"], e["predicate"])
                != ("wizard_prepare", "ability_provider")
            ]
        elif case == "conflict":
            graph.edges.append(
                {
                    "subject": "initiate_spell",
                    "predicate": "selection_pool",
                    "object": "wizard_cantrip_list",
                }
            )
        elif case == "unbound":
            graph.edges = [
                e
                for e in graph.edges
                if (e["subject"], e.get("role")) != ("initial_save", "save_ability")
            ]
        elif case == "formula":
            edit("spell_save_dc")["mechanics"]["base"] += 1
        elif case == "terms":
            edit("spell_save_dc")["mechanics"]["adds"].remove("proficiency_bonus")
        elif case == "redirect":
            key = "alternative"
            graph.nodes[key] = dict(
                graph.nodes["wizard_ability"], id=key, ability="WIS"
            )
            graph.edges.extend(
                [
                    dict(e, subject=key)
                    for e in g.edges
                    if e["subject"] == "wizard_ability"
                ]
            )
            replace("wizard_prepare", "ability_provider", key)
        elif case == "renamed":
            old = graph.nodes[action]["name"]
            edit(action)["name"] = "Nightfall"
            for row in edit("wizard_list")["rows"]:
                if row[0] == old:
                    row[0] = "Nightfall"
        elif case == "tier":
            edit("wizard_level_one")["slot_tier"] = 0
        elif case == "cycle":
            replace("starting_book", "selection_pool", "wizard_prepare")
        rev = digest(canonical([graph.nodes, graph.edges]))
        yield (
            case,
            derive(
                graph,
                dict(
                    meta,
                    successor=rev,
                    review={
                        "disposition": "approved",
                        "scope": "synthetic only",
                        "case": case,
                    },
                ),
                action,
                compiler,
            ),
        )
