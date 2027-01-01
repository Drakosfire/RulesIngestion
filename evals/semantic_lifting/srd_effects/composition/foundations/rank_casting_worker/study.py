"""Compare the installed worker with the frozen printed source controls."""

import csv
import os
import shutil
import subprocess
from pathlib import Path
import sys
import gate
from semantic_lifting.gold_space import read_gold
from semantic_lifting.rank_casting import compile_casting
from semantic_lifting.reviewed import canonical, digest, require
from ..rank_casting.study import (
    engine,
    freeze as earlier,
    here as prior,
    readers,
    scope,
)
from ..rank_casting.reference import printed, cases, expected
from ..rank_selections.oracle import compare
from ..rank_entry_worker.study import worker_replay
from ..rank_mastery_worker.study import host
from ..graph_composition.study import check_programs

here = Path(__file__).resolve().parent
original = Path(os.environ["ORTRACE"])


def freeze():
    return dict(
        earlier(),
        casting_program=gate.digest(os.environ["CSPROGRAM"]),
        casting_compiler=gate.digest("semantic_lifting/rank_casting.py"),
        casting_source=gate.digest(prior / "reference.py"),
        casting_index=gate.digest(os.environ["CWI"]),
        previous_host=gate.digest(prior.parent / "rank_option_revisions/host.py"),
        prior_reader=digest(
            subprocess.check_output(
                [
                    "git",
                    "show",
                    "aa55e1bdf36786d492a9fe376267bce43f986c74:src/bin/attacks/progression.rs",
                ],
                cwd=engine,
            )
        ),
        prior_dispatcher=digest(
            subprocess.check_output(
                [
                    "git",
                    "show",
                    "aa55e1bdf36786d492a9fe376267bce43f986c74:src/bin/attacks.rs",
                ],
                cwd=engine,
            )
        ),
    )


def candidate():
    return readers() | {
        "attacks/offsets.rs": gate.digest(engine / "src/bin/attacks/offsets.rs")
    }


def examples(axes, classes, bonuses):
    def one(kind, rows, scores):
        values = {}
        for owner, _ in rows:
            if owner not in axes:
                continue
            axis = axes[owner]
            result = None
            if axis in scores:
                subset = {owner: axis}
                result = expected(subset, bonuses, rows, scores)[owner]
                result.pop("axis")
            values[owner] = dict(axis=axis, values=result)
        return kind, rows, scores, values

    controls = ["cleric", "wizard"]
    for owner in controls + sorted(set(axes) - set(controls)):
        for rank in range(1, 21):
            for score in range(1, 31):
                yield one("scores", [(owner, rank)], {axes[owner]: score})
    values = {k: 8 + 5 * i for i, k in enumerate(sorted(set(axes.values())))}
    for kind, rows, _ in cases(classes):
        yield one(kind, rows, values)
    for owner in sorted(axes):
        yield one("partial", [(owner, 1)], {})
        for other in sorted(set(axes) - {owner}):
            yield one("partial", [(owner, 3), (other, 2)], {axes[other]: 14})
    yield one("partial", [(k, 2) for k in sorted(axes)], {"charisma": 13})


def run(out):
    pins = freeze()

    def construct():
        require(
            __debug__
            and not os.getenv("PYTHONOPTIMIZE")
            and gate.digest(host / "apps/live_control_server/services/attack_worker.py")
            == pins["adapter"],
            "host",
        )
        start = candidate()
        strong = gate.load(prior / "summary.json")
        g, u = read_gold(Path(os.environ["GMGRAPH"]).read_bytes(), pins["ranked_graph"])
        scope(g, u, pins)
        require(
            digest(canonical(compile_casting(g)))
            == pins["casting_program"]
            == strong["program"],
            "casting program",
        )
        with open(os.environ["CWI"]) as f:
            spells = sorted(r["id"] for r in csv.DictReader(f) if r["kind"] == "spell")
        lists, items = compare(
            g,
            gate.load(os.environ["RCPROGRAM"])["ports"]["progression"],
            os.environ["SRD"],
            spells,
        )
        require(
            lists == strong["selection"] and items == strong["items"], "list comparison"
        )
        rows, _ = check_programs(
            g, u, gate.load(here.parent / "graph_composition/summary.json")["programs"]
        )
        out.mkdir()
        axes, classes, bonuses = printed()
        (out / "cases.json").write_bytes(
            canonical(list(examples(axes, classes, bonuses)))
        )
        for name in ("book.json", "expected.json", "oracle.json", "mastery.json"):
            shutil.copyfile(original / name, out / name)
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
            legacy == gate.load(original / "observed.json"), "previous observations"
        )
        stats = result["stats"]
        stats.update(
            owners=len(axes),
            transfer=len(axes) - 2,
            prior=len(rows),
            members=lists["membership"],
        )
        require(
            result["trace"] == strong["trace"]
            and stats == strong["stats"] | dict(partial=65, refused=18, upgrades=1),
            stats,
        )
        require(start == candidate() and freeze() == pins, "input drift")
        result.update(
            legacy=legacy["trace"],
            readers=start,
            program=pins["casting_program"],
            cases=gate.digest(out / "cases.json"),
        )
        (out / "summary.json").write_bytes(canonical(result) + b"\n")
        return stats

    with gate.experiment(
        "h4-rank-casting-worker",
        here / "plan.json",
        prior / "summary.json",
        dict(construction="ranked_offsets"),
        pins,
        construct=construct,
    ) as receipt:
        print(receipt.stem, gate.load(receipt)["measurements"])


if __name__ == "__main__":
    run(Path(sys.argv[1]).resolve())
