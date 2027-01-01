"""Compare the joined capacity contract against the complete heading population."""

import csv
import os
import sys
from pathlib import Path

import gate
from semantic_lifting import rank_instance_limits
from semantic_lifting.gold_space import read_gold, project_gold
from semantic_lifting.reviewed import Slice, Review, canonical, digest, require
from semantic_lifting.rank_payments import compile_payments
from ..graph_composition.study import check_programs
from . import overlay

here = Path(__file__).resolve().parent
compile_limits = rank_instance_limits.compile_limits


def freeze():
    r = Path(os.environ["R"])
    f = r / os.environ["F"]
    d = Path(os.environ["QWD"])
    e = Path(os.environ["E"])
    paths = dict(
        gold=d / "projection.gold",
        program=d / "program.json",
        compiler=r / "semantic_lifting/rank_qualification.py",
        branches=r / "semantic_lifting/rank_branches.py",
        progression=r / "semantic_lifting/progression.py",
        recipient=f / "rank_qualification/summary.json",
        reader=e / "src/lifecycle/subscriptions/life/applicability/recipients.rs",
        branch_reader=e / "src/bin/attacks/branches.rs",
        ranks=Path(os.environ["QWB"]) / "progression.json",
        catalog=os.environ["LCI"],
        prior=f / "graph_composition/summary.json",
        payment=os.environ["ATCTRL"],
    )
    return {k: gate.digest(p) for k, p in paths.items()}


def implementation():
    return {
        k: gate.digest(m.__file__)
        for k, m in dict(compiler=rank_instance_limits, overlay=overlay).items()
    }


def verify(g, units, ids):
    program = compile_limits(g, units)
    port = program["ports"]["instance_limits"]
    require((port["total"], port["per_definition"]) == (3, 1), "limits")
    require(
        port["overrides"]
        == [
            dict(
                source="thief_attunement",
                track="rogue",
                branch="thief",
                anchor="64@63,416",
                rank=13,
                total=4,
            )
        ],
        "branch override",
    )
    rows = [e for e in g.edges if e["predicate"] == "item_requirement_evidence"]
    require({e["subject"] for e in rows} == ids, "missing header")
    needed = {e["subject"] for e in rows if e["state"] in ("required", "restricted")}
    require(needed == port["bindings"].keys(), "wrong limit scope")
    return program


def negatives(g, units, changes):
    base, special = changes
    ranks = rank_instance_limits.compile_ranks(g)["ports"]["progression"]
    routes = rank_instance_limits.compile_qualification(g, units)["ports"][
        "recipient_requirements"
    ]["routes"]

    def refuse(nodes=g.nodes, edges=g.edges, texts=units):
        try:
            rank_instance_limits.lower(
                Slice(nodes, edges, g.evidence), texts, ranks, routes
            )
        except Review:
            return 1
        raise AssertionError("unverified limits")

    n = 0
    for row in changes:
        n += refuse(edges=g.edges + [row])
        n += refuse(edges=[e for e in g.edges if e is not row])
        key = row["subject"]
        ref = sorted(g.links(key, "supported_by"))[0]
        n += refuse(texts=units | {ref: "changed"})
        n += refuse(
            nodes=g.nodes | {key: g.nodes[key] | {"mechanics": {row["total"]: 9}}}
        )
    event = next(
        e
        for e in g.edges
        if e["subject"] == special["subject"]
        and e["predicate"] == "feature_evidence_for"
    )
    for edge, update in [
        (base, dict(total=base["per_definition"])),
        (special, dict(object=base["object"])),
        (event, dict(object="rogue")),
        (event, dict(rank=1)),
    ]:
        n += refuse(edges=[e | update if e is edge else e for e in g.edges])
    return n


def run(out):
    pins = freeze()

    def construct():
        out.mkdir()
        file = Path(os.environ["QWD"]) / "projection.gold"
        g, units = read_gold(file.read_bytes(), pins["gold"])
        sources = gate.load(file)["graph"]["sources"]
        with open(os.environ["LCI"]) as f:
            ids = [
                r["id"] for r in csv.DictReader(f) if r["source_family"] == "magic item"
            ]
        require(len(ids) == len(set(ids)) == 258, "catalog")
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
        first = verify(trial, units, controls)["ports"]["instance_limits"]
        require(
            first["bindings"].keys() == controls - {"magic_bag_holding"}, "controls"
        )
        n = negatives(trial, units, additions)
        frozen = implementation()
        require(overlay.settle(g, units) == additions, "policy drift")
        raw = project_gold(
            g,
            units,
            release=sources["release"],
            overlays=sources["overlays"] + [digest(canonical(additions))],
        )
        reopened, units = read_gold(raw, digest(raw))
        program = verify(reopened, units, set(ids))
        port = program["ports"]["instance_limits"]
        require(
            port["inputs"]
            == dict(progression=pins["ranks"], recipients=pins["program"]),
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
        tracks = gate.load(Path(os.environ["QWB"]) / "progression.json")["ports"][
            "progression"
        ]["tracks"]
        stats = dict(
            headers=len(ids),
            prior=len(prior),
            bindings=len(port["bindings"]),
            omitted=len(ids) - len(port["bindings"]),
            exception=len(port["overrides"]),
            tracks=len(tracks),
            transfer=len(set(ids) - controls),
            negative=n,
        )
        require(
            tuple(stats.values()) == (258, 174, 140, 118, 1, 12, 255, 12),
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
        "h4-rank-instance-limits",
        here / "plan.json",
        here.parent / "rank_qualification_worker/summary.json",
        dict(limits="compiled"),
        pins,
        construct=construct,
    ) as receipt:
        print(receipt.stem, gate.load(receipt)["measurements"])


if __name__ == "__main__":
    run(Path(sys.argv[1]).resolve())
