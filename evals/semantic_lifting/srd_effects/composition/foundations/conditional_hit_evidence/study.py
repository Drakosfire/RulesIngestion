"""Measure size-qualified hit evidence against the frozen installed offers."""

import os
import csv
import sys
import subprocess
from hashlib import sha256
from pathlib import Path

import gate
from semantic_lifting.gold_space import read_gold
from semantic_lifting.reviewed import require, canonical, digest
from semantic_lifting.common_program import compile_all
from .audit import population, audit

here = Path(__file__).resolve().parent


def freeze():
    root = Path(os.environ["R"])
    f = root / os.environ["F"]
    installed = Path(os.environ["CAOUT"])
    physical = Path(os.environ["NSA"])
    files = dict(
        catalog=Path(os.environ["CDI"]),
        gold=installed / "projection.gold",
        roster=Path(os.environ["CCOUT"]) / "owned_attacks.json",
        composition=f / "attack_composition/comparison.json",
        earlier=f / "choice_roster/summary.json",
        permissions=f / "owned_strikes/roles.json",
        physical=f / "printed_attacks/summary.json",
        decisions=physical / "decisions.json",
        segments=physical / "segments.json",
        reader=root / "semantic_lifting/owned_strikes.py",
        compiler=root / "semantic_lifting/common_program.py",
        conditions=root / "semantic_lifting/areas.py",
        payments=root / "semantic_lifting/repeated_offers.py",
        owner=f / "strike_roster/roster.py",
        printed_reader=f / "printed_attacks/audit.py",
        inventory=f / "components/components.py",
        projector=f / "attack_composition/audit.py",
        earlier_catalog=f / "attack_composition/summary.json",
        space=root / "semantic_lifting/gold_space.py",
    )
    pins = {k: gate.digest(p) for k, p in files.items()}
    for key, repo, rev in (("engine", "E", "CBENGINE"), ("buddy", "FCR", "CCMERGE")):
        pins[key] = sha256(
            subprocess.check_output(
                ["git", "rev-parse", os.environ[rev] + "^{tree}"], cwd=os.environ[repo]
            )
        ).hexdigest()
    return pins


def run(out):
    pins = freeze()
    prior = here.parent / "choice_roster/summary.json"

    def construct():
        source = gate.load(prior)
        printed = gate.load(here.parent / "printed_attacks/summary.json")
        require(
            source["bundle"] == pins["roster"] and source["graph"] == pins["gold"],
            "release",
        )
        require(
            all(printed[k] == pins[k] for k in ("decisions", "segments")),
            "printed evidence",
        )
        require(
            gate.load(here.parent / "attack_composition/summary.json")["decisions"]
            == pins["composition"],
            "composition evidence",
        )
        g, units = read_gold(
            (Path(os.environ["CAOUT"]) / "projection.gold").read_bytes(), pins["gold"]
        )
        built, _ = compile_all(g, units)
        roster = gate.load(Path(os.environ["CCOUT"]) / "owned_attacks.json")
        with open(os.environ["CDI"]) as stream:
            rows = list(csv.DictReader(stream))
        catalog = {r["id"]: r for r in rows}
        require(len(catalog) == len(rows) == 5605, "catalog")
        root = Path(os.environ["NSA"])
        records = gate.load(root / "decisions.json")
        segments = gate.load(root / "segments.json")
        previous = gate.load(here.parent / "attack_composition/comparison.json")
        reviewed = gate.load(here / "review.json")
        if os.environ.get("PYTHONHASHSEED") == "93":
            records = dict(reversed(records.items()))
            reviewed["transfer"] = dict(reversed(reviewed["transfer"].items()))
        refs, _, grants = population(
            g, catalog, records, segments, roster, previous, built
        )
        report, stats = audit(g, refs, records, segments, reviewed, previous, grants)
        stats["installed"] = len(roster["programs"])
        stats["programs"] = len(built)
        require(
            stats["printed"] == 429
            and stats["sequence"] == 181
            and stats["held"] == 164
            and stats["installed"] == 327
            and stats["reviewed"] == 18
            and stats["refused"] == 72,
            "population",
        )
        require(pins == freeze(), "drift")
        raw = canonical(report) + b"\n"
        summary = dict(
            stats=stats,
            catalog=pins["catalog"],
            graph=pins["gold"],
            roster=pins["roster"],
            decisions=digest(raw),
            inputs={
                f: gate.digest(here / f)
                for f in ("study.py", "audit.py", "review.json", "plan.json")
            },
        )
        out.mkdir()
        (out / "comparison.json").write_bytes(raw)
        (out / "summary.json").write_bytes(canonical(summary) + b"\n")
        return stats

    with gate.experiment(
        "h4-conditional-hit-evidence",
        here / "plan.json",
        prior,
        dict(qualification="relationships"),
        pins,
        construct=construct,
    ) as receipt:
        print(receipt.stem, gate.load(receipt)["measurements"])


if __name__ == "__main__":
    run(Path(sys.argv[1]))
