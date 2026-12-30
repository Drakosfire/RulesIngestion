"""Compare reviewed first-level choices with a reopened Gold allocation port."""

import csv
import os
from pathlib import Path
import sys
from itertools import permutations
import gate
from semantic_lifting.gold_space import read_gold, project_gold
from semantic_lifting.rank_scores import facts, compile_scores
from semantic_lifting.reviewed import require, digest, canonical, Review
from semantic_lifting.first_level import Space, AXES
from semantic_lifting.first_level_actor import Projection
from ..population.witnesses import axes
from ..graph_composition.study import check_programs

here = Path(__file__).resolve().parent


def freeze():
    return dict(
        gold=gate.digest(os.environ["SXG"]),
        book=gate.digest(os.environ["SRD"]),
        index=gate.digest(os.environ["SXI"]),
        program=gate.digest(os.environ["RCPROGRAM"]),
        oracle=gate.digest("semantic_lifting/selections.py"),
        option=gate.digest("semantic_lifting/first_level.py"),
        population=gate.digest(os.environ["SXPE"]),
    )


def attach(g, policy):
    owner = g.nodes[policy["assignment"]]
    require("allocation_policy" not in owner, "repeated allocation")
    owner["allocation_policy"] = policy
    edges, _ = facts(g, policy)
    g.edges.extend(edges)


def compare(g, port):
    space = Space(g.nodes)
    prior = axes(Projection(space))
    terms = space.scores
    require(
        port["methods"]
        == dict(
            array=dict(values=list(terms.array)),
            roll=dict(sides=terms.sides, count=terms.dice, keep=terms.keep),
            budget=dict(
                costs={str(k): v for k, v in terms.costs.items()}, budget=terms.budget
            ),
        )
        and port["cap"] == terms.cap,
        "independent parameters",
    )
    require(
        set(port["axes"].values()) == set(AXES)
        and len(port["domains"]) == len(space.origins) == 4,
        "dimensions",
    )
    adjustments = 0
    for d in port["domains"].values():
        variants = set()
        positions = [AXES.index(port["axes"][k]) for k in d["allowed"]]
        for pattern in port["patterns"]:
            for row in permutations(pattern):
                indexed = dict(zip(positions, row, strict=True))
                variants.add(tuple(indexed.get(i, 0) for i in range(len(AXES))))
        require(variants == set(space.boosts[d["label"]]), "independent adjustments")
        adjustments += len(variants)
    require(
        prior["arrays"] == 2177280
        and sum(prior["budget"].values()) == 191587
        and sum(prior["rolled"].values()) == 1296
        and adjustments == 28,
        "coverage",
    )
    return dict(
        array=len(set(permutations(terms.array))),
        points=len(terms.costs) ** len(terms.array),
        rolls=sum(prior["rolled"].values()),
        adjustments=adjustments,
    )


def transfer(g, policy, port):
    """Replay a single control and one additional origin at a time."""
    from semantic_lifting.srd_program import Slice

    control, *others = sorted(port["domains"])
    for extra in [None, *others]:
        included = {control} if extra is None else {control, extra}
        nodes = g.nodes.copy()
        for key in port["domains"].keys() - included:
            nodes[key] = {
                k: v for k, v in nodes[key].items() if k != "definition_witness"
            }
        sample = Slice(
            nodes,
            [e for e in g.edges if e["predicate"] != "allocation_source"],
            g.evidence,
        )
        fresh, _ = facts(sample, policy)
        sample.edges.extend(fresh)
        expected = dict(port, domains={k: port["domains"][k] for k in included})
        require(compile_scores(sample)["ports"]["allocation"] == expected, "transfer")
    return len(others)


def damage(g, program):
    count = 0
    for edge in g.edges:
        if edge["predicate"] != "allocation_source":
            continue
        for field in ["role", "witness", "object"]:
            saved = edge[field]
            try:
                edge[field] = "missing"
                compile_scores(g)
            except Review:
                count += 1
            else:
                raise AssertionError(field)
            finally:
                edge[field] = saved
    require(compile_scores(g) == program, "mutation")
    return count


def run(out):
    pins = freeze()

    def construct():
        policy = gate.load(here / "roles.json")
        raw = Path(os.environ["SXG"]).read_bytes()
        graph, units = read_gold(raw, pins["gold"])
        attach(graph, policy)
        src = gate.load(os.environ["SXG"])["graph"]["sources"]
        revised = project_gold(
            graph,
            units,
            release=src["release"],
            overlays=src["overlays"] + [digest(canonical([policy, pins]))],
        )
        g, u = read_gold(revised, digest(revised))
        program = compile_scores(g)
        port = program["ports"]["allocation"]
        with open(os.environ["SXI"]) as f:
            catalog = {r["id"]: r for r in csv.DictReader(f)}
        require(
            {k for k, r in catalog.items() if r["kind"] == "background"}
            == port["domains"].keys()
            and port["progression"] == pins["program"],
            "coverage or regression",
        )
        rows, _ = check_programs(
            g, u, gate.load(here.parent / "graph_composition/summary.json")["programs"]
        )
        count = damage(g, program)
        stats = dict(
            prior=len(rows),
            sources=len(port["domains"]),
            transfers=transfer(g, policy, port),
            invalid=count,
            **compare(g, port),
        )
        require(pins == freeze() and len(rows) == 174, "frozen comparison")
        output = canonical(program)
        summary = dict(
            stats=stats,
            revision=digest(revised),
            program=digest(output),
            previous=pins["program"],
            owners=sorted(port["domains"]),
        )
        out.mkdir()
        (out / "projection.gold").write_bytes(revised)
        (out / "program.json").write_bytes(output)
        (out / "summary.json").write_bytes(canonical(summary) + b"\n")
        return stats

    with gate.experiment(
        "h4-rank-scores",
        here / "plan.json",
        here.parent / "rank_eligibility_worker/summary.json",
        dict(construction="compiled"),
        pins,
        construct=construct,
    ) as r:
        print(r.stem, gate.load(r)["measurements"])


if __name__ == "__main__":
    run(Path(sys.argv[1]).resolve())
