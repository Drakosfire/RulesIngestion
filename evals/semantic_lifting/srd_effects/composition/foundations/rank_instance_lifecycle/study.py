"""Compare the joined instance lifecycle against the complete heading population."""

import csv
import os
import sys
from pathlib import Path

import gate
from semantic_lifting import rank_instance_lifecycle
from semantic_lifting.gold_space import read_gold, project_gold
from semantic_lifting.reviewed import Slice, Review, canonical, digest, require
from semantic_lifting.rank_payments import compile_payments
from ..graph_composition.study import check_programs
from . import overlay

here = Path(__file__).resolve().parent
compile_lifecycle = rank_instance_lifecycle.compile_lifecycle


def freeze():
    r = Path(os.environ["R"])
    f = r / os.environ["F"]
    d = Path(os.environ["LWD"])
    e = Path(os.environ["E"])
    paths = dict(
        gold=d / "projection.gold",
        capacity=d / "program.json",
        compiler=r / "semantic_lifting/rank_instance_limits.py",
        recipient=Path(os.environ["QWD"]) / "program.json",
        reader=e / "src/bin/attacks/instance_limits.rs",
        prior=f / "graph_composition/summary.json",
        catalog=os.environ["LTI"],
        payment=os.environ["ATCTRL"],
        book=os.environ["SRD"],
        columns=f / "rank_attunement/reader.py",
        progression=Path(os.environ["QWB"]) / "progression.json",
    )
    return {k: gate.digest(p) for k, p in paths.items()}


def implementation():
    return {
        k: gate.digest(m.__file__)
        for k, m in dict(compiler=rank_instance_lifecycle, overlay=overlay).items()
    }


def verify(g, units, ids):
    program = compile_lifecycle(g, units)
    port = program["ports"]["instance_lifecycle"]
    require(
        port["interval"]
        == dict(
            minutes=60,
            minimum_start=1,
            interruptions=["casts_non_cantrip", "rolls_initiative", "takes_damage"],
        ),
        "clock",
    )
    require(
        port["begin"]
        == dict(contact=True, exclusive=True, distinct=True, fail_on_interrupt=True)
        and port["inspect"] == dict(reveals_block=False),
        "start",
    )
    require(
        port["end"]
        == dict(
            death=True,
            prerequisite=True,
            replacement="another_creature_attunes",
            separation=dict(over_feet=100, at_least_minutes=1440),
            release=dict(focused=True, blocked=True),
        ),
        "ending",
    )
    rows = [e for e in g.edges if e["predicate"] == "item_requirement_evidence"]
    require(
        {e["subject"] for e in rows} == ids
        and port["bindings"].keys()
        == {e["subject"] for e in rows if e["state"] != "no_header_requirement"},
        "heading coverage",
    )
    return program


def negatives(g, units, additions):
    def refuse(edges, texts=units):
        try:
            rank_instance_lifecycle.lower(
                Slice(g.nodes, edges, g.evidence), texts, overlay.ROOT
            )
        except Review:
            return 1
        raise AssertionError("lost authority")

    n = refuse(g.edges, units | {overlay.ENDING: "other"})
    for e in additions:
        n += refuse(g.edges + [e])
        n += refuse([x for x in g.edges if x is not e])
    for e in g.edges:
        if e["predicate"] == "located_by" and e["subject"] in (
            overlay.EARLY,
            overlay.LATE,
            overlay.BOTH,
        ):
            n += refuse([x for x in g.edges if x is not e])
    return n


def run(out):
    pins = freeze()

    def construct():
        out.mkdir()
        file = Path(os.environ["LWD"]) / "projection.gold"
        g, units = read_gold(file.read_bytes(), pins["gold"])
        sources = gate.load(file)["graph"]["sources"]
        with open(os.environ["LTI"]) as f:
            ids = [
                r["id"] for r in csv.DictReader(f) if r["source_family"] == "magic item"
            ]
        require(len(ids) == len(set(ids)) == 258, "catalog")
        parts = overlay.pages(os.environ["SRD"])
        recovered = overlay.recover(g, units, pins["book"], parts)
        controls = {"magic_amulet_health", "magic_bag_holding", "magic_staff_healing"}
        roles = {"recipient_fact", "recipient_requirement", "item_requirement_evidence"}
        trial = Slice(
            g.nodes,
            [
                e
                for e in g.edges
                if e["predicate"] not in roles or e["subject"] in controls
            ],
            g.evidence,
        )
        additions = overlay.settle(trial, units)
        first = verify(trial, units, controls)["ports"]["instance_lifecycle"]
        require(
            first["bindings"].keys() == controls - {"magic_bag_holding"}, "controls"
        )
        n = negatives(trial, units, additions)
        frozen = implementation()
        require(overlay.settle(g, units) == additions, "policy drift")
        additions = recovered + additions
        raw = project_gold(
            g,
            units,
            release=sources["release"],
            overlays=sources["overlays"] + [digest(canonical(additions))],
        )
        reopened, units = read_gold(raw, digest(raw))
        program = verify(reopened, units, set(ids))
        port = program["ports"]["instance_lifecycle"]
        prior_limits = rank_instance_lifecycle.compile_limits(reopened, units)
        require(
            digest(canonical(prior_limits)) == port["capacity"] == pins["capacity"]
            and prior_limits["ports"]["instance_limits"]["inputs"]
            == dict(progression=pins["progression"], recipients=pins["recipient"]),
            "input parity",
        )
        require(
            all(port["bindings"].get(k) == v for k, v in first["bindings"].items()),
            "control drift",
        )
        prior, _ = check_programs(
            reopened,
            units,
            gate.load(here.parent / "graph_composition/summary.json")["programs"],
        )
        require(
            digest(canonical(compile_payments(reopened, units))) == pins["payment"],
            "payment drift",
        )
        stats = dict(
            headers=len(ids),
            prior=len(prior),
            bindings=len(port["bindings"]),
            omitted=len(ids) - len(port["bindings"]),
            pages=len(parts),
            endings=len(port["end"]),
            interruptions=len(port["interval"]["interruptions"]),
            transfer=len(set(ids) - controls),
            negative=n,
        )
        require(
            tuple(stats.values()) == (258, 174, 140, 118, 2, 5, 3, 255, 23),
            "coverage drift",
        )
        require(implementation() == frozen and freeze() == pins, "input drift")
        report = dict(
            stats=stats,
            freeze=frozen,
            graph=digest(raw),
            program=digest(canonical(program)),
            relations=digest(canonical(additions)),
            controls=sorted(controls),
        )
        for name, data in [
            ("projection.gold", raw),
            ("program.json", canonical(program)),
            ("relations.json", canonical(additions)),
            ("summary.json", canonical(report) + b"\n"),
        ]:
            (out / name).write_bytes(data)
        return stats

    with gate.experiment(
        "h4-rank-instance-lifecycle",
        here / "plan.json",
        here.parent / "rank_instance_worker/summary.json",
        dict(bond="compiled"),
        pins,
        construct=construct,
    ) as receipt:
        print(receipt.stem, gate.load(receipt)["measurements"])


if __name__ == "__main__":
    run(Path(sys.argv[1]).resolve())
