"""Group economically equivalent grants without losing their witnesses."""

from semantic_lifting.common_program import SCHEMA
from semantic_lifting.reviewed import canonical, digest, require


def program(accounts, grants, proof):
    choices = {}
    for source, claims in grants.items():
        for claim in claims:
            key = digest(canonical(claim))
            route = choices.setdefault(key, dict(**claim, sources=[]))
            require(source not in route["sources"], "duplicate grant")
            route["sources"].append(source)
    for route in choices.values():
        route["sources"].sort()
    require(
        set(accounts) == {r["pool"] for r in choices.values() if r["pool"]},
        "unused or unknown account",
    )
    p = dict(
        schema=SCHEMA,
        proof=digest(canonical(proof)),
        ports=dict(funding=dict(accounts=accounts, choices=choices)),
        held=[],
    )
    return dict(program=p, digest=digest(canonical(p)))
