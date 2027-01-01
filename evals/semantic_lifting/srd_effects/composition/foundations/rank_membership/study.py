"""Replay selection evidence through the installed member reader."""

import csv
import os
import shutil
import sys
import subprocess
from pathlib import Path
import gate
from semantic_lifting.reviewed import digest, canonical, require
from semantic_lifting.gold_space import read_gold
from ..rank_casting_sources.study import (
    freeze as earlier,
    here as prior,
    engine,
    candidate,
    host,
    scope,
    worker_replay,
    compare,
    check_programs,
)

here = Path(__file__).resolve().parent
live = Path(os.environ["COHOST"]) / "apps/live_control_server/services"
original = Path(os.environ["RMT"])


def freeze():
    pins = earlier()
    old = candidate()
    for name in ("attacks/progression.rs", "attacks/selection.rs"):
        old[name] = digest(
            subprocess.check_output(
                [
                    "git",
                    "show",
                    "73c340ee3a6fc49de2b9fefb3c72d747da8ff73b:src/bin/" + name,
                ],
                cwd=engine,
            )
        )
    pins.update(
        offsets_readers=digest(canonical(old)),
        selection_reader=old["attacks/selection.rs"],
        rank_selection_reader=old["attacks/selection.rs"],
    )
    return dict(
        pins,
        source_index=gate.digest(os.environ["RMI"]),
        source_trace=gate.digest(Path(os.environ["RMT"]) / "observed.json"),
        source_study=gate.digest(prior / "study.py"),
        source_transport=gate.digest(prior / "host.py"),
        capacity_reader=gate.digest(engine / "src/bin/attacks/capacity.rs"),
    )


def run(out):
    pins = freeze()

    def construct():
        baseline = gate.load(prior / "summary.json")
        strong = gate.load(prior.parent / "rank_casting_worker/summary.json")
        readers = candidate()
        source = gate.load(prior.parent / "rank_casting/summary.json")
        bundle = live / "attack_bundle"
        require(__debug__ and not os.getenv("PYTHONOPTIMIZE"), "assertions required")
        require(
            {k for k, v in readers.items() if strong["readers"].get(k) != v}
            == {"attacks/progression.rs", "attacks/selection.rs"}
            and gate.digest(bundle / "ranked_offsets.json") == strong["program"]
            and gate.digest(bundle / "progression.json") == pins["program"],
            "release drift",
        )
        require(
            gate.digest(host / "apps/live_control_server/services/attack_worker.py")
            == pins["adapter"]
            == pins["serving_adapter"],
            "transport",
        )
        g, u = read_gold(Path(os.environ["GMGRAPH"]).read_bytes(), pins["ranked_graph"])
        scope(g, u, pins)
        with open(os.environ["RMI"]) as f:
            spells = sorted(r["id"] for r in csv.DictReader(f) if r["kind"] == "spell")
        lists, items = compare(
            g,
            gate.load(bundle / "progression.json")["ports"]["progression"],
            os.environ["SRD"],
            spells,
        )
        require(lists == source["selection"] and items == source["items"], "selection")
        rows, _ = check_programs(
            g, u, gate.load(here.parent / "graph_composition/summary.json")["programs"]
        )
        out.mkdir()
        for name in (
            "cases.json",
            "book.json",
            "expected.json",
            "oracle.json",
            "mastery.json",
        ):
            shutil.copyfile(original / name, out / name)
        require(gate.digest(out / "cases.json") == strong["cases"], "case drift")
        result = worker_replay(
            out,
            engine,
            out.parent / "mixed-history-engine",
            host,
            os.environ["RCPROGRAM"],
            here / "host.py",
            dict(prior_program=pins["program"]),
        )
        legacy = result.pop("legacy")
        require(
            legacy == gate.load(original / "observed.json") and legacy["menu"] == items,
            "trace drift",
        )
        stats = legacy["stats"] | dict(prior=len(rows), members=lists["membership"])
        require(
            stats == baseline["stats"] and legacy["trace"] == baseline["trace"],
            "legacy results",
        )
        stats.update(result["stats"])
        require(
            stats["observed"] == stats["unobserved"] == stats["missing_score"] == 12508
            and stats["without_book"] == 2758
            and stats["full_menu"] == 54240
            and stats["excluded"] + stats["qualified"] == 7200
            and stats["mixed"] == 1064,
            "membership coverage",
        )
        stats.update(corrected=stats["beyond"], legacy_covered=stats["existing"])
        result.update(stats=stats, readers=readers)
        require(
            stats["prior"] == 174
            and stats["owners"] == 8
            and stats["ranks"] == 160
            and stats["pairs"] == 7200
            and stats["held"] == 140
            and stats["qualified"] == stats["existing"] + stats["missing"],
            stats,
        )
        require(freeze() == pins, "input drift")
        result["legacy"] = legacy["trace"]
        (out / "summary.json").write_bytes(canonical(result) + b"\n")
        return stats

    with gate.experiment(
        "h4-rank-membership",
        here / "plan.json",
        prior / "summary.json",
        dict(construction="source_membership"),
        pins,
        construct=construct,
    ) as receipt:
        print(receipt.stem, gate.load(receipt)["measurements"])


if __name__ == "__main__":
    run(Path(sys.argv[1]).resolve())
