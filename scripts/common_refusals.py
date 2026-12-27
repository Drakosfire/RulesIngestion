"""Preserve failed-graph and consumer controls from the three retired studies."""

import json
from copy import deepcopy
from scripts import action_link_cases as cases, linked_cases as oracle
from semantic_lifting.action_links import lower as attack
from semantic_lifting.compose import lower
from semantic_lifting.common_terms import with_locations
from semantic_lifting.candidates import indexed
from semantic_lifting.reviewed import require, Review
from semantic_lifting.srd_program import Slice

KEY = "spell_blindness_deafness"
SIGHT = "blinded"
HEARING = "glossary_deafened"


def omissions(g, delta):
    for item in delta["nodes"] + [
        {"id": delta["imports"][0], "cannot_see": True, "automatic_failure": True}
    ]:
        k = item["id"]
        for f in item.keys() - {"id"}:
            yield Slice(
                {**g.nodes, k: {a: b for a, b in g.nodes[k].items() if a != f}},
                g.edges,
                g.evidence,
            )
    for edge in g.edges:
        if edge.get("role") in {
            "condition_definition",
            "caster_chosen_condition",
        } and edge["subject"] in {SIGHT, HEARING, KEY + "_effect"}:
            yield Slice(g.nodes, [e for e in g.edges if e != edge], g.evidence)
    k = KEY + "_effect"
    for extra in (
        dict(unknown=True),
        dict(success_ends_on_target=False),
        dict(choices=["Blinded"]),
    ):
        node = dict(g.nodes[k], mechanics=dict(g.nodes[k]["mechanics"], **extra))
        yield Slice({**g.nodes, k: node}, g.edges, g.evidence)
    yield Slice(
        g.nodes,
        [*g.edges, dict(subject="other", predicate="has_rule", object=k)],
        g.evidence,
    )
    yield Slice(
        g.nodes,
        [
            e
            for e in g.edges
            if not (e["subject"] == k and e["predicate"] == "supported_by")
        ],
        g.evidence,
    )


def refuse(g, key, units, partial=False):
    try:
        lower(indexed(g), key, units, components_only=partial)
    except Review as e:
        return str(e)
    raise AssertionError("accepted " + key)


def negatives(g, units, delta):
    errors = []
    for node in delta["nodes"]:
        owner = node["id"]
        key = next(
            e["subject"]
            for e in g.edges
            if e["predicate"] == "has_rule" and e["object"] == owner
        )
        roles = node["semantics"]
        for field in sorted(roles):
            terms = {k: v for k, v in roles.items() if k != field}
            mod = dict(g.nodes[owner], semantics=terms)
            errors.append(
                refuse(
                    Slice({**g.nodes, owner: mod}, g.edges, g.evidence),
                    key,
                    units,
                    True,
                )
            )
        bad = dict(g.nodes[owner], semantics=dict(roles, unknown=True))
        errors.append(
            refuse(
                Slice({**g.nodes, owner: bad}, g.edges, g.evidence), key, units, True
            )
        )
        errors.append(
            refuse(
                Slice(
                    g.nodes,
                    [
                        *g.edges,
                        dict(subject="other", predicate="has_rule", object=owner),
                    ],
                    g.evidence,
                ),
                key,
                units,
                True,
            )
        )
    return sorted(errors)


def isolation(p):
    """Synthetic consumer removals, excluded from graph transfer counts."""

    key = oracle.SUN
    q = oracle.request(key, 8, "sphere")
    q.update(components_only=True, damage=[2] * 12)

    def observe(remove):
        program = deepcopy(p)
        for port in remove:
            del program["ports"]["save"][port]
        request = q.copy()
        if "pool" in remove:
            del request["damage"]
        return oracle.batch(key, program, dict(single=request), {}, True)[0]["single"]

    both = observe([])
    grant = observe(["pool"])
    damage = observe(["grant", "retry"])
    require(
        grant["active"] == both["active"]
        and not grant["impacts"]
        and not damage["active"]
        and damage["impacts"] == both["impacts"]
        and grant["applied"] == both["applied"],
        "consumer coupling",
    )
    return 2


def refusals(g, units, patch):
    key = cases.DRAIN
    e = patch["nodes"][0]["id"]

    def altered(node):
        return Slice({**g.nodes, e: node}, g.edges, g.evidence)

    variants = [
        Slice(g.nodes, [v for v in g.edges if v != edge], g.evidence)
        for edge in patch["edges"]
    ]
    for field in sorted(patch["nodes"][0].keys() - {"id"}):
        node = dict(g.nodes[e])
        del node[field]
        variants.append(altered(node))
    for field in sorted(g.nodes[e]["mechanics"]):
        node = deepcopy(g.nodes[e])
        del node["mechanics"][field]
        variants.append(altered(node))
    variants.extend(
        [
            altered(dict(g.nodes[e], recovery_basis="rolled")),
            altered(dict(g.nodes[e], hidden_effect=True)),
            Slice(
                g.nodes,
                [
                    v
                    for v in g.edges
                    if not (v["subject"] == e and v["predicate"] == "supported_by")
                ],
                g.evidence,
            ),
            Slice(
                g.nodes,
                [*g.edges, dict(subject="other", object=e, predicate="has_rule")],
                g.evidence,
            ),
        ]
    )
    errors = []
    for v in variants:
        try:
            attack(indexed(v), key, units)
        except Review as exc:
            errors.append(str(exc))
            continue
        raise AssertionError("incomplete graph accepted")
    return errors


def adversarial(graph, units, folder, rows):
    def read(name):
        return json.loads((folder / ("srd-" + name + ".json")).read_bytes())

    g = with_locations(graph)
    for k in (KEY, oracle.SUN, oracle.ILLUSION):
        lower(indexed(g), k, units, components_only=True)
    attack(indexed(g), cases.DRAIN, units)
    choices = [refuse(v, KEY, units) for v in omissions(g, read("save-grants"))]
    outcomes = negatives(g, units, read("linked-transfer"))
    drain = refusals(g, units, read("action-transfer"))
    return dict(
        choices=len(choices),
        outcomes=len(outcomes),
        drain=len(drain),
        isolation=isolation(rows[oracle.SUN]["program"]),
    )
