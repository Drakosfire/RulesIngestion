"""Replay saved graph entry criteria against printed core trait controls."""

import csv
from itertools import product, combinations, permutations
import os
from pathlib import Path
import sys

import gate
from evals.semantic_lifting.srd_effects.composition.foundations.rank_entry.physical import (
    bind,
    files,
)
from semantic_lifting.gold_space import read_gold, project_gold
from semantic_lifting.progression import compile_ranks
from semantic_lifting.reviewed import Review, canonical, digest, require
from evals.semantic_lifting.srd_effects.composition.foundations.graph_composition.study import (
    check_programs,
)
from evals.semantic_lifting.srd_effects.composition.foundations.rank_entry.link import (
    attach,
)
from evals.semantic_lifting.srd_effects.composition.foundations.rank_entry.source import (
    printed,
)

here = Path(__file__).resolve().parent


def verify(entry, expected):
    # Finite comparison only. The production consumer is the Rust worker.
    groups = entry["clauses"]
    require(
        set(groups) == set(expected)
        and len(groups) == 12
        and entry["scope"] == "all_held_and_new",
        "domain",
    )
    fields = sorted({k for rule in groups.values() for k in rule["fields"]})
    names = sorted(expected)
    require(len(fields) == 5, "primary attributes")
    ok = {}
    for values in product((12, 13, 14), repeat=len(fields)):
        scores = dict(zip(fields, values, strict=True))
        for track in names:
            rule = groups[track]
            bits = [scores[key] >= entry["minimum"] for key in rule["fields"]]
            actual = all(bits) if rule["mode"] == "all" else any(bits)
            want = any(
                all(scores[a.lower()] >= 13 for a in part.split(" and "))
                for part in expected[track].split(" or ")
            )
            require(want == actual, "score comparison")
        if 14 not in values:
            ok[values] = frozenset(
                k
                for k in names
                if any(
                    all(scores[a.lower()] >= 13 for a in part.split(" and "))
                    for part in expected[k].split(" or ")
                )
            )
    subsets = 0
    # Encode independent expected truth vectors in the order of the five-bit masks.
    vectors = {}
    for candidate in names:
        others = [k for k in names if k != candidate]
        for n in range(1, len(names)):
            for held in combinations(others, n):
                group = frozenset((*held, candidate))
                vectors[candidate, held] = sum(
                    1 << i for i, v in enumerate(ok.values()) if group <= v
                )
                subsets += 1
    pairs = list(permutations(names, 2))
    require(
        subsets == 24564
        and all(vectors[a, (b,)] == vectors[b, (a,)] for a, b in pairs),
        "entry domain",
    )
    return dict(
        tracks=len(names),
        pairs=len(pairs),
        subsets=subsets,
        masks=len(ok),
        decisions=subsets * len(ok),
    ), digest(canonical([fields, [[k, list(s), v] for (k, s), v in vectors.items()]]))


def controls(g, table, compiled):
    # Separate two-track graph view. Restore each other track in isolation.
    from semantic_lifting.srd_program import Slice

    (root,) = [k for k, n in g.nodes.items() if "rank_policy" in n]
    scope = g.links(root, "rank_track")
    controls = {
        k
        for k in scope
        if g.nodes[k]["definition_witness"]["title"] in ("Fighter", "Monk")
    }
    require(len(controls) == 2, "controls")

    def subset(keys):
        subjects = set(keys) | {root}
        for key in keys:
            subjects.update(g.links(key, "entry_source"))
            subjects.update(g.links(key, "entry_traits"))
        nodes = g.nodes.copy()
        nodes[root] = dict(
            nodes[root], rank_policy=dict(nodes[root]["rank_policy"], count=len(keys))
        )
        overview = nodes[table]
        titles = {nodes[k]["definition_witness"]["title"] for k in keys}
        indexes = [i for i, row in enumerate(overview["rows"]) if row[0] in titles]
        nodes[table] = dict(
            overview,
            **{
                field: [overview[field][i] for i in indexes]
                for field in ("rows", "row_source_unit_ids")
            },
        )
        edges = []
        for e in g.edges:
            if e["predicate"] == "rank_track" and e["object"] not in keys:
                continue
            if e["predicate"].startswith("entry_") and e["subject"] not in subjects:
                continue
            if e["predicate"] == "entry_traits":
                e = dict(e, row=indexes.index(e["row"]))
            edges.append(e)
        return compile_ranks(Slice(nodes, edges, g.evidence))["ports"]["progression"][
            "entry"
        ]

    require(
        subset(controls)["clauses"] == {k: compiled[k] for k in controls}, "control"
    )
    transferred = []
    for key in sorted(scope - controls):
        test = controls | {key}
        require(subset(test)["clauses"] == {k: compiled[k] for k in test}, "transfer")
        transferred.append(key)
    return len(transferred)


def reject(g):
    count = 0

    def attempt():
        try:
            compile_ranks(g)
        except Review:
            return 1
        raise AssertionError("invalid criterion accepted")

    for e in list(g.edges):
        if not e["predicate"].startswith("entry_"):
            continue
        i = g.edges.index(e)
        g.edges.pop(i)
        count += attempt()
        g.edges.insert(i, e)
        g.edges.append(e.copy())
        count += attempt()
        g.edges.pop()
    for pred, attr, new in [
        ("entry_traits", "row", True),
        ("entry_score", "label", "Missing"),
        ("entry_score", "position", -1),
        ("entry_source", "object", "unknown"),
    ]:
        edge = next(e for e in g.edges if e["predicate"] == pred)
        old = edge[attr]
        edge[attr] = new
        count += attempt()
        edge[attr] = old
    edge = next(
        e
        for e in g.edges
        if e.get("mode") == "any" and e["predicate"] == "entry_traits"
    )
    edge["mode"] = "all"
    count += attempt()
    edge["mode"] = "any"
    key = next(e["object"] for e in g.edges if e["predicate"] == "entry_policy")
    for ref in list(g.links(key, "supported_by")):
        i = next(
            i
            for i, e in enumerate(g.edges)
            if e["predicate"] == "supported_by"
            and e["subject"] == key
            and e["object"] == ref
        )
        support = g.edges.pop(i)
        count += attempt()
        g.edges.insert(i, support)
    return count


def freeze():
    return {
        label: gate.digest(path) for p in (24, 25) for label, path in files(p).items()
    } | {
        k: gate.digest(os.environ[v])
        for k, v in zip(
            ["gold", "index", "book", "program"],
            ["RANKG", "RINDEX", "SRD", "PRANK"],
            strict=True,
        )
    }


def run(out, check=False):
    frozen = freeze()

    def construct():
        require(__debug__, "disabled assertions")
        out.mkdir()
        graph, units = read_gold(Path(os.environ["RANKG"]).read_bytes(), frozen["gold"])
        spec = gate.load(here / "roles.json")
        original = compile_ranks(graph)
        require(digest(canonical(original)) == frozen["program"], "baseline")
        pages = gate.load(here / "pages.json")
        bind(graph, units, spec["policy"], frozen["book"], pages)
        attach(graph, spec)
        src = gate.load(os.environ["RANKG"])["graph"]["sources"]
        raw = project_gold(
            graph,
            units,
            release=src["release"],
            overlays=src["overlays"] + [digest(canonical([spec, pages]))],
        )
        graph, units = read_gold(raw, digest(raw))
        program = compile_ranks(graph)
        port = program["ports"]["progression"]
        require(
            {k: v for k, v in port.items() if k != "entry"}
            == original["ports"]["progression"],
            "coordinate drift",
        )
        index = {
            row["id"]: row["source_title"]
            for row in csv.DictReader(
                Path(os.environ["RINDEX"]).read_text().splitlines()
            )
            if row["source_family"] == "class"
        }
        source = printed(os.environ["SRD"])
        require(set(index.values()) == set(source), "printed owners")
        stats, trace = verify(port["entry"], {k: source[v] for k, v in index.items()})
        stats["transfer"] = controls(
            graph,
            graph.nodes[spec["policy"]]["entry_binding"]["table"],
            port["entry"]["clauses"],
        )
        stats["rejections"] = reject(graph)
        require(compile_ranks(graph) == program, "restoration")
        prior = gate.load(here.parent / "graph_composition/summary.json")
        rows, _ = check_programs(graph, units, prior["programs"])
        stats["parity"] = len(rows)
        require(freeze() == frozen and len(rows) == 174, "release drift")
        (out / "projection.gold").write_bytes(raw)
        (out / "program.json").write_bytes(canonical(program))
        summary = dict(
            stats=stats,
            revision=digest(raw),
            previous=frozen["gold"],
            program=digest(canonical(program)),
            trace=trace,
        )
        (out / "summary.json").write_bytes(canonical(summary) + b"\n")
        return stats

    with gate.experiment(
        "h4-rank-entry-evidence",
        here / "grounded.json",
        here.parent / "rank_runtime/summary.json",
        dict(requirements="typed"),
        frozen,
        construct=construct,
        check=check,
    ) as receipt:
        if receipt:
            print(receipt.stem, gate.load(receipt)["measurements"])


if __name__ == "__main__":
    run(Path(sys.argv[1]).resolve(), "--check" in sys.argv)
