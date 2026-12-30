"""Compare each source by item and local rank, preserving all prior executable programs."""

import csv
from pathlib import Path
import os
import sys
import gate
from semantic_lifting.gold_space import read_gold, project_gold
from semantic_lifting.rank_mastery_domains import (
    bind,
    compile_domains,
    verify,
    RELATIONS,
)
from semantic_lifting.reviewed import canonical, digest, require, Review
from ..rank_equipment_worker.study import freeze as baseline, engine
from ..graph_composition.study import check_programs
from .reference import expectations

here = Path(__file__).resolve().parent
compiler = "semantic_lifting/rank_mastery_domains.py"


def freeze():
    return dict(
        baseline(),
        rank_domain_index=gate.digest(os.environ["GTRINDEX"]),
        training_host=gate.digest(here.parent / "rank_equipment_worker/host.py"),
        training_trace=gate.digest(Path(os.environ["GTOUT"]) / "observed.json"),
        legacy_actor_binding=gate.digest("semantic_lifting/actor_binding.py"),
        legacy_permission_reader=gate.digest(engine / "src/bin/attacks/permissions.rs"),
    )


def check(port, expected, owners, training):
    groups = port["groups"]
    require(
        {r["track"] for r in groups.values()} == owners and len(groups) == len(owners),
        "ownership",
    )
    for row in groups.values():
        track = row["track"]
        counts, changes, start, expanded, trained = expected[track]
        initial = next(
            r["items"]
            for r in training["scopes"].values()
            if r["track"] == track and r["phase"] == "initial"
        )
        options = port["options"]
        form = {options[i]["name"] for i in row["items"]}
        core = {
            options[i]["name"]
            for i in row["items"]
            if not row["requires_training"] or i in initial
        }
        require(
            row["rank"] == 1
            and row["limits"] == counts
            and row["changes"] == changes
            and row["event"] == "finish_long_rest"
            and row["requires_training"] is trained
            and core == start
            and form == expanded,
            ("source", track),
        )
    return groups


def negatives(g, ranks, choices):
    count = 0
    for i, e in enumerate(g.edges):
        if e["predicate"] not in RELATIONS:
            continue
        for replacement in [[], [dict(e, object="wrong")]]:
            g.edges[i : i + 1] = replacement
            try:
                verify(g, ranks, choices)
            except Review:
                count += 1
            else:
                raise AssertionError(e)
            finally:
                g.edges[i : i + len(replacement)] = [e]
    return count


def run(out):
    pins = freeze()

    def construct():
        g, u = read_gold(
            Path(os.environ["GTGRAPH"]).read_bytes(), pins["equipment_training_graph"]
        )
        ranks = gate.load(os.environ["RCPROGRAM"])["ports"]["progression"]
        training = gate.load(os.environ["GTPROGRAM"])["ports"]["equipment_training"]
        policy = gate.load(here / "policy.json")
        args = (g, ranks, training, policy)
        controls = {"fighter", "rogue"}
        oracle = expectations()
        _, dev = bind(*args, tracks=controls)
        checked = check(dev, oracle, controls, training)
        frozen = gate.digest(compiler)
        edges, all_rows = bind(*args)
        require(checked.items() <= all_rows["groups"].items(), "control drift")
        g.edges.extend(edges)
        src = gate.load(os.environ["GTGRAPH"])["graph"]["sources"]
        raw = project_gold(
            g,
            u,
            release=src["release"],
            overlays=src["overlays"] + [digest(canonical([policy, pins]))],
        )
        g, u = read_gold(raw, digest(raw))
        program = compile_domains(g, u)
        port = program["ports"]["ranked_selection"]
        require(
            port["progression"] == pins["program"]
            and port["equipment_training"] == pins["equipment_training_program"],
            "prior drift",
        )
        groups = check(port, oracle, set(oracle), training)
        with open(os.environ["GTRINDEX"]) as stream:
            ids = {r["id"] for r in csv.DictReader(stream)}
        sources = {e[k] for e in edges for k in ("subject", "object")}
        sources.update(oracle)
        sources.update(x["effect"] for x in port["options"].values())
        require(sources <= ids, sorted(sources - ids))
        previous, _ = check_programs(
            g, u, gate.load(here.parent / "graph_composition/summary.json")["programs"]
        )
        stats = dict(
            prior=len(previous),
            sources=len(groups),
            ranks=sum(len(r["limits"]) for r in groups.values()),
            coordinates=sum(
                len(r["limits"]) * len(port["options"]) for r in groups.values()
            ),
            starting=sum(len(r[2]) for r in oracle.values()),
            expanded=sum(len(r[3]) for r in oracle.values()),
            controls=len(controls),
            transfer=len(groups) - len(controls),
            refused=negatives(g, ranks, training),
        )
        require(
            stats
            == dict(
                prior=174,
                sources=5,
                ranks=100,
                coordinates=3800,
                starting=161,
                expanded=180,
                controls=2,
                transfer=3,
                refused=380,
            ),
            ("coverage", stats),
        )
        require(
            gate.digest(compiler) == frozen
            and program == compile_domains(g, u)
            and pins == freeze(),
            "drift",
        )
        out.mkdir()
        payload = canonical(program)
        summary = dict(
            stats=stats,
            revision=digest(raw),
            compiler=frozen,
            program=digest(payload),
            sources=sorted(sources),
        )
        (out / "program.json").write_bytes(payload)
        (out / "projection.gold").write_bytes(raw)
        (out / "summary.json").write_bytes(canonical(summary) + b"\n")
        return stats

    with gate.experiment(
        "h4-rank-mastery-domains",
        here / "plan.json",
        here.parent / "rank_equipment_worker/summary.json",
        dict(construction="ranked_domains"),
        freeze(),
        construct=construct,
    ) as receipt:
        print(receipt.stem, gate.load(receipt)["measurements"])


if __name__ == "__main__":
    run(Path(sys.argv[1]).resolve())
