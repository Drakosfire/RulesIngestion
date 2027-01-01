"""Compare installed class grant paths with independently proved eligibility."""

import csv
import os
import shutil
import sys
from pathlib import Path
import gate
from semantic_lifting.reviewed import digest, canonical, require
from semantic_lifting.gold_space import read_gold
from ..rank_casting_worker.study import (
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
original = Path(os.environ["COT"])


def freeze():
    bundle = live / "attack_bundle"
    return dict(
        earlier(),
        offsets_index=gate.digest(os.environ["COI"]),
        offsets_trace=gate.digest(Path(os.environ["COT"]) / "observed.json"),
        offsets_study=gate.digest(prior / "study.py"),
        offsets_host=gate.digest(prior / "host.py"),
        offsets_readers=digest(canonical(candidate())),
        permissions_reader=gate.digest(engine / "src/bin/attacks/permissions.rs"),
        class_adapter=gate.digest(live / "combat_cast.py"),
        serving_adapter=gate.digest(live / "attack_worker.py"),
        source_artifacts=digest(
            canonical(
                {
                    name: gate.digest(bundle / (name + ".json"))
                    for name in (
                        "permissions",
                        "binding",
                        "catalog",
                        "saves",
                        "roll_grants",
                        "progression",
                        "ranked_offsets",
                    )
                }
            )
        ),
    )


def run(out):
    pins = freeze()

    def construct():
        strong = gate.load(prior / "summary.json")
        source = gate.load(prior.parent / "rank_casting/summary.json")
        bundle = live / "attack_bundle"
        require(__debug__ and not os.getenv("PYTHONOPTIMIZE"), "assertions required")
        require(
            candidate() == strong["readers"]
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
        with open(os.environ["COI"]) as f:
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
            legacy == gate.load(original / "observed.json") and result["menu"] == items,
            "trace drift",
        )
        stats = result["stats"]
        stats.update(prior=len(rows), members=lists["membership"])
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
        "h4-rank-casting-sources",
        here / "plan.json",
        prior / "summary.json",
        dict(construction="class_source_comparison"),
        pins,
        construct=construct,
    ) as receipt:
        print(receipt.stem, gate.load(receipt)["measurements"])


if __name__ == "__main__":
    run(Path(sys.argv[1]).resolve())
