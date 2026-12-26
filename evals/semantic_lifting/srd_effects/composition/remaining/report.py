"""Render public review tables from the two completed private receipts. No evaluation."""

import csv
import hashlib
import io
import json
import sys
from collections import Counter
from itertools import combinations
from pathlib import Path


HERE = Path(__file__).resolve().parent
PIN = "c749d40aa0357077be47431b1d7cd516359f0079b4aa0339211b6c1572e4c443"


def checked(path, pin):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != pin:
        raise ValueError("changed source " + str(path))
    return raw


def render(graph, first, second):
    pins = json.loads((HERE / "plan.json").read_bytes())["freeze"]
    observed = json.loads(checked(first, PIN))["rows"]
    checked(second, PIN)
    source = json.loads(checked(graph, pins["revision"]))["graph"]
    headers = {e["entity_id"]: {} for e in source["entities"]}
    for a in source["assertions"]:
        if a["predicate"] == "gold:field":
            path = a["metadata"]["domain_metadata"][0]["payload"]
            if len(path) == 1 and path[0] in (
                "casting_time",
                "components",
                "range",
                "duration",
            ):
                headers[a["subject_entity_id"]][path[0]] = a["value"]["value"]

    def read(path, key, delimiter=","):
        return list(
            csv.DictReader(
                io.StringIO(checked(path, pins[key]).decode()), delimiter=delimiter
            )
        )

    tables = HERE.parents[1] / "spell_coverage/results"
    old = read(tables / "composition.csv", "inventory")
    review = read(HERE / "obligations.psv", "review", "|")
    edits = json.loads(checked(HERE / "additions.json", pins["additions"]))
    answers = []
    for r in review:
        k = "spell_" + r["spell"]
        (prev,) = [x for x in old if x["spell"] == k]
        row = observed[k]
        if any(v["program"] for v in row.values()):
            raise ValueError("replay required")

        def scale(v):
            if isinstance(v, list):
                return f"levels {prev['level']}-9 allow {v[0]}-{v[-1]}"
            return v

        evidence = [
            x
            for x in edits["joins"].values()
            if x["owner"] in [k, *json.loads(prev["attempted_roles"])]
        ]
        change = edits["fields"][r["spell"]]
        answers.append(
            dict(
                spell=k,
                name=prev["name"],
                pages=prev["pages"],
                level=prev["level"],
                **{
                    x: headers[k][x]
                    for x in ("casting_time", "range", "components", "duration")
                },
                owners=" ".join(sorted(json.loads(prev["attempted_roles"]))),
                prior_stop=prev["after"],
                **{arm + "_stop": row[arm]["stop"] for arm in "ABC"},
                **{
                    arm + "_capacity": scale(row[arm].get("ceiling", "outside six"))
                    for arm in "ABC"
                },
                physical_anchors_joined=len(evidence),
                added_fields=" ".join(
                    s + "." + f for s, d in change.items() for f in d
                ),
                reusable_parts=r["reuse"],
                required_composition=r["composition"],
                remaining_behavior=r["behavior"],
                dependencies=r["dependencies"],
                disposition="held",
            )
        )
    return answers


def report(rows):
    count = Counter()
    co = Counter()
    for row in rows:
        tags = sorted(set(row["dependencies"].split()))
        count.update(tags)
        co.update(combinations(tags, 2))

    def members(tags):
        return ", ".join(
            row["name"] for row in rows if set(tags) <= set(row["dependencies"].split())
        )

    lines = [
        "# Mechanical requirements by spell",
        "",
        "Each label counts a reviewed requirement once per spell. Some are already supported in isolation. Counts overlap and cannot predict complete unlocks. The [catalog](catalog.csv) includes the remaining obligations in each case.",
        "",
        "| Requirement | Spells | Affected identities |",
        "|---|---:|---|",
    ]
    for tag, n in sorted(count.items(), key=lambda x: (-x[1], x[0])):
        lines.append(f"| {tag} | {n} | {members([tag])} |")
    lines.extend(
        [
            "",
            "## Pairs appearing together at least three times",
            "",
            "| Pair | Spells | Affected identities |",
            "|---|---:|---|",
        ]
    )
    for pair, n in sorted(co.items(), key=lambda x: (-x[1], x[0])):
        if n >= 3:
            lines.append(f"| {' + '.join(pair)} | {n} | {members(pair)} |")
    lines.extend(
        [
            "",
            "## Full review",
            "",
            "A, B and C give the observed first rejection. The behavior columns are a source review. See [trial design and interpretation](README.md) for the boundary.",
            "",
        ]
    )
    for r in rows:
        lines.extend(
            [
                "### " + r["name"],
                "",
                f"SRD {r['pages']} · Level {r['level']} · {r['casting_time']} · {r['range']} · {r['duration']} · {r['components']}",
                "",
                f"**Existing pieces** · {r['reusable_parts']}",
                "",
                r["required_composition"] + " " + r["remaining_behavior"],
                "",
                f"**First stops** · A `{r['A_stop']}` → B `{r['B_stop']}` → C `{r['C_stop']}`",
                "",
                f"**Fields added in C** · `{r['added_fields']}`",
                "",
            ]
        )
        if int(r["physical_anchors_joined"]):
            lines.extend(
                [
                    f"Reconciled physical anchors in C · {r['physical_anchors_joined']}",
                    "",
                ]
            )
        if r["C_capacity"] != "outside six":
            lines.extend(
                [
                    f"**Target counts** · A {r['A_capacity']} → B {r['B_capacity']} → C {r['C_capacity']}",
                    "",
                ]
            )
    return "\n".join(lines)


if __name__ == "__main__":
    rows = render(*map(Path, sys.argv[1:4]))
    out = Path(sys.argv[4])
    with (out / "catalog.csv").open("x") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys(), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    with (out / "review.md").open("x") as f:
        f.write(report(rows))
