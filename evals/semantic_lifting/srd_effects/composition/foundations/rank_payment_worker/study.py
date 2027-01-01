"""Exercise payment roles through the existing attack process without campaign data."""

from pathlib import Path
import os
import gate
import shutil
import subprocess
import sys

from semantic_lifting.reviewed import canonical, digest, require
from semantic_lifting.gold_space import read_gold
from semantic_lifting.rank_payments import compile_payments
from ..rank_payments.study import freeze as previous, here as prior
from ..rank_membership.study import host, worker_replay, check_programs, engine

here = Path(__file__).resolve().parent
reference = Path(os.environ["XPWT"])


def freeze():
    pins = previous()
    tree = os.environ["XPE"]

    def at(path):
        return digest(
            subprocess.check_output(
                ["git", "show", tree + ":" + path], cwd=os.environ["E"]
            )
        )

    pins["rank_reader"] = at("src/bin/attacks/progression.rs")
    inputs = {
        "payment_study": prior / "study.py",
        "payment_compiler": "semantic_lifting/rank_payments.py",
        "payment_plan": prior / "plan.json",
        "payment_roles": prior / "roles.json",
        "payment_index": os.environ["XPWI"],
        "payment_gold": reference / "projection.gold",
        "payment_program": reference / "program.json",
    }
    return dict(
        pins,
        **{k: gate.digest(v) for k, v in inputs.items()},
        payment_baseline=digest(
            subprocess.check_output(
                ["git", "rev-parse", tree + "^{tree}"], cwd=os.environ["E"]
            )
        ),
    )


def run(out):
    pins = freeze()

    def construct():
        require(__debug__ and not os.getenv("PYTHONOPTIMIZE"), "disabled assertions")
        baseline = gate.load(prior / "summary.json")
        graph, units = read_gold(
            (reference / "projection.gold").read_bytes(), baseline["graph"]
        )
        require(
            digest(canonical(compile_payments(graph, units)))
            == baseline["program"]
            == pins["payment_program"],
            "payment proof",
        )
        programs, _ = check_programs(
            graph,
            units,
            gate.load(here.parent / "graph_composition/summary.json")["programs"],
        )
        require(
            len(programs) == 174
            and gate.digest(host / "apps/live_control_server/services/attack_worker.py")
            == pins["worker"],
            "control",
        )
        inputs = Path(os.environ["XPT"])
        out.mkdir()
        for name in (
            "cases.json",
            "book.json",
            "expected.json",
            "oracle.json",
            "mastery.json",
        ):
            shutil.copyfile(inputs / name, out / name)
        result = worker_replay(
            out,
            engine,
            out.parent / "mixed-history-engine",
            host,
            os.environ["RCPROGRAM"],
            here / "host.py",
            dict(prior_program=pins["program"]),
        )
        require(
            result.pop("prior") == gate.load(inputs / "observed.json"), "legacy drift"
        )
        require(
            result["by_action"] == baseline["by_action"]
            and result["same"] == baseline["same"],
            "exchange drift",
        )
        stats = result["stats"]
        require(not (stats.keys() & baseline["stats"].keys()), "overlap")
        stats.update(baseline["stats"])
        require(
            stats["sources_checked"] == stats["coordinates"]
            and stats["qualified_payments"]
            + stats["held_payments"]
            + stats["free_options"]
            == stats["qualified"]
            and stats["early_refused"] == stats["higher"]
            and stats["early_refused"] + stats["other_refused"] == stats["blocked"]
            and stats["held_payments"] == stats["held_schedule"]
            and stats["same_tier_pairs"] == stats["ambiguous"],
            "membership",
        )
        result.update(
            program=baseline["program"],
            legacy=baseline["legacy"],
            transport=gate.digest(here / "host.py"),
            readers={
                p: gate.digest(engine / p)
                for p in [
                    "src/bin/attacks.rs",
                    "src/bin/attacks/accounts.rs",
                    "src/bin/attacks/progression.rs",
                    "src/bin/attacks/payments.rs",
                ]
            },
        )
        require(pins == freeze(), "drift")
        (out / "summary.json").write_bytes(canonical(result) + b"\n")
        return stats

    with gate.experiment(
        "h4-rank-payment-worker",
        here / "plan.json",
        prior / "summary.json",
        dict(construction="worker_routes"),
        pins,
        construct=construct,
    ) as receipt:
        print(receipt.stem, gate.load(receipt)["measurements"])


if __name__ == "__main__":
    run(Path(sys.argv[1]).resolve())
