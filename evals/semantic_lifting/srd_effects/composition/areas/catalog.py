"""Publish the paired, verified audit. Casting modes never award coverage."""

import csv
import io
import json
import sys
from pathlib import Path
from semantic_lifting.reviewed import require
from ..contributions.catalog import verify
from ..held.catalog import paired

HERE = Path(__file__).resolve().parent
TABLES = HERE.parents[1] / "spell_coverage" / "results"
REPORT = "31dabd43dd69eaa3291fe5d50c0403890098f1001179121845c54eb589fc4b16"


def inventory(one, two):
    pins = json.loads((HERE / "transfer.json").read_text())["freeze"]
    prior = verify(TABLES / "contributions.csv", pins["contributions.csv"])
    report = paired(one, two, REPORT)
    rows = list(csv.DictReader(io.StringIO(prior.decode())))
    programs = report["programs"]
    held = {r["spell"] for r in rows if r["status"] == "held"}
    fresh = set(report["new"])
    require(
        len(rows) == len(report["modes"]) == 339
        and fresh == set(report["cases"])
        and fresh <= held
        and held - fresh == report["stops"].keys(),
        "inventory",
    )
    confirmed = 0
    for r in rows:
        k = r["spell"]
        row = {
            f: r[f]
            for f in (
                "spell",
                "name",
                "pages",
                "status",
                "remaining",
                "surface",
                "program_sha256",
                "trace_sha256",
            )
        }
        modes = report["modes"][k]
        row.update(
            casting_modes="|".join(modes) if isinstance(modes, list) else "",
            timing_stop=modes if isinstance(modes, str) else "",
            previous_stop=r["stop"],
            reader=r["reader"],
            stop="",
            all_stops="",
            cohort="prior" if k not in held else "held",
            settled="",
            refused="",
            other_states="",
            reviewed_obligation=r["reviewed_obligation"],
        )
        if k in fresh:
            c = report["cases"][k]
            require(
                c["accepted"] >= 2 and c["refused"] >= 5 and row["casting_modes"],
                "unverified behavior",
            )
            row.update(
                cohort="development" if k in report["controls"] else "transfer",
                status="constructed",
                reader="areas",
                settled=c["accepted"],
                refused=c["refused"],
                other_states=c["relabeled"] - c["accepted"] - c["refused"],
                reviewed_obligation=r["remaining"],
                remaining="",
                program_sha256=programs[k],
                trace_sha256=c["trace"],
            )
        elif k in held:
            stops = report["stops"][k]
            (reader,) = [x for x in stops if x.startswith("semantic_lifting.")]
            row.update(
                reader=reader.split(".")[-1],
                stop=stops[reader],
                all_stops=json.dumps(stops, sort_keys=True, separators=(",", ":")),
            )
        else:
            require(programs.get(k, "") == r["program_sha256"], "prior digest")
        if row["status"] == "constructed":
            confirmed += 1
        yield row
    require(confirmed == 65 + len(fresh), "unexpected admission")


def render(one, two):
    rows = list(inventory(one, two))
    out = io.StringIO()
    writer = csv.DictWriter(out, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return out.getvalue()


if __name__ == "__main__":
    sys.stdout.write(render(*sys.argv[1:]))
