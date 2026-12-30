"""Compare composed item training against independent printed sources."""

from pathlib import Path
import os
import shutil
import subprocess
import sys
import gate
from semantic_lifting.gold_space import read_gold
from semantic_lifting.rank_equipment import compile_training
from semantic_lifting.reviewed import canonical, digest, require
from ..rank_equipment_training.study import freeze as baseline, readers as base_readers
from ..rank_equipment_training.reference import reference
from ..rank_entry_worker.study import worker_replay
from ..graph_composition.study import check_programs

here = Path(__file__).resolve().parent
engine = Path(os.environ["E"])
previous = Path(os.environ["FCOLD"])
host = Path(os.environ["LRHOST"])


def freeze():
    pins = baseline()
    pins["window_reader"] = digest(
        subprocess.check_output(
            ["git", "show", "ad1d906:src/bin/attacks/alternatives.rs"], cwd=engine
        )
    )
    return dict(
        pins,
        equipment_training_compiler=gate.digest("semantic_lifting/rank_equipment.py"),
        equipment_training_program=gate.digest(os.environ["GTPROGRAM"]),
        equipment_training_graph=gate.digest(os.environ["GTGRAPH"]),
        equipment_reference=gate.digest(
            here.parent / "rank_equipment_training/reference.py"
        ),
    )


def readers():
    k = "attacks/equipment_training.rs"
    return {**base_readers(), k: gate.digest(engine / "src/bin" / k)}


def run(out):
    pins = freeze()

    def construct():
        require(
            __debug__
            and not os.getenv("PYTHONOPTIMIZE")
            and gate.digest(host / "apps/live_control_server/services/attack_worker.py")
            == pins["adapter"],
            "adapter",
        )
        before = readers()
        g, u = read_gold(
            Path(os.environ["GTGRAPH"]).read_bytes(), pins["equipment_training_graph"]
        )
        compiled = compile_training(g, u)
        port = compiled["ports"]["equipment_training"]
        require(
            digest(canonical(compiled)) == pins["equipment_training_program"]
            and port["alternatives"] == pins["window_program"]
            and port["progression"]
            == pins["program"]
            == gate.digest(os.environ["RCPROGRAM"]),
            "program drift",
        )
        rows, _ = check_programs(
            g, u, gate.load(here.parent / "graph_composition/summary.json")["programs"]
        )
        out.mkdir()
        ids = {item["label"]: key for key, item in port["items"].items()}
        require(len(ids) == 51, "item names")
        expected = [
            [track, role, sorted(ids[label] for label in names)]
            for (track, role), names in sorted(reference().items())
        ]
        (out / "oracle.json").write_bytes(canonical(expected))
        for name in ("expected.json", "book.json"):
            shutil.copyfile(previous / name, out / name)
        result = worker_replay(
            out,
            engine,
            out.parent / "mixed-history-engine",
            host,
            os.environ["RCPROGRAM"],
            here / "host.py",
            dict(prior_program=pins["program"]),
        )
        prior = result.pop("legacy")
        require(
            prior == gate.load(Path(os.environ["GTOLD"]) / "observed.json"),
            "earlier worker drift",
        )
        stats = result["stats"]
        stats.update(prior=len(rows))
        require(
            stats["single"] == 240
            and stats["pairs"] == 25080
            and stats["prior"] == 174
            and stats["overlaps"] > 0
            and stats["options"] == 3420
            and stats["unresolved"] == 1710
            and stats["refused"] >= 12,
            ("coverage", stats),
        )
        require(before == readers() and pins == freeze(), "reader drift")
        result.update(legacy=prior["trace"], readers=before)
        (out / "summary.json").write_bytes(canonical(result) + b"\n")
        return stats

    with gate.experiment(
        "h4-rank-equipment-worker",
        here / "plan.json",
        here.parent / "rank_equipment_training/summary.json",
        dict(construction="equipment_worker"),
        pins,
        construct=construct,
    ) as receipt:
        print(receipt.stem, gate.load(receipt)["measurements"])


if __name__ == "__main__":
    run(Path(sys.argv[1]).resolve())
