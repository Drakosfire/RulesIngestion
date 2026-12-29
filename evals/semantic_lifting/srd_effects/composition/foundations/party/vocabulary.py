"""Audit vocabulary only. Never resolve an action or infer permission."""

from dataclasses import dataclass

# Each signature is an input obligation and a required observable output.
OPS = {
    "bind": ("subject, authority, revision", "scoped fact with provenance"),
    "choose": ("decider, options, constraints", "selection or unresolved choice"),
    "derive": ("facts, expression, rounding", "value and dependencies"),
    "grant": ("source, recipient, terms", "permission with its own identity"),
    "observe": ("observer, question, context", "attested fact or unknown"),
    "guard": ("facts, predicate", "eligible, blocked or unknown"),
    "pay": ("payer, account, quantity, window", "debit receipt or refusal"),
    "sample": ("method, supplied outcome", "validated result"),
    "compare": ("value, criterion, ordering", "outcome"),
    "modify": ("source, subject, operation, precedence", "adjusted result"),
    "listen": ("event, filter, owner", "matching occurrence"),
    "interrupt": ("pending result, decider, option", "replacement or pass"),
    "apply": ("target, change, constraints", "new state and receipt"),
    "expire": ("instance, boundary, source", "remove owned changes"),
    "recover": ("account, event, amount, cap", "new balance"),
    "settle": ("revision, receipts, request identity", "atomic commit or replay"),
}


@dataclass(frozen=True)
class Obligation:
    owner: str
    authority: str
    rule: str
    operations: tuple[str, ...]
    evidence: str

    def __post_init__(self):
        if not all(
            (self.owner, self.authority, self.rule, self.evidence, self.operations)
        ):
            raise ValueError("incomplete obligation")
        if set(self.operations) - OPS.keys():
            raise ValueError("unmapped operation")


def contrast():
    # A second description, without ranks, turns, dice, or a personal action budget.
    cases = [
        (
            "crew",
            "bridge",
            "Operator chooses a station. The station authorizes the pilot.",
            "bind choose grant",
        ),
        (
            "pilot",
            "station",
            "When fog appears, observe a landmark and require a clear beacon.",
            "listen observe guard",
        ),
        (
            "pilot",
            "crew",
            "Pay two shared momentum out of three once per scene. Draw one token. Lower than the beacon rating succeeds.",
            "derive pay sample compare",
        ),
        (
            "pilot",
            "navigator",
            "After failure the navigator may substitute a token, then change the vessel position.",
            "interrupt modify apply settle",
        ),
        (
            "crew",
            "scene",
            "At scene close revoke the temporary grant and refill the shared track up to three.",
            "expire recover",
        ),
    ]
    return [
        Obligation(o, a, r, tuple(ops.split()), "synthetic") for o, a, r, ops in cases
    ]


@dataclass(frozen=True)
class Option:
    actor: str
    provider: str
    capability: str
    account: str
    units: int


def verify_options(capacities, options):
    """Reject aliases and dangling prices. Absence of a price never implies permission."""
    seen = set()
    for o in options:
        key = (o.actor, o.provider, o.capability, o.account)
        if (
            not all(key)
            or key in seen
            or type(o.units) is not int
            or not 0 < o.units <= capacities.get(o.account, 0)
        ):
            raise ValueError("unresolved or duplicate payment option")
        seen.add(key)
    if not seen or set(capacities) != {o.account for o in options}:
        raise ValueError("unreachable account")
    return options


def shared_example():
    return verify_options(
        {"crew": 3},
        [
            Option("pilot", "station", "travel", "crew", 2),
            Option("navigator", "chart", "travel", "crew", 1),
        ],
    )
