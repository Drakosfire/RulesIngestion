"""Compare each source by item, preserving all prior executable programs."""

import csv
from pathlib import Path
import os
import sys
import gate
from semantic_lifting.gold_space import read_gold, project_gold
from semantic_lifting.rank_equipment import bind, compile_training, verify, RELATIONS
from semantic_lifting.reviewed import canonical, digest, require, Review
from ..rank_alternative_change_worker.study import freeze as baseline, readers
from ..graph_composition.study import check_programs
from .reference import reference

here = Path(__file__).resolve().parent
compiler = "semantic_lifting/rank_equipment.py"


def freeze():
    return dict(
        baseline(),
        equipment_training_index=gate.digest(os.environ["GTINDEX"]),
        equipment_rows=gate.digest("semantic_lifting/equipment.py"),
        window_host=gate.digest(here.parent / "rank_alternative_change_worker/host.py"),
        window_trace=gate.digest(Path(os.environ["GTOLD"]) / "observed.json"),
        window_reader=readers()["attacks/alternatives.rs"],
    )


def observed(port, choices):
    rows = {}
    for key, s in port["scopes"].items():
        name = choices[s["group"]]["options"][key] if "group" in s else s["track"]
        role = (name, s["phase"])
        require(role not in rows, "collision")
        rows[role] = {port["items"][i]["label"] for i in s["items"]}
    return rows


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
        g, u = read_gold(Path(os.environ["BKG"]).read_bytes(), pins["collection_graph"])
        ranks = gate.load(os.environ["RCPROGRAM"])
        menu = gate.load(os.environ["HTPROGRAM"])
        choices = menu["ports"]["alternatives"]["groups"]
        policy = gate.load(here / "policy.json")
        args = (g, ranks["ports"]["progression"], choices, policy)
        controls = {"fighter", "cleric"}
        _, dev = bind(*args, tracks=controls)
        oracle = reference()
        actual = observed(dev, choices)
        require(len(actual) == 5 and actual.items() <= oracle.items(), "control")
        frozen = gate.digest(compiler)
        edges, all_rows = bind(*args)
        require(dev["scopes"].items() <= all_rows["scopes"].items(), "control drift")
        g.edges.extend(edges)
        src = gate.load(os.environ["BKG"])["graph"]["sources"]
        raw = project_gold(
            g,
            u,
            release=src["release"],
            overlays=src["overlays"] + [digest(canonical([policy, pins]))],
        )
        g, u = read_gold(raw, digest(raw))
        program = compile_training(g, u)
        port = program["ports"]["equipment_training"]
        require(
            port["progression"] == pins["program"]
            and port["alternatives"] == pins["window_program"],
            "prior companion",
        )
        require(
            observed(port, choices) == oracle and len(port["items"]) == 51,
            "transfer mismatch",
        )
        with open(os.environ["GTINDEX"]) as stream:
            ids = {r["id"] for r in csv.DictReader(stream)}
        sources = {e[k] for e in edges for k in ("subject", "object")}
        require(sources <= ids, sorted(sources - ids))
        previous, _ = check_programs(
            g, u, gate.load(here.parent / "graph_composition/summary.json")["programs"]
        )
        scopes = port["scopes"]
        stats = dict(
            prior=len(previous),
            initial=sum(s["phase"] == "initial" for s in scopes.values()),
            joining=sum(s["phase"] == "joining" for s in scopes.values()),
            options=sum(s["phase"] == "choice" for s in scopes.values()),
            weapons=sum(s["kind"] == "weapon" for s in port["items"].values()),
            armor=sum(s["kind"] == "armor" for s in port["items"].values()),
            coordinates=len(oracle) * len(port["items"]),
            controls=len(controls),
            transfer=len(ranks["ports"]["progression"]["tracks"]) - len(controls),
            refused=negatives(g, ranks, menu),
        )
        require(
            stats
            == dict(
                prior=174,
                initial=12,
                joining=12,
                options=2,
                weapons=38,
                armor=13,
                coordinates=1326,
                controls=2,
                transfer=10,
                refused=160,
            ),
            ("coverage", stats),
        )
        require(
            gate.digest(compiler) == frozen
            and program == compile_training(g, u)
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
            memberships=sum(map(len, oracle.values())),
        )
        (out / "program.json").write_bytes(payload)
        (out / "projection.gold").write_bytes(raw)
        (out / "summary.json").write_bytes(canonical(summary) + b"\n")
        return stats

    with gate.experiment(
        "h4-rank-equipment-training",
        here / "plan.json",
        here.parent / "rank_alternative_change_worker/summary.json",
        dict(construction="equipment_training"),
        freeze(),
        construct=construct,
    ) as receipt:
        print(receipt.stem, gate.load(receipt)["measurements"])


if __name__ == "__main__":
    run(Path(sys.argv[1]).resolve())
