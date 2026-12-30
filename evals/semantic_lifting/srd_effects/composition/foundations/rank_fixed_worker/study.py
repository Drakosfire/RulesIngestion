"""Check earned fixed additions and replay earlier ordinary list decisions."""

import os
import subprocess
from pathlib import Path
import sys
import gate
from semantic_lifting.reviewed import require, canonical, digest
from semantic_lifting.gold_space import read_gold
from semantic_lifting.progression import compile_ranks
from ..rank_entry_worker.study import worker_replay
from ..rank_fixed_grants.study import freeze as previous, printed as clauses
from semantic_lifting.rank_fixed import compile_fixed, fixed_links
from semantic_lifting.rank_free_changes import compile_free_changes
from ..rank_selections.oracle import compare
from ..graph_composition.study import check_programs

here = Path(__file__).resolve().parent
host = Path(os.environ["LRHOST"])


def freeze():
    return dict(
        previous(),
        previous_branches=digest(
            subprocess.check_output(
                [
                    "git",
                    "show",
                    "45344ed2bbf505b257b2d5a3f6ec1b5e34ea4167:src/bin/attacks/branches.rs",
                ],
                cwd=os.environ["E"],
            )
        ),
        fixed_reader=gate.digest(Path(os.environ["E"]) / "src/bin/attacks/fixed.rs"),
        fixed_compiler=gate.digest("semantic_lifting/rank_fixed.py"),
        fixed_graph=gate.digest(os.environ["LFG"]),
        fixed_program=gate.digest(os.environ["LFPROGRAM"]),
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
        g, u = read_gold(Path(os.environ["LFG"]).read_bytes(), pins["fixed_graph"])
        rules = compile_free_changes(g)
        require(digest(canonical(rules)) == pins["free_program"], "change proof")
        program = compile_ranks(g)
        require(
            digest(canonical(program))
            == pins["program"]
            == gate.digest(os.environ["RCPROGRAM"]),
            "program drift",
        )
        port = program["ports"]["progression"]
        links = fixed_links(g, port)
        require(
            clauses(port, links) == 4
            and digest(canonical(compile_fixed(g))) == pins["fixed_program"],
            "grant drift",
        )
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
                    "attacks/branches.rs",
                    "attacks/fixed.rs",
                ]
            }

        before = readers()
        out.mkdir()
        expected = {k: [] for k in port["tracks"]}
        for e in links:
            title = port["branches"][e["track"]]["definitions"][e["anchor"]]["title"]
            expected[e["track"]].append(
                dict(
                    source=e["subject"],
                    title=title,
                    owner=e["owner"],
                    rank=e["rank"],
                    choice=e["object"],
                    label=port["selection"]["labels"][e["object"]],
                )
            )
        (out / "expected.json").write_bytes(canonical(expected))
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
        old = gate.load(here.parent / "rank_cantrip_worker/summary.json")
        replay = result["legacy"]
        require(
            replay["trace"] == old["trace"]
            and replay["snapshot"] == old["snapshot"]
            and dict(replay["stats"], prior=len(rows)) == old["stats"],
            "ordinary drift",
        )
        stats.update(gate.load(here.parent / "rank_fixed_grants/summary.json")["stats"])
        require(
            stats["selected"] == 216
            and stats["pending"] == 240
            and stats["mixed"] == 25080
            and stats["shared"] > 0
            and stats["invalid"] == 48
            and stats["prior"] == len(rows) == 174,
            ("coverage", stats),
        )
        require(before == readers() and pins == freeze(), "release drift")
        result.update(readers=before, policy=prior["trace"], printed=trace)
        (out / "summary.json").write_bytes(canonical(result) + b"\n")
        return stats

    with gate.experiment(
        "h4-rank-fixed-worker",
        here / "plan.json",
        here.parent / "rank_fixed_grants/summary.json",
        dict(construction="fixed_worker"),
        pins,
        construct=construct,
    ) as r:
        print(r.stem, gate.load(r)["measurements"])


if __name__ == "__main__":
    run(Path(sys.argv[1]).resolve())
