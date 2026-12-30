"""Validate complete source observations without asserting a change event."""

import os
from pathlib import Path
import sys
import gate
from semantic_lifting.reviewed import require, canonical, digest
from semantic_lifting.gold_space import read_gold
from semantic_lifting.progression import compile_ranks
from ..rank_entry_worker.study import worker_replay
from ..rank_joining_worker.study import freeze as previous
from ..rank_selections.oracle import compare
from ..graph_composition.study import check_programs

here = Path(__file__).resolve().parent
host = Path(os.environ["LRHOST"])


def freeze():
    return dict(
        previous(),
        training_index=gate.digest(os.environ["LRI"]),
        lists=gate.digest(here.parent / "rank_selections/source.py"),
        comparison=gate.digest(here.parent / "rank_selections/summary.json"),
        policy=gate.digest(here.parent / "rank_change_worker/summary.json"),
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
        g, u = read_gold(Path(os.environ["JTG"]).read_bytes(), pins["joining_graph"])
        program = compile_ranks(g)
        require(
            digest(canonical(program))
            == pins["program"]
            == gate.digest(os.environ["RCPROGRAM"]),
            "program drift",
        )
        port = program["ports"]["progression"]
        rows, _ = check_programs(
            g, u, gate.load(here.parent / "graph_composition/summary.json")["programs"]
        )
        printed, trace = compare(
            g, port, os.environ["SRD"], port["selection"]["labels"].keys()
        )
        source = gate.load(here.parent / "rank_selections/summary.json")
        require(
            trace == source["trace"]
            and all(source["stats"][k] == v for k, v in printed.items()),
            "printed drift",
        )
        engine = Path(os.environ["E"])

        def readers():
            return {
                k: gate.digest(engine / "src/bin" / k)
                for k in [
                    "attacks.rs",
                    "attacks/capacity.rs",
                    "attacks/progression.rs",
                    "attacks/selection.rs",
                    "attacks/revisions.rs",
                ]
            }

        before = readers()
        out.mkdir()
        legacy = out / "legacy"
        legacy.mkdir()
        prior = worker_replay(
            legacy,
            engine,
            out.parent / "mixed-history-engine",
            Path(os.environ["CHHOST"]),
            os.environ["RCPROGRAM"],
            here.parent / "rank_change_worker/host.py",
            dict(prior_program=source["program"]),
        )
        policy = gate.load(here.parent / "rank_change_worker/summary.json")
        require(
            prior["trace"] == policy["trace"]
            and prior["prior"]["trace"] == trace
            and dict(prior["stats"], parity=prior["prior"]["stats"]["tiers"])
            == policy["stats"],
            "prior policy drift",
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
        stats["prior"] = len(rows)
        require(
            stats["prior"] == 174
            and stats["controls"] == 2
            and stats["transfer"] == 6
            and stats["limits"] == 160
            and stats["cantrips"] == printed["cantrip"]
            and stats["prepared"] == printed["ordinary"] + printed["collection"]
            and stats["excluded"] + stats["prepared"] == printed["tiers"]
            and stats["collection"] == printed["collection"]
            and stats["mixed"] == 152
            and stats["higher_mixed"] > 0
            and stats["refused"] > stats["excluded"],
            "coverage",
        )
        require(before == readers() and pins == freeze(), "release drift")
        result.update(readers=before, legacy=prior["trace"], printed=trace)
        (out / "summary.json").write_bytes(canonical(result) + b"\n")
        return stats

    with gate.experiment(
        "h4-rank-roster",
        here / "plan.json",
        here.parent / "rank_joining_worker/summary.json",
        dict(construction="roster"),
        pins,
        construct=construct,
    ) as r:
        print(r.stem, gate.load(r)["measurements"])


if __name__ == "__main__":
    run(Path(sys.argv[1]).resolve())
