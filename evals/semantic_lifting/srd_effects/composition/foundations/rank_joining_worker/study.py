"""Verify the same training resolver on single-track and ordered histories."""

import os
from pathlib import Path
import sys
import gate
from semantic_lifting.reviewed import require, canonical, digest
from semantic_lifting.gold_space import read_gold
from semantic_lifting.first_level import Space
from semantic_lifting.rank_joining import compile_joining
from ..rank_entry_worker.study import worker_replay
from ..rank_skill_worker.study import reference
from ..rank_joining_training.study import freeze as previous, reference as printed

here = Path(__file__).resolve().parent
host = Path(os.environ["JHOST"])


def freeze():
    return dict(
        previous(),
        joining=gate.digest(os.environ["JTPROGRAM"]),
        joining_graph=gate.digest(os.environ["JTG"]),
        joining_compiler=gate.digest("semantic_lifting/rank_joining.py"),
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
        g, _ = read_gold(Path(os.environ["JTG"]).read_bytes(), pins["joining_graph"])
        require(
            digest(canonical(compile_joining(g))) == pins["joining"], "stale program"
        )
        base = dict(reference(g), tools=Space(g.nodes).tools)
        engine = Path(os.environ["E"])

        def readers():
            return {
                k: gate.digest(engine / "src/bin" / k)
                for k in [
                    "attacks.rs",
                    "attacks/grants.rs",
                    "attacks/elections.rs",
                    "attacks/skills.rs",
                    "attacks/progression.rs",
                    "attacks/acquisition.rs",
                    "attacks/branches.rs",
                ]
            }

        before = readers()
        out.mkdir()
        legacy = out / "legacy"
        legacy.mkdir()
        (legacy / "reference.json").write_bytes(canonical(base))
        prior = worker_replay(
            legacy,
            engine,
            out.parent / "mixed-history-engine",
            Path(os.environ["GKHOST"]),
            os.environ["RCPROGRAM"],
            here.parent / "rank_grant_worker/host.py",
            dict(prior_program=pins["program"]),
        )
        expected = gate.load(here.parent / "rank_grant_worker/summary.json")
        require(
            prior == {k: expected[k] for k in ("trace", "stats")},
            "legacy trace mismatch",
        )
        names = {v[0]: k for k, v in base["axes"].items()} | {
            v: k for k, v in base["tools"].items()
        }
        entries = {}
        for track, groups in printed(g, base).items():
            slots = []
            for fixed, labels in groups:
                allowed = sorted(names[s] for s in labels)
                kind = (
                    "tools"
                    if fixed
                    else "skill"
                    if allowed[0] in base["axes"]
                    else "instrument"
                )
                slots.append([track + "_multiclass/" + kind, allowed, fixed])
            entries[track] = sorted(slots)
        (out / "reference.json").write_bytes(canonical(dict(base, entries=entries)))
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
        stats["prior"] = prior["stats"]["choices"]
        require(
            stats
            == dict(
                prior=26235,
                singles=240,
                pairs=25080,
                returns=132,
                triples=1320,
                controls=2,
                transfer=10,
                refused=17,
                electives=1,
            ),
            "coverage",
        )
        require(before == readers() and pins == freeze(), "release drift")
        result.update(legacy=prior["trace"], readers=before)
        (out / "summary.json").write_bytes(canonical(result) + b"\n")
        return stats

    with gate.experiment(
        "h4-rank-joining-worker",
        here / "plan.json",
        here.parent / "rank_joining_training/summary.json",
        dict(construction="joining_worker"),
        pins,
        construct=construct,
    ) as r:
        print(r.stem, gate.load(r)["measurements"])


if __name__ == "__main__":
    run(Path(sys.argv[1]).resolve())
