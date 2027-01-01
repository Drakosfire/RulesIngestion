"""Test owner-specific base values without making a casting authorization."""

import csv
import os
from pathlib import Path
from hashlib import sha256
import sys
import gate
from semantic_lifting.gold_space import read_gold
from semantic_lifting.rank_casting import compile_casting, derive
from semantic_lifting.reviewed import canonical, digest, require, Review
from ..graph_composition.study import check_programs
from ..rank_axes.probe import lookup
from ..rank_option_revisions.study import (
    engine,
    freeze as earlier,
    here as prior,
    scope,
    readers,
)
from ..rank_selections.oracle import compare
from .reference import printed, cases, expected

here = Path(__file__).resolve().parent
compiler = "semantic_lifting/rank_casting.py"


def freeze():
    return dict(
        earlier(),
        retained_observed=gate.digest(Path(os.environ["ORTRACE"]) / "observed.json"),
        retained_index=gate.digest(os.environ["CSI"]),
        retained_runner=gate.digest(prior / "study.py"),
        active_revisions=gate.digest(engine / "src/bin/attacks/revisions.rs"),
        ordinary_ability=gate.digest("mechanical_definitions/class_grants.py"),
        growth_math=gate.digest("semantic_lifting/rank_growth.py"),
        source_lists=gate.digest(here.parent / "rank_selections/oracle.py"),
    )


def qualify(port, axes, bonuses, ranks):
    require(port["inputs"] == axes, "casting axes")
    scores = 0
    for owner, axis in sorted(axes.items()):
        for rank in range(1, 21):
            total, _ = lookup(ranks, [(owner, rank)])
            for score in range(1, 31):
                row = measure(port, ranks, total, [owner], {axis: score})
                require(
                    row == expected(axes, bonuses, [(owner, rank)], {axis: score}),
                    "score",
                )
                scores += 1
    return scores


def measure(port, ranks, total, owners, scores):
    result = {}
    for owner in owners:
        if owner in port["inputs"]:
            axis = port["inputs"][owner]
            value = ranks["growth"]["modifiers"][scores[axis] - 1] + total["bonus"]
            result[owner] = {
                "axis": axis,
                **{key: base + value for key, base in port["bases"].items()},
            }
    return result


def negatives(g, ranks, providers):
    n = 0
    for i, edge in enumerate(g.edges):
        if not (
            edge["predicate"] in ("casting_ability_rule", "casting_ability")
            or edge["subject"] in providers
            and edge["predicate"] == "feature_evidence_for"
            or edge.get("role")
            in ("sheet_bonus", "spell_bonus", "ability_source_context")
        ):
            continue
        saved = g.edges.pop(i)
        try:
            derive(g, ranks)
        except Review:
            n += 1
        else:
            raise AssertionError(saved)
        finally:
            g.edges.insert(i, saved)
    require(n == 28, n)
    return n


def run(out):
    pins = freeze()

    def construct():
        reference = gate.load(prior / "summary.json")
        require(
            readers() == reference["readers"]
            and gate.load(Path(os.environ["ORTRACE"]) / "observed.json")["trace"]
            == reference["trace"],
            "earlier worker",
        )
        g, u = read_gold(Path(os.environ["GMGRAPH"]).read_bytes(), pins["ranked_graph"])
        scope(g, u, pins)
        with open(os.environ["CSI"]) as f:
            catalog = {x["id"]: x["kind"] for x in csv.DictReader(f)}
        require(len(catalog) == 5605, "catalog")
        ranks = gate.load(os.environ["RCPROGRAM"])["ports"]["progression"]
        axes, classes, bonuses = printed()
        controls = {"cleric", "wizard"}
        pilot, _ = derive(g, ranks, controls)
        require(
            qualify(pilot, {k: axes[k] for k in controls}, bonuses, ranks) == 1200,
            "controls",
        )
        frozen = gate.digest(compiler)
        program = compile_casting(g)
        port = program["ports"]["ranked_offsets"]
        require(
            port["progression"] == pins["program"]
            and pilot["inputs"].items() <= port["inputs"].items()
            and pilot["bases"] == port["bases"],
            "frozen terms",
        )
        scores = qualify(port, axes, bonuses, ranks)
        _, sources = derive(g, ranks)
        require(sources <= catalog.keys(), sorted(sources - catalog.keys()))
        lists, items = compare(
            g,
            ranks,
            os.environ["SRD"],
            sorted(k for k, v in catalog.items() if v == "spell"),
        )
        providers = {
            e["object"] for e in g.edges if e["predicate"] == "casting_ability_rule"
        }
        stats = dict(
            owners=len(axes),
            transfer=len(axes.keys() - controls),
            scores=scores,
            members=lists["membership"],
            ranks=0,
            pairs=0,
            refused=negatives(g, ranks, providers),
        )
        trace = sha256()
        observations = {
            key: 8 + 5 * i for i, key in enumerate(sorted(set(axes.values())))
        }
        for kind, inputs, _ in cases(classes):
            total, local = lookup(ranks, inputs)
            result = measure(port, ranks, total, local, observations)
            require(result == expected(axes, bonuses, inputs, observations), "split")
            stats[kind] += 1
            trace.update(canonical([inputs, result]))
        rows, _ = check_programs(
            g, u, gate.load(here.parent / "graph_composition/summary.json")["programs"]
        )
        stats.update(prior=len(rows))
        require(
            stats
            == dict(
                owners=8,
                transfer=6,
                scores=4800,
                members=875,
                ranks=240,
                pairs=25080,
                refused=28,
                prior=174,
            ),
            stats,
        )
        require(frozen == gate.digest(compiler) and freeze() == pins, "changed inputs")
        payload = canonical(program)
        out.mkdir()
        result = dict(
            stats=stats,
            trace=trace.hexdigest(),
            selection=lists,
            items=items,
            sources=sorted(sources),
            compiler=frozen,
            program=digest(payload),
        )
        (out / "program.json").write_bytes(payload)
        (out / "summary.json").write_bytes(canonical(result) + b"\n")
        return stats

    with gate.experiment(
        "h4-rank-casting",
        here / "plan.json",
        prior / "summary.json",
        dict(construction="rank_casting"),
        pins,
        construct=construct,
    ) as receipt:
        print(receipt.stem, gate.load(receipt)["measurements"])


if __name__ == "__main__":
    run(Path(sys.argv[1]).resolve())
