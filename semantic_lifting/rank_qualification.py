"""Project typed recipient alternatives onto the existing source selector port."""

from collections import defaultdict

from .common_program import SCHEMA
from .rank_collections import proof
from .reviewed import canonical, digest, require


def compile_qualification(g, units):
    # A group is a disjunction of positive witnesses. Each selector tests
    # one value from an actor fact set. The host reports coverage separately.
    headers = {}
    programs = {}
    roles = defaultdict(list)
    for edge in g.edges:
        key = edge["subject"]
        p = edge["predicate"]
        if p == "recipient_fact":
            roles[key].append(edge)
        if p == "recipient_requirement":
            require(key not in programs, "duplicate policy")
            programs[key] = edge
        if p == "item_requirement_evidence":
            require(key not in headers, "duplicate evidence")
            headers[key] = edge

    require(
        headers
        and headers.keys() == programs.keys()
        and roles.keys() <= headers.keys(),
        "recipient coverage",
    )
    sources = set()
    routes = {}
    for key, evidence in sorted(headers.items()):
        contract = programs[key]
        state = evidence["state"]
        root = evidence["object"]
        ref = evidence["evidence"]
        require(
            state in ("no_header_requirement", "required", "restricted")
            and (state == "restricted") == bool(evidence["qualifier"])
            and contract["object"] == root
            and contract["witness"] == digest(canonical(evidence))
            and ref in g.evidence
            and ref in units
            and digest(units[ref].encode()) == contract["source_hash"],
            "recipient evidence",
        )
        facts = sorted(roles.get(key, []), key=canonical)
        require(
            bool(facts) == (state == "restricted")
            and digest(canonical(facts)) == contract["alternatives"],
            "recipient alternatives",
        )
        # A verified header may have a physical locator and no joined body.
        witness = g.nodes[key]["definition_witness"]
        require(
            contract["owner"] == digest(canonical(witness))
            and witness["page"] == g.evidence[ref]["pdf_page"]
            and (
                (root in g.links(key, "uses_concept"))
                == (state != "no_header_requirement")
            ),
            "wrong heading",
        )
        dependencies = {root} | {f[k] for f in facts for k in ("rule", "object")}
        require(contract["basis"] == proof(g, dependencies), "prerequisite drift")
        sources.update(dependencies)
        tests = {}
        for fact in facts:
            provider, rule, field = fact["object"], fact["rule"], fact["field"]
            require(
                root in g.links(rule, "uses_concept") or rule == root,
                "unrelated prerequisite",
            )
            require(
                isinstance(field, str) and field and not field.startswith("@"),
                "invalid role",
            )
            value = fact["value"]
            require(
                isinstance(value, str) and value and not value.startswith("@"),
                "invalid term",
            )
            if family := fact.get("family"):
                definition = g.nodes[provider]["definition_witness"]
                require(
                    definition["family"] == family and value == provider,
                    "wrong definition",
                )
            else:
                require(provider == rule, "wrong provider")
            require((field, value) not in tests, "duplicate alternative")
            tests[field, value] = dict(
                source=key,
                kind=field,
                provider=provider,
                rule=rule,
                tests=[["eq", "value", value]],
            )
        routes[key] = dict(
            state=state,
            selectors=[tests[k] for k in sorted(tests)],
            evidence=digest(canonical(contract)),
        )
    port = dict(op="select_sources", routes=routes)
    return dict(
        schema=SCHEMA,
        held=[],
        proof=digest(canonical([proof(g, sources), port])),
        ports=dict(recipient_requirements=port),
    )
