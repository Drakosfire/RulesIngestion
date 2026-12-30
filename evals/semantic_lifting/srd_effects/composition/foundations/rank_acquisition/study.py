"""Recompile sealed advancement coordinates and compare reported acquisition histories."""

import csv
import os
from pathlib import Path
import sys
import gate
from semantic_lifting.reviewed import canonical, require
from ..rank_entry.source import printed
from ..rank_entry_worker.study import worker_replay
from ..rank_gain_history.study import compilation, freeze as previous
from ..advancement.source import controls
from ..components.study import spans

here = Path(__file__).resolve().parent
host = Path(os.environ["ORHOST"])


def freeze():
    return dict(
        previous(),
        after=gate.digest(os.environ["ORI"]),
        entry=gate.digest("semantic_lifting/rank_entry.py"),
        progression=gate.digest("semantic_lifting/progression.py"),
    )


def run(out):
    pins = freeze()

    def construct():
        require(__debug__ and not os.getenv("PYTHONOPTIMIZE"), "assertions required")
        require(
            gate.digest(host / "apps/live_control_server/services/attack_worker.py")
            == pins["adapter"],
            "adapter drift",
        )
        growth, _ = compilation(pins)
        engine = Path(os.environ["E"])
        with open(os.environ["ORI"]) as stream:
            owners = {
                r["id"]: r["source_title"]
                for r in csv.DictReader(stream)
                if r["source_family"] == "class"
            }
        printed_rules = printed(os.environ["SRD"])
        require(
            len(owners) == 12 and set(owners.values()) == set(printed_rules),
            "class coverage",
        )
        data = controls(spans(os.environ["SRD"]))
        (total,) = [v for v in data.values() if v["mode"] == "total"]
        reference = dict(
            growth=growth,
            bonus=[int(pb) for _, _, pb in total["rows"]],
            rules={k: printed_rules[v] for k, v in owners.items()},
        )
        out.mkdir()
        (out / "reference.json").write_bytes(canonical(reference))

        def readers():
            return {
                name: gate.digest(engine / "src/bin/attacks" / name)
                for name in ["progression.rs", "acquisition.rs"]
            }

        before = readers()
        result = worker_replay(
            out,
            engine,
            out.parent / "acquisition-engine",
            host,
            os.environ["RCPROGRAM"],
            here / "host.py",
            dict(prior_program=pins["program"]),
        )
        stats = result["stats"]
        require(
            stats
            == dict(
                single=240,
                pairs=25080,
                interleaved=25080,
                thresholds=4224,
                triples=1320,
                unknown=132,
                refused=14,
                prior=240,
                transfer=10,
            ),
            "coverage",
        )
        require(before == readers() and pins == freeze(), "release changed")
        result.update(readers=before)
        (out / "summary.json").write_bytes(canonical(result) + b"\n")
        return stats

    with gate.experiment(
        "h4-rank-acquisition",
        here / "plan.json",
        here.parent / "rank_gain_history/summary.json",
        dict(construction="acquisition"),
        pins,
        construct=construct,
    ) as r:
        print(r.stem, gate.load(r)["measurements"])


if __name__ == "__main__":
    run(Path(sys.argv[1]).resolve())
