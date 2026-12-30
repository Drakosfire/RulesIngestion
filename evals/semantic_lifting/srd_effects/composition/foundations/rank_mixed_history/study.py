"""Replay score changes, entry comparisons and growth on the same earned chronology."""

import csv
import os
from pathlib import Path
import sys
import gate
from semantic_lifting.reviewed import canonical, require
from ..rank_entry.source import printed
from ..rank_entry_worker.study import worker_replay
from ..rank_gain_history.study import compilation
from ..rank_mixed_awards.study import freeze as previous
from ..advancement.source import controls
from ..components.study import spans

here = Path(__file__).resolve().parent
host = Path(os.environ["MYHOST"])


def freeze():
    return dict(
        previous(),
        award_index=gate.digest(os.environ["MYI"]),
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
        with open(os.environ["MYI"]) as stream:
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
                for name in [
                    "progression.rs",
                    "acquisition.rs",
                    "branches.rs",
                    "elections.rs",
                    "growth.rs",
                    "advances.rs",
                ]
            }

        before = readers()
        old = here.parent / "rank_gain_history"
        legacy = out / "legacy"
        legacy.mkdir()
        (legacy / "reference.json").write_bytes(canonical(growth))
        prior = worker_replay(
            legacy,
            engine,
            out.parent / "mixed-history-engine",
            Path(os.environ["HDHOST"]),
            os.environ["RCPROGRAM"],
            old / "host.py",
            dict(prior_program=pins["program"]),
        )
        expected = gate.load(old / "summary.json")
        require(
            prior == {key: expected[key] for key in ("trace", "stats")},
            "legacy score and gain trace",
        )
        result = worker_replay(
            out,
            engine,
            out.parent / "mixed-history-engine",
            host,
            os.environ["RCPROGRAM"],
            here / "host.py",
            dict(prior_program=pins["program"]),
        )
        stats = result["stats"]
        stats["prior"] = prior["stats"]["ranks"]
        require(
            stats
            == dict(
                prior=240,
                pairs=25080,
                returns=132,
                triples=1320,
                controls=2,
                transfer=10,
                refused=10,
            ),
            "coverage",
        )
        result["legacy"] = prior["trace"]
        require(before == readers() and pins == freeze(), "release changed")
        result.update(readers=before)
        (out / "summary.json").write_bytes(canonical(result) + b"\n")
        return stats

    with gate.experiment(
        "h4-rank-mixed-history",
        here / "plan.json",
        here.parent / "rank_mixed_awards/summary.json",
        dict(construction="mixed_history"),
        pins,
        construct=construct,
    ) as r:
        print(r.stem, gate.load(r)["measurements"])


if __name__ == "__main__":
    run(Path(sys.argv[1]).resolve())
