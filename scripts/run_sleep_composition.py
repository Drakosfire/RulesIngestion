"""Offline SL1/SL2 research launcher. Use python -m scripts.run_sleep_composition."""
import argparse
from dataclasses import asdict, replace
from hashlib import sha256
import json
import os
from pathlib import Path
import sys
from time import perf_counter

import pymupdf

from semantic_lifting.clauses import Claim, compare, propose, unit_from_lines
from semantic_lifting.composition import Effect, Graph, Instance, Scene, apply_condition
from semantic_lifting.entry_reader import read_entries
from semantic_lifting.scenarios import scenarios

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "evals/semantic_lifting"
CASE = DATA / "sleep/case.json"
CONTROL = DATA / "occupancy_v1/experiment_summary.json"


def probe():
    """Exercise each mechanism without using the task answers."""
    unit = unit_from_lines(["Dazed [Condition]", "Your Vigil is broken."], 0, "a"*64, "probe")
    proposals = propose(1, unit)
    wrong = list(proposals[0].key())
    wrong[1] = "Other"
    graph = Graph((*proposals,
                   Claim(2, "Vigil", "loss-ends", "maintained effect", "creator", "", "demo", (0, 1)),
                   Claim(3, "Beam", "requires", "Vigil", "creator", "", "demo", (0, 1))))
    after = apply_condition(graph, Scene((Effect("1", "Beam", "a"),)), Instance("2", "a", "Dazed"))
    return dict(synthetic_edges=len(proposals),
                rejected_mismatch=int(bool(compare(proposals, [wrong])["missing"])),
                synthetic_termination=int(after.ended == ("1",)))


def evaluate(units, case):
    claims = [c for page, unit in units.items() for c in propose(page, unit)]
    records = []
    for claim in claims:
        unit = units[claim.page]
        candidate = claim.candidate(unit)
        records.append(dict(**asdict(claim), candidate=candidate.candidate_id,
                            fingerprint=unit.page_fingerprint, physical=claim.page - 1))
    score = compare(claims, case["expected"])
    report = dict(claims=records, comparison=score, cases={}, renamed={})
    if score["missing"] or score["extra"]:
        return report  # Do not repair a missing join with evaluator data.
    graph = Graph(tuple(claims))
    report["cases"] = scenarios(graph, "Sleep", "Summon Fey")
    names = {s: f"id-{i}" for i, s in enumerate(sorted(
        {c.subject for c in claims if c.subject != "condition"}))}
    anonymous = Graph(tuple(replace(c, subject=names.get(c.subject, c.subject),
                                    value=names.get(c.value, c.value)) for c in claims))
    report["renamed"] = scenarios(anonymous, names["Sleep"], names["Summon Fey"])
    return report


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("output", type=Path)
    parser.add_argument("--plan", type=Path, default=CASE.with_name("plan.json"))
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    sys.path.insert(0, os.environ["DUNGEON_RESEARCH_ROOT"])
    from Research.preflight import gate

    book = Path(os.environ["LOCAL_PHB"]).read_bytes()
    fixture = CASE.read_bytes()
    frozen = dict(book=sha256(book).hexdigest(), case=sha256(fixture).hexdigest(),
                  reader=pymupdf.VersionBind)
    actual = dict(evidence="stage-b", proposal="clause-grammar",
                  review="fixture-comparison", composition="actor-bound")
    units = {}
    case = json.loads(fixture)

    def construct():
        units.update(read_entries(book, case["edition"], case["entries"]))
        return dict(units=len({u.unit_id for u in units.values()}),
                    pages=len({u.page_fingerprint for u in units.values()}), **probe())

    start = perf_counter()
    with gate.experiment("sleep-composition", args.plan, CONTROL, actual, frozen,
                         check=args.check, construct=construct) as receipt:
        if args.check:
            return
        result = evaluate(units, case)
        result.update(run=receipt.stem, seconds=perf_counter()-start, source=frozen,
                      edition=case["edition"], review=case["review"])
        with args.output.open("x") as out:
            json.dump(result, out, indent=2)
        if not all(set(result[k]) == set(case["scenarios"]) and all(result[k].values())
                   for k in ("cases", "renamed")):
            raise ValueError("Incomplete diagnostic. Inspect the preserved report.")


if __name__ == "__main__":
    main()
