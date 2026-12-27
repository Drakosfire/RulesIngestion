"""Publish paired, verified observations without copying private evidence."""

import csv
import io
import json
import sys
from pathlib import Path

from semantic_lifting.reviewed import digest, require
from .overlay import proposals
from .run import TABLES

REPORT = "d144560e1aba767b8cf43ced929e883de35e37a395ff664803f7b890a41a768c"
CHECK = "80a5d460c347d6083223b4135924368df32cab6ad9fb980b039c152fe1b1688e"


def paired(first, second, expected):
    raw = Path(first).read_bytes()
    require(
        raw == Path(second).read_bytes() and digest(raw) == expected,
        "unverified reports",
    )
    return json.loads(raw)


def table(name):
    with (TABLES / name).open() as f:
        rows = list(csv.DictReader(f))
    by_id = {r["spell"]: r for r in rows}
    require(len(rows) == len(by_id), "duplicate row")
    return by_id


def stop(data):
    (reader,) = data["readers"]
    return data["errors"][reader]


def build(report, checks):
    control = table("common.csv")
    review = table("closure.csv")
    proposed = proposals()
    entry, full = [report["arms"][k]["observations"] for k in ("entry", "full")]
    old = report["baseline"]
    require(
        proposed.keys()
        == entry.keys()
        == full.keys()
        == old.keys()
        == {k for k, r in control.items() if r["status"] == "held"},
        "identity drift",
    )
    modified = checks["isolated"] | checks["damage"]
    require(len(modified) == 37 and modified.keys() <= full.keys(), "diagnostics")
    for key, row in control.items():
        out = {
            field: row[field]
            for field in (
                "spell",
                "name",
                "pages",
                "status",
                "remaining",
                "program_sha256",
                "trace_sha256",
            )
        }
        if key in full:
            case = full[key]
            a, b = old[key]
            proposal = proposed[key]
            require(proposal["owner"] in case["owners"], "wrong owner")
            out.update(
                earlier_review=review[key]["review"],
                surface=review[key]["surface"],
                owner=proposal["owner"],
                scope=proposal["scope"],
                fact=proposal["fact"],
                owners=len(case["owners"]),
                references=case["anchors"],
                unresolved_references=case["unverified"],
                reader=case["readers"][0],
                entry_stop=stop(entry[key]),
                full_stop=stop(case),
                isolated_stop=checks["isolated"].get(key, ""),
                damage_stop=checks["damage"].get(key, ""),
                clock_before=a,
                clock_after=case["clock"],
                capacity_before=b,
                capacity_after=case["capacity"],
            )
        yield out


def main():
    a, b, c, d = sys.argv[1:]
    report = paired(a, b, REPORT)
    rows = list(build(report, paired(c, d, CHECK)))
    buf = io.StringIO()
    writer = csv.DictWriter(
        buf,
        fieldnames=list(dict.fromkeys(k for r in rows for k in r)),
        lineterminator="\n",
    )
    writer.writeheader()
    writer.writerows(rows)
    (TABLES / "transfer.csv").write_bytes(buf.getvalue().encode())
    print(len(rows), digest(buf.getvalue().encode()))


if __name__ == "__main__":
    main()
