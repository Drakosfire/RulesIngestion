"""Human references to verified Gold sources, independent of usable actions."""

from semantic_lifting.reviewed import canonical, digest, require
from semantic_lifting.rank_qualification import compile_qualification
from semantic_lifting.rank_instance_lifecycle import compile_lifecycle


def reference(key, node, contract, route, bindings):
    w = node.get("definition_witness", {})
    require(
        key == node["id"] == contract["subject"]
        and digest(canonical(w)) == contract["owner"]
        and digest(canonical(contract)) == route["evidence"],
        "mixed source",
    )
    state = route["state"]
    require(
        (state == "no_header_requirement" and key not in bindings)
        or (
            state in ("required", "restricted")
            and bindings.get(key) == route["evidence"]
        ),
        "mixed requirement",
    )
    page = w.get("page")
    label = w.get("title")
    require(
        type(page) is int
        and page > 0
        and isinstance(label, str)
        and label.strip() == label
        and label,
        "missing locator",
    )
    return dict(
        title=label, pdf_page=page, evidence=route["evidence"], requirement=state
    )


def projection(g, units, pins):
    requirements = compile_qualification(g, units)
    lifecycle = compile_lifecycle(g, units)
    require(
        digest(canonical(requirements)) == pins["recipient_requirements"]
        and digest(canonical(lifecycle)) == pins["instance_lifecycle"],
        "wrong release",
    )
    routes = requirements["ports"]["recipient_requirements"]["routes"]
    bindings = lifecycle["ports"]["instance_lifecycle"]["bindings"]
    contracts = {
        e["subject"]: e for e in g.edges if e["predicate"] == "recipient_requirement"
    }
    require(
        contracts.keys() == routes.keys() and bindings.keys() <= routes.keys(),
        "unresolved heading",
    )

    def resolve(key):
        return reference(key, g.nodes[key], contracts[key], routes[key], bindings)

    return resolve, routes.keys()
