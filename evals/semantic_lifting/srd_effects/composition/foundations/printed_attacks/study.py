"""Check printed attack coverage against reopened Gold. Keep raw evidence local."""

from pathlib import Path
import csv
import os
import sys
import gate
import subprocess
from hashlib import sha256
from semantic_lifting.gold_space import read_gold
from semantic_lifting.reviewed import require, canonical, digest
from ..components.components import measure
from ..components.study import spans
from .audit import passages, reconcile, report

here = Path(__file__).resolve().parent


def freeze():
    r = Path(os.environ["R"])
    f = r / os.environ["F"]
    files = dict(
        catalog=Path(os.environ["AMI"]),
        source=Path(os.environ["SRD"]),
        gold=Path(os.environ["PWDATA"]) / "projection.gold",
        alignment=f / "components/components.py",
        physical=f / "components/study.py",
        reader=r / "semantic_lifting/gold_space.py",
        program=r / "semantic_lifting/common_program.py",
    )
    pins = {k: gate.digest(p) for k, p in files.items()}
    for key, repo, rev in (("engine", "E", "PBENGINE"), ("buddy", "FCR", "AMBUD")):
        pins[key] = sha256(
            subprocess.check_output(
                ["git", "rev-parse", os.environ[rev] + "^{tree}"], cwd=os.environ[repo]
            )
        ).hexdigest()
    return pins


def run(out):
    pins = freeze()
    prior = here.parent / "components/summary.json"

    def construct():
        out.mkdir()
        g, _ = read_gold(
            (Path(os.environ["PWDATA"]) / "projection.gold").read_bytes(), pins["gold"]
        )
        blocks = {
            k: n["definition_witness"]
            for k, n in g.nodes.items()
            if n.get("definition_witness", {}).get("family")
            in ("monster", "embedded creature")
        }
        grouped = measure(g)
        old = gate.load(prior)
        require(digest(canonical(grouped)) == old["assignments"], "owner baseline")
        with open(os.environ["AMI"]) as stream:
            catalog = {r["id"]: r for r in csv.DictReader(stream)}
        require(
            blocks.keys()
            == {
                k
                for k, r in catalog.items()
                if r["source_family"] in ("monster", "embedded creature")
            },
            "creature roots",
        )
        printed, segments = passages(list(spans(os.environ["SRD"])), blocks)
        if os.environ.get("PYTHONHASHSEED") == "93":
            printed.reverse()
        decisions = reconcile(printed, segments, grouped, g, catalog)
        summary = report(decisions)
        require(not summary["mode"].get("review"), "unresolved attack notation")
        stats = summary["stats"]
        require(stats["blocks"] + old["empty_blocks"] == len(blocks), "block coverage")
        stats["blocks"] = len(blocks)
        require(
            all(stats[k] == old["stats"][k] for k in ["blocks", "labels", "matched"]),
            "prior counts",
        )
        for key in ("decisions", "segments"):
            payload = canonical(decisions if key == "decisions" else segments)
            (out / (key + ".json")).write_bytes(payload)
            summary[key] = digest(payload)
        summary.update(
            catalog=pins["catalog"],
            inputs={
                k: gate.digest(here / k) for k in ("study.py", "audit.py", "plan.json")
            },
        )
        (out / "summary.json").write_bytes(canonical(summary) + b"\n")
        return stats

    with gate.experiment(
        "h4-printed-attacks",
        here / "plan.json",
        prior,
        dict(components="attack_fields"),
        pins,
        construct=construct,
    ) as receipt:
        print(receipt.stem, gate.load(receipt)["measurements"])


if __name__ == "__main__":
    run(Path(sys.argv[1]))
