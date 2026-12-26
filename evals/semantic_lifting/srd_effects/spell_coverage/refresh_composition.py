"""Refresh the successor catalog from saved evidence. Never reroute or score a spell."""

import csv
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "results"
RESEARCH = ROOT.parent / "composition"


def require(flag, message):
    if not flag:
        raise ValueError(message)


def checked(path, pin):
    raw = path.read_bytes()
    require(hashlib.sha256(raw).hexdigest() == pin, path)
    return raw


def catalog(controls, transfer):
    pins = json.loads((RESEARCH / "transfer.json").read_text())["freeze"]
    baseline = checked(RESULTS / "current.csv", pins["inventory"])
    cohort = checked(RESULTS / "closure.csv", pins["cohort"])
    before = list(csv.DictReader(baseline.decode().splitlines()))
    leads = {
        r["spell"]
        for r in csv.DictReader(cohort.decode().splitlines())
        if r["review"] == "composition"
    }
    study = json.loads(checked(controls, pins["program_set"]))
    trial = json.loads(
        checked(
            transfer, "0f257b3c20b45364e397ac3fe60912f27f55f7fdfa80f56587ee7da75e13fcf4"
        )
    )
    require(not trial["proposals"], "finish independent replay first")
    roles = json.loads((RESEARCH / "treatment.json").read_text())
    data = json.dumps(roles, sort_keys=True, separators=(",", ":")).encode()
    require(hashlib.sha256(data).hexdigest() == trial["patch"], "wrong intervention")
    records = {r["spell"]: r for r in trial["records"]}
    notes = {}
    for line in (ROOT / "transfer-review.psv").read_text().splitlines():
        key, reuse, gap = line.split("|")
        require("spell_" + key not in notes and reuse and gap, "bad review")
        notes["spell_" + key] = (reuse, gap)
    new = study["controls"]
    require(
        len(new) == 5
        and len(records) == len(trial["records"]) == 36
        and records.keys()
        == notes.keys()
        == set(study["candidates"])
        == leads - new.keys(),
        "population",
    )
    require(
        study["prior"].keys()
        == {r["spell"] for r in before if r["status"] == "constructed"},
        "prior",
    )
    rows = []
    for r in before:
        k = r["spell"]
        t = records.get(k, {})
        names = t.get("owners", "").split()
        use, gap = notes.get(k, ("", ""))
        additions = {n: roles["semantics"][n] for n in names}
        status = "constructed" if k in new else r["status"]
        rows.append(
            dict(
                spell=k,
                name=r["name"],
                level=r["level"],
                pages=r["pages"],
                status=status,
                baseline=r["status"],
                arm="control" if k in new else "transfer" if t else "",
                program_sha256=new[k]["sha256"]
                if k in new
                else study["prior"].get(k, ""),
                judgment=r["judgment"],
                planning_needs=r["planning_needs"] if status == "held" else "",
                before=t.get("before", ""),
                after=t.get("after", ""),
                opaque=t.get("opaque", ""),
                attempted_roles=json.dumps(additions, sort_keys=True)
                if additions
                else "",
                related_mechanics=use,
                review_gap=gap,
            )
        )
    require(
        len({r["spell"] for r in rows}) == 339
        and Counter(r["status"] for r in rows)
        == dict(constructed=51, partial=1, held=287),
        "accounting",
    )
    return rows


if __name__ == "__main__":
    output = catalog(*map(Path, sys.argv[1:]))
    writer = csv.DictWriter(sys.stdout, fieldnames=list(output[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(output)
