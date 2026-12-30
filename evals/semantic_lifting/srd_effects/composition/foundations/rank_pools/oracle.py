"""Independent printed controls. Never used to construct a live program."""

from itertools import combinations, permutations
from hashlib import sha256
from fractions import Fraction
from math import ceil
from semantic_lifting.reviewed import canonical, require
from evals.semantic_lifting.srd_effects.composition.foundations.advancement.source import (
    controls,
)
from evals.semantic_lifting.srd_effects.composition.foundations.components.study import (
    spans,
)


def cases(keys):
    for k in keys:
        for level in range(1, 21):
            yield "singles", [(k, level)]
    for a, b in permutations(keys, 2):
        for n in range(2, 21):
            for i in range(1, n):
                yield "pairs", [(a, i), (b, n - i)]
    # Every remaining owner set at the minimum and at the overall cap.
    # Rotate the source receiving the additional levels.
    for n in range(3, len(keys) + 1):
        for group in combinations(keys, n):
            for high in (None, *group):
                yield "mixed", [(k, 21 - n if high == k else 1) for k in group]


def printed(pdf):
    src = controls(spans(pdf))

    def cells(key, level):
        s = src[key]
        return dict(zip(s["columns"], s["rows"][level - 1], strict=True))

    def tiers(key, level):
        return [
            int(v) if v != "—" else None
            for k, v in cells(key, level).items()
            if k.startswith("Spell Slots Level ")
        ]

    # Independently transcribed from the two bullets on physical page 25.
    full = {"bard", "cleric", "druid", "sorcerer", "wizard"}
    half = {"paladin", "ranger"}

    def read(ranks):
        held = dict(ranks)
        extra = {}
        if "warlock" in held:
            row = cells("warlock", held["warlock"])
            extra["warlock"] = [int(row["Slot Level"]), int(row["Spell Slots"])]
        owners = sorted(held.keys() & (full | half))
        if not owners:
            return dict(independent=extra, shared=None)
        if len(owners) == 1:
            key = owners[0]
            n = held[key]
            return dict(
                independent=extra,
                shared=dict(owners=owners, rank=n, counts=tiers(key, n)),
            )
        partial = [held[k] for k in owners if k in half]
        if len(partial) == 2 and all(i % 2 for i in partial):
            return dict(independent=extra, shared=dict(owners=owners, held=True))
        n = sum(held[k] for k in full & held.keys()) + (sum(partial) + 1) // 2
        return dict(
            independent=extra,
            shared=dict(
                owners=owners, rank=n, counts=tiers("multi_spell_slot_table", n)
            ),
        )

    return read


def inspect(port, ranks):
    pool = port["pools"]
    rows = {k: port["tracks"][k]["rows"][v - 1] for k, v in ranks}
    extra = {}
    parts = []
    for k, v in ranks:
        if k in pool["independent"]:
            spec = pool["independent"][k]
            extra[k] = [int(rows[k][spec[name]]) for name in ("tier", "count")]
        if k in pool["sources"]:
            parts.append((k, v))
    shared = None
    if len(parts) >= pool["minimum"]:
        owners = sorted(k for k, _ in parts)
        terms = [Fraction(v, pool["sources"][k]["divisor"]) for k, v in parts]
        combined = ceil(sum(terms))
        if combined == sum(map(ceil, terms)):
            shared = dict(
                owners=owners, rank=combined, counts=pool["schedule"][combined - 1]
            )
        else:
            shared = dict(owners=owners, held=True)
    elif parts:
        ((k, v),) = parts
        values = [rows[k][f] for f in pool["sources"][k]["fields"]]
        shared = dict(
            owners=[k],
            rank=v,
            counts=[int(t) if t is not None else None for t in values],
        )
    return dict(independent=extra, shared=shared)


def compare(port, keys, pdf, example):
    read = printed(pdf)
    worked = sorted((k.lower(), v) for k, v in example.items())
    expected = dict(
        independent={},
        shared=dict(
            owners=["ranger", "sorcerer"], rank=5, counts=[4, 3, 2] + [None] * 6
        ),
    )
    require(
        worked == [("ranger", 4), ("sorcerer", 3)]
        and read(worked) == inspect(port, worked) == expected,
        "worked example",
    )
    stats = dict(
        singles=0, pairs=0, mixed=0, holds=0, separate=0, local=0, combined=0, empty=0
    )
    trace = sha256()
    for kind, ranks in cases(keys):
        answer = read(ranks)
        require(answer == inspect(port, ranks), f"capacity mismatch {ranks}")
        stats[kind] += 1
        shared = answer["shared"]
        if not shared:
            stats["empty"] += 1
        elif "held" in shared:
            stats["holds"] += 1
        else:
            stats["local" if len(shared["owners"]) == 1 else "combined"] += 1
        stats["separate"] += bool(answer["independent"])
        trace.update(canonical([ranks, answer]))
    require((stats["singles"], stats["pairs"]) == (240, 25080), "domain")
    return stats, trace.hexdigest()
