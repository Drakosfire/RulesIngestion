"""Finite domains and dependent selections. No character or game identifiers."""

from dataclasses import dataclass
from itertools import permutations


class Illegal(ValueError):
    """Proven contradictory choice."""


def ensure(ok, message):
    if not ok:
        raise Illegal(message)


def integer(value):
    return type(value) is int


def vector(values, width):
    return (
        isinstance(values, (list, tuple))
        and len(values) == width
        and all(map(integer, values))
    )


@dataclass(frozen=True)
class Scores:
    array: tuple
    costs: dict
    budget: int
    keep: int
    sides: int
    dice: int
    cap: int

    def roll(self, observations):
        ensure(
            isinstance(observations, (list, tuple))
            and len(observations) == len(self.array),
            "roll count",
        )
        result = []
        for row in observations:
            ensure(
                vector(row, self.dice) and all(1 <= d <= self.sides for d in row),
                "invalid dice",
            )
            result.append(sum(sorted(row)[-self.keep :]))
        return tuple(result)

    def check(self, method, values, observations=None):
        ensure(vector(values, len(self.array)), "scores")
        if method == "array":
            ensure(sorted(values) == sorted(self.array), "array")
        elif method == "budget":
            ensure(
                all(v in self.costs for v in values)
                and sum(self.costs[v] for v in values) <= self.budget,
                "cost",
            )
        elif method == "roll":
            ensure(
                all(self.keep <= v <= self.keep * self.sides for v in values), "range"
            )
            if observations is not None:
                ensure(
                    sorted(self.roll(observations)) == sorted(values), "rolled values"
                )
        else:
            raise Illegal("method")
        ensure(method == "roll" or observations is None, "unexpected dice")

    def apply(self, base, delta):
        ensure(
            vector(base, len(self.array)) and vector(delta, len(self.array)), "shape"
        )
        result = tuple(x + y for x, y in zip(base, delta, strict=True))
        ensure(max(result) <= self.cap, "score cap")
        return result


def adjustments(axes, eligible, patterns):
    ensure(
        len(set(eligible)) == len(eligible) and set(eligible) <= set(axes), "eligible"
    )
    out = set()
    for pattern in patterns:
        ensure(vector(pattern, len(eligible)) and min(pattern) >= 0, "adjustments")
        for order in permutations(pattern):
            values = dict(zip(eligible, order, strict=True))
            out.add(tuple(values.get(k, 0) for k in axes))
    return tuple(sorted(out))


class Selections:
    """Only the witness generator fills blanks. The validator consumes every field."""

    def __init__(self, inputs, *, witness=False):
        ensure(isinstance(inputs, dict), "selection")
        self.left = inputs.copy()
        self.values = {}
        self.domains = {}
        self.witness = witness

    def pick(self, key, source, options, count=1, exclude=()):
        choices = tuple(x for x in options if x not in exclude)
        ensure(
            key not in self.domains
            and source
            and len(set(choices)) == len(choices)
            and integer(count)
            and 0 <= count <= len(choices),
            key,
        )
        self.domains[key] = (source, choices, count)
        value = self.left.pop(key, list(choices[:count]) if self.witness else None)
        ensure(
            isinstance(value, list)
            and len(value) == count
            and all(type(v) is str and v in choices for v in value)
            and len(set(value)) == count,
            key,
        )
        self.values[key] = tuple(value)
        return self.values[key]

    def one(self, *a, **kw):
        return self.pick(*a, **kw)[0]

    def finish(self):
        ensure(not self.left, "unused selections: " + str(list(self.left)))
        return {k: list(v) for k, v in self.values.items()}


def purchase(prices, balance, basket):
    ensure(isinstance(basket, dict) and integer(balance) and balance >= 0, "budget")
    for key, count in basket.items():
        ensure(
            key in prices
            and integer(count)
            and count > 0
            and integer(prices[key])
            and prices[key] > 0,
            "purchase",
        )
        balance -= prices[key] * count
    ensure(balance >= 0, "overspend")
    return balance
