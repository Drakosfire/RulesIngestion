"""Test binding mandatory counts to same-owner strike references."""

import os
import re
import csv
from pathlib import Path

import gate
from semantic_lifting.gold_space import read_gold
from ..posture_sequences import study as prior

import hashlib
import subprocess
import sys
from itertools import permutations
from semantic_lifting.common_program import compile_all
from semantic_lifting.gold_space import project_gold
from semantic_lifting.reviewed import canonical, digest, require
from .overlay import enrich
from ..attack_composition.audit import shape

here = Path(__file__).resolve().parent
ref = here.parent / "posture_sequence_roster/summary.json"
gold = Path(os.environ["SEQ"]) / "projection.gold"
roster = Path(os.environ["Z"]) / "seqRosterA17/owned_attacks.json"


baseline = "5f30921cb051b32c03ce22a2999bdff052b2154e"


def freeze():
    pins = prior.freeze()

    def git(*args):
        return subprocess.check_output(["git", *args], cwd=os.environ["R"])

    require(
        git(
            "diff",
            "--name-only",
            baseline,
            "HEAD",
            "--",
            "semantic_lifting",
            "semantic_graph",
        )
        == b"semantic_lifting/repeated_offers.py\n",
        "unrelated compiler change",
    )
    return dict(
        pins,
        gold=gate.digest(gold),
        roster=gate.digest(roster),
        compiler=hashlib.sha256(
            git("rev-parse", baseline + ":semantic_lifting")
        ).hexdigest(),
        reader=digest(git("show", baseline + ":semantic_lifting/repeated_offers.py")),
    )


def inputs():
    return {
        p: gate.digest(here / p)
        for p in (
            "study.py",
            "plan.json",
            "control.json",
            "transfer.json",
            "overlay.py",
            "../../../../../../semantic_lifting/repeated_offers.py",
        )
    }


def run(out):
    pins = freeze()

    def construct():
        locked = inputs()
        previous = gate.load(ref)
        require(
            previous["graph"] == pins["gold"] and previous["bundle"] == pins["roster"],
            "prior projection",
        )
        graph, units = read_gold(gold.read_bytes(), pins["gold"])
        meta = gate.load(gold)["graph"]["sources"]
        before, _ = compile_all(graph, units)
        installed = gate.load(roster)
        require(
            len(before) == 528
            and len(installed["programs"]) == 350
            and all(
                before[k]["program"] == p for k, p in installed["programs"].items()
            ),
            "baseline",
        )
        table = gate.load(here.parent / "attack_composition/comparison.json")[
            "sequences"
        ]
        parents = {v["key"] for v in table.values()}
        strikes = set(installed["programs"]) - parents
        fixed = {
            pos: row
            for pos, row in table.items()
            if row["shape"] in {"pair", "two_one", "mixed", "three_terms"}
        }
        eligible = {
            pos
            for pos, row in fixed.items()
            if not row["replace"]
            and set(row["children"]) <= strikes
            and set(row["children"])
            <= installed["actors"].get(row["owner"], {}).get("actions", {}).keys()
        }
        controls, transfer = [
            gate.load(here / name) for name in ("control.json", "transfer.json")
        ]
        require(
            len(parents) == len(table) == 181
            and len(strikes) == 283
            and len(fixed) == 17
            and len(controls) == 1
            and len(transfer) == 2
            and controls.keys() | transfer.keys() == eligible
            and all(fixed[p]["key"] not in installed["programs"] for p in eligible),
            "scope",
        )
        # Independently check the reviewed quantities against the printed sentence.
        # No prose is read by the compiler or by the runtime.
        segments = gate.load(Path(os.environ["NSA"]) / "segments.json")
        with open(here.parents[2] / "catalog.csv") as stream:
            rows = {r["id"]: r for r in csv.DictReader(stream)}
        require(
            len(rows) == 5605
            and all(
                rows[r["key"]]["component_owner"] == r["owner"] for r in table.values()
            ),
            "catalog ownership",
        )
        for pos, amounts in (controls | transfer).items():
            row = table[pos]
            text = segments[pos]
            words = "zero one two three four five six".split()
            quantities = [
                words.index(w)
                for w in re.findall(r"\b(one|two|three|four|five|six)\b", text)
            ]
            require(
                shape(text)[0] == row["shape"]
                and len(quantities) == len(row["children"])
                and dict(zip(row["children"], quantities)) == amounts,
                "printed quantities",
            )
        policy = gate.load(here.parent / "choice_offers/policy.json")
        overlays = list(meta["overlays"])
        accepted = set()
        orders = 0
        for group in (controls, transfer):
            review = {
                p: group[p]
                for p in sorted(group, reverse=os.environ.get("PYTHONHASHSEED") == "93")
            }
            graph = enrich(graph, units, installed["source"], policy, table, review)
            overlays.extend([digest(canonical(x)) for x in (policy, review)])
            built, _ = compile_all(graph, units)
            for pos, quotas in review.items():
                row = table[pos]
                key = row["key"]
                accepted.add(key)
                seq = built[key]["program"]["ports"]["offer"]["sequence"]
                require(
                    seq
                    == dict(
                        owner=row["owner"],
                        count=sum(quotas.values()),
                        quotas=quotas,
                        choices={k: before[k]["sha256"] for k in quotas},
                    ),
                    "sequence",
                )
                orders += len(
                    set(permutations([k for k, n in quotas.items() for _ in range(n)]))
                )
            require(
                built.keys() == before.keys() | accepted
                and all(built[k] == v for k, v in before.items()),
                "parity",
            )
            require(freeze() == pins and inputs() == locked, "input drift")
        raw = project_gold(graph, units, release=meta["release"], overlays=overlays)
        reopened, u = read_gold(raw, digest(raw))
        require(
            compile_all(reopened, u) == compile_all(graph, units) and orders == 8,
            "round trip",
        )
        refused = prior.choice.negatives(reopened, u, built, accepted)
        stats = dict(
            preserved=len(before),
            parents=len(parents),
            children=len(strikes),
            controls=len(controls),
            transfer=len(transfer),
            held=len(fixed) - len(eligible),
            refused=refused,
            orders=orders,
        )
        out.mkdir()
        (out / "projection.gold").write_bytes(raw)
        (out / "summary.json").write_bytes(
            canonical(
                dict(
                    stats=stats,
                    inputs=locked,
                    graph=digest(raw),
                    programs={k: built[k]["sha256"] for k in accepted},
                )
            )
            + b"\n"
        )
        return stats

    with gate.experiment(
        "h4-sequence-quotas",
        here / "plan.json",
        ref,
        dict(composition="linked"),
        pins,
        construct=construct,
    ) as receipt:
        print(receipt.stem, gate.load(receipt)["measurements"])


if __name__ == "__main__":
    run(Path(sys.argv[1]))
