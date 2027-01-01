"""Author size-qualified grants alongside the existing attack relationships."""

from semantic_lifting.owned_strikes import Reader
from semantic_lifting.reviewed import Slice, require
from ..owned_strikes.overlay import enrich as strikes
from ..components.components import location


def properties(m, supplement, domain):
    known = {
        "damage",
        "fixed_damage",
        "damage_type",
        "sizes",
        "prone_sizes",
        "maximum_target_size",
        "condition",
    }
    require(set(m) <= known, "unreviewed native field")
    fields = dict(supplement)
    if "fixed_damage" in m or "damage_type" in m:
        require(
            m["fixed_damage"] == fields["damage"]["amount"]
            and m["damage_type"] == fields["damage"]["type"],
            "damage conflict",
        )
    values = [k for k in ("sizes", "prone_sizes", "maximum_target_size") if k in m]
    require(
        len(values) <= 1 and bool(values) != ("maximum" in fields), "ambiguous bound"
    )
    if not values:
        maximum = fields.pop("maximum")
    elif values[0] == "maximum_target_size":
        maximum = m[values[0]]
    else:
        sizes = m[values[0]]
        require(sizes and sizes == domain[: len(sizes)], "non-prefix size group")
        maximum = sizes[-1]
    require(maximum in domain, "unknown bound")
    return fields, maximum


def enrich(g, units, source, rules, policy, reviewed):
    index = {
        location(n["component_witnesses"][0]): k
        for k, n in g.nodes.items()
        if len(n.get("component_witnesses", ())) == 1
    }
    domain = policy["ordering"]
    descriptor = dict(property=policy["property"], values=domain)
    category = g.nodes[policy["domain"]]
    require(
        category.get("ordered_property", descriptor) == descriptor, "domain conflict"
    )
    nodes = g.nodes.copy()
    nodes[policy["domain"]] = dict(category, ordered_property=descriptor)
    g = Slice(nodes, g.edges, g.evidence)
    fields = {}
    links = {}
    for loc, row in sorted(reviewed.items()):
        key = index[loc]
        m = g.nodes[key].get("mechanics", {})
        fields[loc], maximum = properties(m, row, domain)
        terms = policy["grant"]
        require(
            m.get("condition", terms["condition"]) == terms["condition"],
            "condition conflict",
        )
        for role, name, term in [
            (
                "hit_filter",
                "domain",
                dict(maximum=maximum),
            ),
            ("hit_grant", "condition", terms),
            ("hit_definition", "definition", None),
            ("hit_movement", "cost", None),
            ("hit_opposed", "opposed", None),
            ("hit_immunity", "immunity", None),
        ]:
            target = policy[name]
            require(target in g.nodes and (key, target) not in links, "ambiguous link")
            edge = dict(
                subject=key, object=target, predicate="uses_concept", strike_role=role
            )
            if term is not None:
                edge["strike_term"] = term
            links[key, target] = edge
    current = strikes(g, units, rules, fields, source)
    edges = []
    replaced = set()
    for e in current.edges:
        pair = e["subject"], e["object"]
        if pair in links and e["predicate"] == "uses_concept":
            require(
                pair not in replaced and set(e) == {"subject", "object", "predicate"},
                "qualified link",
            )
            replaced.add(pair)
        else:
            edges.append(e)
    updated = Slice(current.nodes, edges + list(links.values()), current.evidence)
    reader = Reader(updated, units)
    for loc in sorted(reviewed):
        key = index[loc]
        updated.nodes[key]["strike_review"] = reader.proof(key)[0]
    return updated
