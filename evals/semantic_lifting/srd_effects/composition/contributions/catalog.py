"""Join a verified replay to the immutable prior inventory. Never an engine input."""

import csv
from hashlib import sha256
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
TABLES = HERE.parents[1] / "spell_coverage" / "results"
RESULT = "c0c8ef66261dd66d5bb0ce70ba780396681414eb78cc5985381a572cbfe84197"


def verify(path, digest):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != digest:
        raise ValueError(f"unexpected input {path.name}")
    return raw


def catalog(report):
    pins = json.loads((HERE / "transfer.json").read_text())["freeze"]
    source = verify(TABLES / "transfer.csv", pins["transfer.csv"])
    proof = json.loads(verify(report, RESULT))
    rows = list(csv.DictReader(source.decode().splitlines(keepends=True)))
    held = {r["spell"] for r in rows if r["status"] == "held"}
    new = set(proof["cases"])
    if new != set(proof["new"]) or set(proof["stops"]) != held - new or not new <= held:
        raise ValueError("cohort mismatch")
    for row in rows:
        k = row["spell"]
        prior = row["status"]
        group = prior if prior != "constructed" else "protected"
        applied = refused = reader = reason = covered = ""
        if k in new:
            case = proof["cases"][k]
            group = "development" if k in proof["development"] else "transfer"
            applied, refused = case["accepted"], case["refused"]
            if not applied or not refused or case["relabeled"] != applied + refused:
                raise ValueError("missing evidence")
            covered = row["remaining"]
            row.update(
                status="constructed",
                remaining="",
                program_sha256=proof["programs"][k],
                trace_sha256=case["trace"],
            )
            reader = "contributions"
        elif prior == "held":
            (stop,) = [
                (s.split(".")[-1], why)
                for s, why in proof["stops"][k].items()
                if s.startswith("semantic_lifting.")
            ]
            reader, reason = stop
        elif row["program_sha256"] != proof["programs"].get(k, ""):
            raise ValueError("protected digest drift " + k)
        yield {
            field: row[field]
            for field in (
                "spell",
                "name",
                "pages",
                "status",
                "remaining",
                "program_sha256",
                "trace_sha256",
                "surface",
            )
        } | dict(
            cohort=group,
            reader=reader,
            stop=reason,
            settled=applied,
            refused=refused,
            reviewed_obligation=covered,
            all_stops=json.dumps(
                proof["stops"][k], sort_keys=True, separators=(",", ":")
            )
            if k in proof["stops"]
            else "",
        )


def main(report):
    rows = list(catalog(report))
    writer = csv.DictWriter(sys.stdout, list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
