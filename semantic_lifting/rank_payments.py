"""Compile permission to spend across distinct schedules, never a balance."""

from .common_program import SCHEMA
from .progression import compile_ranks
from .rank_accounts import compile_accounts
from .rank_collections import proof
from .reviewed import canonical, digest, require


def derive(g, units, pools):
    candidates = [
        k for k, n in g.nodes.items() if "cross_cast_pairs" in n.get("mechanics", {})
    ]
    relations = [e for e in g.edges if e["predicate"] == "payment_endpoint"]
    require(len(candidates) == 1 and len(relations) == 2, "exchange coverage")
    rule = candidates[0]
    terms = g.nodes[rule]["mechanics"]
    require(
        terms.get("requires_prepared_spell") is True
        and terms.get("requires_appropriate_slot_level") is True,
        "exchange prerequisites",
    )
    keys = {rule}
    groups = {}
    owners = set()
    for edge in relations:
        require(
            edge.keys() == {"subject", "predicate", "object", "feature", "basis"}
            and edge["subject"] == rule,
            "endpoint fields",
        )
        label, target, basis = edge["feature"], edge["object"], edge["basis"]
        require(
            isinstance(label, str)
            and label.strip()
            and label not in groups
            and target in g.links(rule, "uses_concept")
            and rule in g.links(basis, "uses_concept")
            and basis in g.nodes
            and target in g.nodes,
            "endpoint binding",
        )
        keys.update((target, basis))
        for k in [rule, target]:
            require(
                any(label in units.get(r, "") for r in g.links(k, "supported_by")),
                "unwitnessed feature label",
            )
        bindings = [
            e["subject"]
            for e in g.edges
            if e["predicate"] == "pool_independent" and e["object"] == basis
        ]
        if bindings:
            require(
                len(bindings) == 1
                and bindings[0] in pools["independent"]
                and target in g.links(basis, "uses_concept")
                and basis in g.links(target, "uses_concept"),
                "independent feature",
            )
            members = bindings
        else:
            cost = g.nodes[basis].get("mechanics", {})
            require(
                cost.get("requires_slot_at_least_spell_level") is True
                and type(cost.get("slots_spent_on_cast")) is int
                and cost["slots_spent_on_cast"] == 1
                and g.links(basis, "uses_concept") & g.links(target, "uses_concept"),
                "shared expenditure",
            )
            members = sorted(pools["sources"])
        require(members and owners.isdisjoint(members), "overlap")
        owners.update(members)
        groups[label] = dict(owners=members, independent=bool(bindings))
    required = terms.get("required_features")
    require(
        type(required) is list
        and len(required) == len(groups)
        and all(isinstance(k, str) for k in required)
        and set(required) == groups.keys()
        and owners == pools["sources"].keys() | pools["independent"].keys(),
        "feature coverage",
    )
    pairs = terms.get("cross_cast_pairs")
    require(
        type(pairs) is list
        and pairs
        and all(
            type(pair) is list
            and len(pair) == 2
            and pair[0] != pair[1]
            and all(isinstance(k, str) and k in groups for k in pair)
            for pair in pairs
        )
        and len({tuple(pair) for pair in pairs}) == len(pairs),
        "payment directions",
    )
    # Gold stores [funding feature, prepared option feature]. Never infer a reverse link.
    return dict(
        groups=groups, routes=[dict(payer=p, source=s) for p, s in sorted(pairs)]
    ), keys


def compile_payments(g, units):
    ranks = compile_ranks(g)
    accounts = compile_accounts(g)
    terms, keys = derive(g, units, ranks["ports"]["progression"]["pools"])
    port = dict(accounts=digest(canonical(accounts)), **terms)
    return dict(
        schema=SCHEMA,
        held=[],
        proof=digest(canonical([proof(g, keys), port])),
        ports=dict(ranked_payments=port),
    )
