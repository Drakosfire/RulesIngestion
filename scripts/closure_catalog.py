"""Render the editorial closure review from pinned catalog evidence only."""
import csv
import hashlib
from pathlib import Path
from collections import Counter

ROOT = Path(__file__).resolve().parents[1] / "evals/semantic_lifting/srd_effects/spell_coverage"
RESULTS = ROOT / "results"
PINS = {
    "current": "bb5263f4714e3d2d8f4c06a6539b85c1b1811aad81c00d52bcf60aac8023db45",
    "spells": "47e924d12c6936edc9d7e73fe8b2496b588a32343506ff2bb1efb8d01ec8e67c",
}
KINDS = dict(C="composition", E="capability", W="world", U="unresolved")
SURFACES = set("ac actor condition damage healing life mitigation roll sense speed world zone".split())


def read(key):
    data = (RESULTS / (key + ".csv")).read_bytes()
    if hashlib.sha256(data).hexdigest() != PINS[key]:
        raise ValueError("review baseline changed: " + key)
    return list(csv.DictReader(data.decode().splitlines()))


def index(lines, holds):
    notes = {}
    for line in lines:
        group, keys, obligation = line.split("|")
        kind, surface = group.split()
        if surface not in SURFACES or kind not in KINDS or not obligation.strip():
            raise ValueError(line)
        for slug in keys.split():
            key = "spell_" + slug
            if key in notes:
                raise ValueError("duplicate " + key)
            notes[key] = KINDS[kind], surface, obligation
    if set(notes) != holds:
        raise ValueError(sorted(set(notes) ^ holds))
    return notes


def rows():
    current = read("current")
    original = {r["spell"]: r for r in read("spells")}
    if len(original) != 339 or set(original) != {r["spell"] for r in current}:
        raise ValueError("identities")
    counts = Counter(r["status"] for r in current)
    if counts != dict(constructed=46, partial=1, held=292):
        raise ValueError(counts)
    held = {r["spell"] for r in current if r["status"] == "held"}
    notes = index((ROOT / "obligations.psv").read_text().splitlines(), held)
    for r in current:
        key = r["spell"]
        if key not in held:
            continue
        s = original[key]
        kind, surface, obligation = notes[key]
        fields = [f[10:] for f in s["field_inventory"].split() if f.startswith("mechanics.")]
        flags = [k for k in ("missing_header", "anchor_only", "mixed_refs", "join_checks") if s[k]]
        if not fields:
            flags.append("no_mechanics_fields")
        yield dict(
            spell=key, name=r["name"], pages=r["pages"], review=kind,
            surface=surface, obligation=obligation, judgment=r["judgment"],
            graph_review=" ".join(flags), missing_header=s["missing_header"],
            mechanics_fields=" ".join(fields), owner_nodes=s["owned"],
            weak_signal_codes=s["no_key_signal"], join_checks=s["join_checks"],
            paired_attack=r["paired_attack"], planning_needs=r["planning_needs"],
        )


def write(stream):
    data = list(rows())
    writer = csv.DictWriter(stream, fieldnames=list(data[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(data)


if __name__ == "__main__":
    import sys
    write(sys.stdout)
