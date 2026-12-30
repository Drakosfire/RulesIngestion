"""Compare earned selections and independent exchanges on the installed worker."""

from pathlib import Path
import os
import shutil
import subprocess
import sys
import gate
from semantic_lifting.gold_space import read_gold
from semantic_lifting.rank_equipment import compile_training
from semantic_lifting.reviewed import canonical, digest, require
from ..rank_mastery_domains.study import freeze as baseline
from ..rank_mastery_domains.reference import expectations
from ..rank_equipment_worker.study import readers as base_readers
from semantic_lifting.rank_mastery_domains import compile_domains
from ..rank_equipment_training.reference import reference
from ..rank_entry_worker.study import worker_replay
from ..graph_composition.study import check_programs

here = Path(__file__).resolve().parent
engine = Path(os.environ["E"])
previous = Path(os.environ["FCOLD"])
host = Path(os.environ["LRHOST"])


def freeze():
    return dict(
        baseline(),
        ranked_program=gate.digest(os.environ["GMPROGRAM"]),
        ranked_graph=gate.digest(os.environ["GMGRAPH"]),
        ranked_reference=gate.digest(here.parent / "rank_mastery_domains/reference.py"),
        ranked_compiler=gate.digest("semantic_lifting/rank_mastery_domains.py"),
        training_reader=digest(
            subprocess.check_output(
                ["git", "show", "819731e:src/bin/attacks/equipment_training.rs"],
                cwd=engine,
            )
        ),
        legacy_table=gate.digest(Path(os.environ["AB"]) / "binding.json"),
    )


def readers():
    k = "attacks/ranked_selection.rs"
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
        g, u = read_gold(Path(os.environ["GMGRAPH"]).read_bytes(), pins["ranked_graph"])
        program = compile_domains(g, u)
        require(digest(canonical(program)) == pins["ranked_program"], "selection drift")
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
        domains = {
            k: [
                lim,
                changes,
                sorted(ids[i] for i in start),
                sorted(ids[i] for i in expanded),
                gate,
            ]
            for k, (lim, changes, start, expanded, gate) in expectations().items()
        }
        prior = gate.load(Path(os.environ["AB"]) / "binding.json")["selection"]
        (out / "mastery.json").write_bytes(
            canonical(dict(domains=domains, legacy=prior))
        )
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
            prior == gate.load(Path(os.environ["GTOUT"]) / "observed.json"),
            "earlier worker drift",
        )
        stats = result["stats"]
        stats.update(prior=len(rows))
        require(
            stats["ranks"] == 100
            and stats["members"] == 3220
            and stats["mixed"] == 25080
            and stats["prior"] == 174
            and stats["legacy"] == 161
            and stats["overlaps"] > 0
            and stats["changes"] >= 100
            and stats["refused"] > 100,
            ("coverage", stats),
        )
        require(before == readers() and pins == freeze(), "reader drift")
        result.update(legacy=prior["trace"], readers=before)
        (out / "summary.json").write_bytes(canonical(result) + b"\n")
        return stats

    with gate.experiment(
        "h4-rank-mastery-worker",
        here / "plan.json",
        here.parent / "rank_mastery_domains/summary.json",
        dict(construction="ranked_worker"),
        pins,
        construct=construct,
    ) as receipt:
        print(receipt.stem, gate.load(receipt)["measurements"])


if __name__ == "__main__":
    run(Path(sys.argv[1]).resolve())
