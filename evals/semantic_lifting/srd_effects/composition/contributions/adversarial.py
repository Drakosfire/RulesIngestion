"""Isolate the provider. Dropping a fact may never switch to a simpler outcome."""

from copy import deepcopy
from semantic_lifting.candidates import indexed
from semantic_lifting.common_program import research_terms
from semantic_lifting.common_terms import with_locations
from semantic_lifting.contributions import lower
from semantic_lifting.reviewed import Review, canonical, require
from semantic_lifting.srd_program import Slice


def exercise(graph, units, rows, roots):
    view = indexed(with_locations(graph))
    count = 0
    for key in sorted(roots):
        owners = view.links(key, "has_rule")
        for owner in sorted(owners):
            node = view.nodes[owner]
            for invalid in (
                dict(node, mechanics={}),
                dict(node, mechanics=dict(node["mechanics"], unresolved=True)),
            ):
                g = Slice({**view.nodes, owner: invalid}, view.edges, view.evidence)
                try:
                    lower(indexed(g), key, units)
                except Review:
                    count += 1
                else:
                    raise AssertionError("accepted incomplete claim " + key)
    # Repartition a real rule across three independent, co-supported owners.
    # Preserve the actual facts. Only the proof is allowed to change.
    key = "spell_protection_from_poison"
    (owner,) = view.links(key, "has_rule")
    node = view.nodes[owner]
    edges = [
        e
        for e in view.edges
        if e["subject"] != owner
        or e["predicate"] != "uses_concept"
        or e["object"] == key
    ]
    nodes = view.nodes.copy()
    groups = [
        (["conditions_ended"], "glossary_poisoned"),
        (["grant_resistance", "resistance"], "damage_resistance"),
        (["save_advantage"], "advantage"),
    ]
    for i, (fields, concept) in enumerate(groups):
        k = owner if not i else f"facet_{i}"
        nodes[k] = dict(node, id=k, mechanics={f: node["mechanics"][f] for f in fields})
        if i:
            edges.append(dict(subject=key, predicate="has_rule", object=k))
            edges.extend(
                dict(e, subject=k)
                for e in view.edges
                if e["subject"] == owner
                and (e["predicate"] == "supported_by" or e["object"] == key)
            )
        edges.extend(
            dict(e, subject=k)
            for e in view.edges
            if e["subject"] == owner and e["object"] == concept
        )
    case = indexed(Slice(nodes, list(reversed(edges)), view.evidence))
    result = research_terms(lower(case, key, units))
    expected = rows[key]["program"]
    require(
        all(canonical(v) == canonical(expected[k]) for k, v in result.items()),
        "partition changed output",
    )
    for field in ("conditions_ended", "resistance", "save_advantage"):
        changed = deepcopy(node)
        del changed["mechanics"][field]
        try:
            lower(
                indexed(
                    Slice({**view.nodes, owner: changed}, view.edges, view.evidence)
                ),
                key,
                units,
            )
        except Review:
            count += 1
        else:
            raise AssertionError("unconsumed relationship")
    return count
