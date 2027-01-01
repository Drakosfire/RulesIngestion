"""Exercise the installed account policy through Buddy's immutable process boundary."""

import gate
import os
from pathlib import Path
import shutil
import subprocess
import sys

from semantic_lifting.reviewed import canonical, digest, require
from semantic_lifting.gold_space import read_gold
from semantic_lifting.rank_accounts import compile_accounts
from ..rank_accounts.study import here as prior, freeze as earlier, live
from ..rank_membership.study import engine, host, worker_replay, check_programs

here = Path(__file__).resolve().parent


def freeze():
    return dict(
        earlier(),
        account_compiler=gate.digest("semantic_lifting/rank_accounts.py"),
        account_program=gate.digest(os.environ["PAPROGRAM"]),
        account_reference=gate.digest(prior / "study.py"),
        account_source=gate.digest(prior / "plan.json"),
        reader_baseline=digest(
            subprocess.check_output(
                ["git", "rev-parse", "0d95ee14f1930c62d6e8025a64698816e8f5027d^{tree}"],
                cwd=os.environ["E"],
            )
        ),
        old_release=digest(
            canonical(
                {
                    p.name: gate.digest(p)
                    for p in sorted((live / "attack_bundle").glob("*.json"))
                }
            )
        ),
    )


def run(out):
    pins = freeze()

    def construct():
        require(__debug__ and not os.getenv("PYTHONOPTIMIZE"), "assertions disabled")
        expected = gate.load(prior / "summary.json")
        graph, units = read_gold(
            Path(os.environ["GMGRAPH"]).read_bytes(), pins["ranked_graph"]
        )
        require(
            digest(canonical(compile_accounts(graph)))
            == pins["account_program"]
            == expected["program"],
            "account port",
        )
        rows, _ = check_programs(
            graph,
            units,
            gate.load(here.parent / "graph_composition/summary.json")["programs"],
        )
        require(
            gate.digest(host / "apps/live_control_server/services/attack_worker.py")
            == pins["worker"],
            "adapter parity",
        )
        original = Path(os.environ["PAT"])
        out.mkdir()
        for name in (
            "cases.json",
            "book.json",
            "expected.json",
            "oracle.json",
            "mastery.json",
        ):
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
        previous = result.pop("legacy")
        require(
            previous == gate.load(original / "observed.json"), "earlier reader changed"
        )
        require(
            result["trace"] == expected["trace"]
            and result["capacity"] == expected["legacy"],
            "account or historical drift",
        )
        stats = result["stats"]
        for k in ("ranks", "pairs", "mixed", "independent", "coexisting", "restores"):
            require(stats[k] == expected["stats"][k], k)
        affected = result["by_action"]
        require(
            affected == expected["by_action"]
            and stats["unrelated"] == stats["independent"],
            "affected grants",
        )
        stats.update(
            prior=len(rows),
            actions=len(affected),
            eligible=sum(affected.values()),
            transfer=len(affected) - 1,
        )
        for k in ("full_menu", "unobserved", "excluded"):
            stats[k] = previous["stats"][k]
        sources = [
            "src/bin/attacks.rs",
            "src/bin/attacks/progression.rs",
            "src/bin/attacks/accounts.rs",
            "src/bin/attacks/capacity.rs",
            "src/lifecycle/subscriptions/life/composition/economy/funding.rs",
        ]
        result.update(
            legacy=previous["trace"],
            by_action=affected,
            program=pins["account_program"],
            readers={f: gate.digest(engine / f) for f in sources},
        )
        require(pins == freeze(), "drift")
        (out / "summary.json").write_bytes(canonical(result) + b"\n")
        return stats

    with gate.experiment(
        "h4-rank-account-worker",
        here / "plan.json",
        prior / "summary.json",
        dict(construction="account_worker"),
        pins,
        construct=construct,
    ) as receipt:
        print(receipt.stem, gate.load(receipt)["measurements"])


if __name__ == "__main__":
    run(Path(sys.argv[1]).resolve())
