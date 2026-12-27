"""Compare complete historical receipts using the old binary as a test oracle."""

from collections import Counter, defaultdict
from contextlib import ExitStack
from copy import deepcopy
import json
from unittest.mock import patch
from scripts import (
    action_link_cases as attacks,
    linked_cases as saves,
    grant_cases,
    save_grant_cases,
    compose_cases as early,
    common_replay,
)
from semantic_lifting.reviewed import digest, canonical, require


def request(q):
    """Represent the adjudicated total and explicit neighborhood, never invent faces."""
    q = deepcopy(q)
    if "saves" not in q:
        return q
    saves = q.pop("saves")
    target = q["target"]
    members = [dict(id=target, distance=0)]
    if "face" in q:
        strike = dict(actor=target, face=q.pop("face"), distance=q["distance"])
        if "hit" in q:
            strike["damage"] = q.pop("hit")
        q["strikes"] = [strike]
        members.extend(q.pop("neighbors"))
        q["area"] = dict(
            kind="center", center=target, members=[m["id"] for m in members]
        )
    q["selected"] = [
        dict(
            actor=m["id"],
            distance=m["distance"],
            immunities=[],
            independent=[],
            roll=saves.get(m["id"]),
        )
        for m in members
    ]
    return q


def receipt(row, program, q, context):
    """Translate provenance pins and the old ordered trace. Keep all allocated state."""
    row = deepcopy(row)
    if "payment" in row and "context" in row["payment"]:
        require(row["payment"]["context"] == context, "reaction pin")
        row["payment"]["context"] = "verified"
    v = row.get("result", {})
    for r in (v, v.get("saves") or {}):
        if "program" in r:
            require(r["program"] == digest(canonical(program)), "program pin")
            r["program"] = "verified"
    if "saves" not in q or not v or "ports" not in program:
        return row
    # Only two early hosts supplied totals and expected sequential traces.
    trace = []
    if "face" in q:
        (hit,) = v["attacks"]
        trace.append(
            dict(
                hit=hit["hit"],
                critical=hit["critical"],
                total=q["face"] + q["grant"]["attack"],
            )
        )
        if "impact" in hit:
            trace.append(hit["impact"])
        v = v["saves"]
    trace.append(dict(success={k: r["success"] for k, r in v["applied"].items()}))
    trace.extend(v["impacts"])
    row["result"] = dict(trace=trace)
    return row


def qualification(paths, rows):
    baseline = json.loads(paths["providers"].read_bytes())
    initial = baseline["composed"]
    linked = {k: v["program"] for k, v in baseline["linked"].items()}
    current = {k: v["program"] for k, v in rows.items()}
    records = defaultdict(list)
    contexts = {}

    def compare(previous, cases):
        expected = common_replay.batch(
            dict(paths, probe=paths["reference"]), previous, cases=cases
        )
        new = {k: current[k] for k in previous}
        requests = [request(q) for q in cases]
        for q in requests:
            if q.get("context") in contexts:
                q["context"] = contexts[q["context"]]
        actual = common_replay.batch(paths, new, cases=requests)
        for i, (q, a, b) in enumerate(zip(cases, expected, actual, strict=True)):
            key = q["action"]
            if a["status"] == "ask":
                require(
                    b["status"] == "ask"
                    and len(b["context"]) == 64
                    and b["context"] != a["context"],
                    "context binding",
                )
                contexts[a["context"]] = b["context"]
            else:
                left = receipt(a, previous[key], q, q.get("context"))
                right = receipt(b, new[key], q, requests[i].get("context"))
                require(
                    canonical(left) == canonical(right),
                    f"receipt drift {key} {i} {a['status']} {b['status']} "
                    + str(
                        [
                            (k, str(left.get(k))[:160], str(right.get(k))[:160])
                            for k in left.keys() | right.keys()
                            if left.get(k) != right.get(k)
                        ]
                    ),
                )
            records[key].append((b["status"], digest(canonical(b))))
        # Existing assertions run on their native wire trace after exact comparison.
        return expected

    with ExitStack() as stack:
        for provider in (attacks, saves, early, grant_cases, save_grant_cases):
            stack.enter_context(patch.object(provider, "run", compare))
        early.replay(
            {k: initial[k] for k in (early.A, early.B, early.C, early.D, early.E)}
        )
        key = "spell_invisibility"
        grant_cases.exercise(key, initial[key]["program"])
        key = "spell_blindness_deafness"
        save_grant_cases.exercise(
            key, initial[key]["program"], "blinded", "glossary_deafened"
        )
        saves.controls({}, linked)
        saves.sunlight(saves.SUN, linked[saves.SUN], "blinded")
        saves.illusion(
            saves.ILLUSION, linked[saves.ILLUSION], "spell_phantasmal_killer_effect"
        )
        attacks.attacks({}, linked)
        attacks.drain(attacks.DRAIN, linked[attacks.DRAIN])
    synthetic = attacks.independent(current)
    return {
        k: dict(counts=dict(Counter(x for x, _ in v)), sha256=digest(canonical(v)))
        for k, v in records.items()
    }, synthetic


def qualify(paths, out):
    rows = json.loads(paths["programs"].read_bytes())["rows"]
    reports, synthetic = qualification(paths, rows)
    worker, _ = common_replay.qualify(paths, out)
    complete = {k for k, v in rows.items() if not v["program"]["held"]}
    paid = {k for k, v in reports.items() if v["counts"].get("settled")}
    active = set(worker["settled"]) | worker["stages"].keys()
    require(
        active | paid == complete and len(complete) == 55 and len(paid) == 15,
        "incomplete receipts",
    )
    require(
        complete - active <= paid and not reports[saves.SUN]["counts"].get("settled"),
        "partial leak",
    )
    return dict(worker=worker, reports=reports, synthetic=synthetic), dict(
        baseline=len(active),
        offline=len(paid - active),
        settled=len(complete),
        holds=sum(v["counts"].get("hold", 0) for v in reports.values()),
        partial=reports[saves.SUN]["counts"]["component"],
        synthetic=synthetic,
    )
