"""Summarize saved measurements and editorial hypotheses. No runtime imports."""

import csv
import json
import sys
import hashlib
from collections import Counter
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "evals/semantic_lifting/srd_effects"
HERE = DATA / "gold_only"
RESULTS = DATA / "spell_coverage/results"
GATES = (
    "attack damage initial heal cleanse temporary condition speed sense roll".split()
)


def classify(source, control, probes, notes):
    ids = {r["spell"] for r in source}
    complete = {k for k, v in control["retained"].items() if v}
    extra = set(control["routes"])
    held = set(control["held"])
    partial = set(control["partial"])
    if not (
        len(ids) == len(source) == 339
        and set(control["retained"]) <= ids == complete | extra | held | partial
        and (len(complete), len(extra), len(partial), len(held)) == (44, 2, 1, 292)
        and len(notes) == len(dict(notes)) == 296
        and held <= set(dict(notes)) == set(probes)
    ):
        raise ValueError("inventory drift")
    needs = dict(notes)
    rows = []
    groups = {}
    for s in source:
        k = s["spell"]
        probe = probes.get(k, {}) if k in held else {}
        if k in held:
            if not all(probe.get(g) for g in GATES):
                raise ValueError("missing probe")
            tags = needs[k].split("+")
            if "" in tags or len(set(tags)) != len(tags):
                raise ValueError("invalid tags")
            for tag in tags:
                groups.setdefault(tag, []).append((s["name"], set(tags) - {tag}))
        row = {
            i: s[i]
            for i in "spell name level pages focus judgment codes duration".split()
        }
        row["status"] = (
            "held" if k in held else "partial" if k in partial else "constructed"
        )
        row["planning_needs"] = needs[k] if k in held else ""
        for gate in GATES + ["paired_attack", "conflict"]:
            row[gate] = probe.get(gate, "")
        rows.append(row)
    ranked = []
    for tag, items in groups.items():
        solo = [name for name, others in items if not others]
        pairs = Counter(t for _, others in items for t in others)
        ranked.append(
            dict(
                mechanic=tag,
                reach=len(items),
                single_tag=len(solo),
                other_tags=len(items) - len(solo),
                examples=" / ".join(solo[:4]),
                companions=" ".join(
                    f"{t}={pairs[t]}"
                    for t in sorted(pairs, key=lambda t: (-pairs[t], t))[:5]
                ),
            )
        )
    return rows, sorted(ranked, key=lambda r: (-r["reach"], r["mechanic"]))


def build(reference, diagnostic, transfer, dest):
    inputs = [RESULTS / "spells.csv", reference, diagnostic, transfer]
    for file, expected in zip(
        inputs,
        [
            "47e924d12c6936edc9d7e73fe8b2496b588a32343506ff2bb1efb8d01ec8e67c",
            "781fd5ed5ea9489d95533fa563da6a68df6a11ee72e489f389d7526b31367f63",
            "a1e35844b6d6f1923ba51a008ce3f34cd9c9cde7bf0a583c16d08ddc7858e8e0",
            "0b21b3df52f305cdb6bfb7dcc80ac0f35814fa248a9b5c5b148e15d4d3e4a48e",
        ],
    ):
        if hashlib.sha256(file.read_bytes()).hexdigest() != expected:
            raise ValueError(f"input drift {file}")
    notes = [line.split() for line in (HERE / "needs.txt").read_text().splitlines()]
    tables = classify(
        list(csv.DictReader(inputs[0].read_text().splitlines())),
        json.loads(transfer.read_bytes()),
        json.loads(diagnostic.read_bytes()),
        notes,
    )
    for name, table in zip(("current", "mechanics"), tables):
        with (dest / (name + ".csv")).open("x", newline="") as stream:
            w = csv.DictWriter(stream, fieldnames=list(table[0]), lineterminator="\n")
            w.writeheader()
            w.writerows(table)


if __name__ == "__main__":
    build(*map(Path, sys.argv[1:]))
