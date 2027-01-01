"""Compare mixed character membership with the immutable serving permission contract."""

from pathlib import Path
import os
import gate
import csv
import shutil
import sys
from semantic_lifting.reviewed import canonical, digest, require
from semantic_lifting.gold_space import read_gold
from ..rank_membership.study import host, worker_replay, check_programs
from ..rank_account_worker.study import freeze as earlier, here as prior, engine

here = Path(__file__).resolve().parent
release = Path(os.environ["MXHOST"])
live = release / "apps/live_control_server/services"
original = Path(os.environ["MXT"])


def freeze():
    inputs = dict(
        account_output=original / "observed.json",
        account_host=prior / "host.py",
        account_study=prior / "study.py",
        account_plan=prior / "plan.json",
        worker_index=os.environ["MXI"],
        mixed_permissions=engine / "src/bin/attacks/permissions.rs",
        local_qualification=engine / "src/bin/attacks/selection.rs",
        rank_reader=engine / "src/bin/attacks/progression.rs",
        rank_address=live / "rank_account.py",
        accepted_class=live / "class_occurrence.py",
        mixed_binder=live / "combat_cast.py",
        mixed_control=release / "tests/test_cast_permissions.py",
        mixed_payment=live / "paid_slots.py",
        mixed_display=release / "apps/live-control-ui/src/combat/SlotChoice.tsx",
        observed_worker=live / "attack_worker.py",
    )
    return dict(
        earlier(),
        **{name: gate.digest(path) for name, path in inputs.items()},
        current_release=digest(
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
        require(pins["worker"] == pins["observed_worker"], "transport")
        require(
            pins["account_program"]
            == gate.digest(live / "attack_bundle/ranked_accounts.json"),
            "bundle",
        )
        baseline = gate.load(prior / "summary.json")
        graph, units = read_gold(
            Path(os.environ["GMGRAPH"]).read_bytes(), pins["ranked_graph"]
        )
        rows, _ = check_programs(
            graph,
            units,
            gate.load(here.parent / "graph_composition/summary.json")["programs"],
        )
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
        earlier_result = result.pop("legacy")
        require(
            earlier_result == gate.load(original / "observed.json"),
            "account worker parity",
        )
        require(
            earlier_result["trace"] == baseline["trace"]
            and earlier_result["capacity"] == baseline["capacity"],
            "account drift",
        )
        require(
            all(
                gate.digest(engine / path) == value
                for path, value in baseline["readers"].items()
            ),
            "installed readers",
        )
        with open(os.environ["MXI"]) as stream:
            ids = {
                row["id"] for row in csv.DictReader(stream) if row["kind"] == "spell"
            }
        require(
            len(ids) == 339
            and result["by_action"].keys() <= ids
            and len(result["by_action"]) == 45,
            "spell population",
        )
        stats = result["stats"]
        require(not (stats.keys() & baseline["stats"].keys()), "measurement overlap")
        stats.update(baseline["stats"])
        require(
            stats["prior"] == len(rows) == 174
            and stats["eligible"] == 64
            and stats["pairs"] == stats["ordered"],
            "baseline",
        )
        result.update(legacy=baseline["trace"], transport=gate.digest(here / "host.py"))
        require(freeze() == pins, "drift")
        (out / "summary.json").write_bytes(canonical(result) + b"\n")
        return stats

    with gate.experiment(
        "h4-rank-mixed-casting",
        here / "plan.json",
        prior / "summary.json",
        dict(construction="mixed_comparison"),
        pins,
        construct=construct,
    ) as receipt:
        print(receipt.stem, gate.load(receipt)["measurements"])


if __name__ == "__main__":
    run(Path(sys.argv[1]).resolve())
