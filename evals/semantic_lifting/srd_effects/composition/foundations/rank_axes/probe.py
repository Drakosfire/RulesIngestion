from hashlib import sha256
from itertools import permutations

from evals.semantic_lifting.srd_effects.composition.foundations.advancement.source import (
    controls,
)
from evals.semantic_lifting.srd_effects.composition.foundations.components.study import (
    spans,
)
from semantic_lifting.progression import compile_ranks
from semantic_lifting.reviewed import Review, canonical, require


def lookup(port, levels):
    # Audit only. No play decisions, feature grants or balance changes.
    require(
        port["aggregate"] == "sum" and levels and len(dict(levels)) == len(levels),
        "repeated rank source",
    )
    tracks = port["tracks"]
    require(
        all(
            k in tracks and type(v) is int and 1 <= v <= len(tracks[k]["rows"])
            for k, v in levels
        ),
        "unknown rank",
    )
    value = sum(n for k, n in levels)
    require(value <= len(port["levels"]), "total overflow")
    return (port["levels"][value - 1], {k: tracks[k]["rows"][v - 1] for k, v in levels})


def verify(port, book, reference):
    controls_by_key = controls(spans(book))
    (total,) = [v for v in controls_by_key.values() if v["mode"] == "total"]
    levels = [
        dict(bonus=int(pb), threshold=int(xp.replace(",", "")))
        for _, xp, pb in total["rows"]
    ]
    physical = {}
    for source, data in controls_by_key.items():
        if data["mode"] != "class":
            continue
        records = []
        for i, line in enumerate(data["rows"]):
            require(int(line[1]) == levels[i]["bonus"], "printed proficiency")
            records.append(
                {
                    c: None if v == "—" else v.replace("’", "'").replace("—", "-")
                    for c, v in zip(data["columns"][2:], line[2:], strict=True)
                }
            )
        physical[source] = records
    require(
        physical.keys() == port["tracks"].keys() and len(physical) == 12,
        "source domain",
    )
    mixed = 0
    h = sha256()
    singles = pairs = 0

    def compare(total, inputs):
        actual, locals = lookup(port, inputs)
        expected = {k: physical[k][v - 1] for k, v in inputs}
        require(
            actual == levels[total - 1] and expected == locals, "printed coordinates"
        )
        h.update(canonical([inputs, actual, locals]))
        return actual, locals

    for total in range(1, len(levels) + 1):
        for k in sorted(physical):
            compare(total, [(k, total)])
            singles += 1
        for a, b in permutations(sorted(physical), 2):
            for n in range(1, total):
                actual, locals = compare(total, [(a, n), (b, total - n)])
                pairs += 1
                if (
                    a == reference["caster"]
                    and b == reference["other"]
                    and total - n in reference["ranks"]
                ):
                    row = locals[a]
                    caps = {
                        str(i): int(value)
                        for i in range(1, 10)
                        if (value := row[f"Spell Slots Level {i}"]) is not None
                    }
                    require(
                        reference["slots"][str(n)] == caps
                        and actual["bonus"] == reference["proficiency"][str(total)],
                        "mixed baseline",
                    )
                    mixed += 1
    require((singles, pairs, mixed) == (240, 25080, 37), "rank matrix")
    return dict(singles=singles, pairs=pairs, independent=mixed, trace=h.hexdigest())


def refuse(graph, port):
    edges = graph.edges
    n = 0
    for i, edge in enumerate(edges):
        if edge["predicate"] not in ("rank_basis", "rank_track") and not (
            edge["predicate"] == "uses_progression"
            and edge["subject"] in port["tracks"]
        ):
            continue
        graph.edges = edges[:i] + edges[i + 1 :]
        try:
            compile_ranks(graph)
        except Review:
            n += 1
        else:
            raise ValueError("missing link admitted")
        finally:
            graph.edges = edges
    require(n == 31, "removal count")
    return n
