"""Offline comparisons. Expected outcomes never enter the engine."""

import json
import os
import subprocess
from copy import deepcopy
from pathlib import Path

from semantic_lifting.reviewed import canonical, digest, require


def replay(out, cases, vectors):
    binary = Path(os.environ["CARGO_TARGET_DIR"]) / "release/interactions"
    path = out / "request.json"
    results = []
    rejected = 0

    def call(batch, reject=False):
        nonlocal rejected
        path.write_bytes(canonical(batch))
        proc = subprocess.run(
            [binary, out, out / "spell_acid_splash.json", path],
            capture_output=True,
            check=False,
        )
        if reject:
            require(
                proc.returncode == 1
                and b"InvalidRequest" in proc.stderr
                and not proc.stdout,
                str(proc),
            )
            rejected += 1
            return None
        require(proc.returncode == 0, proc.stderr.decode())
        result = json.loads(proc.stdout)
        results.append(result)
        return result

    for row in vectors:
        facts = deepcopy(row["facts"])
        actual = call(facts)
        require(
            {k: actual[k] for k in ("applies", "unresolved")} == row["expected"],
            row["id"],
        )
        facts["effects"].reverse()
        require(call(facts) == actual, "order " + row["id"])

    def trial(name):
        snapshot = cases[name]
        return {
            "snapshot": snapshot,
            "expected": digest(canonical(snapshot)),
            "caster": "caster",
            "target": "target",
            "scope": "character",
            "base": 3,
            "dc": 15,
            "maintenance_base": 1,
            "answers": {},
            "cast": {
                "action": "spell_acid_splash",
                "ruleset": "srd-5.2.1",
                "level": {"character": 5},
                "id": "hit",
                "faces": [5, 6],
            },
        }

    def answer(batch, plan, faces):
        batch["answers"][plan["stage"]] = {
            "request": plan["request"],
            "d20": faces,
            "dice": {"new": 3, "minus": 1} if plan["dice"] else {},
        }
        return call(batch)

    def taken(result):
        return result["resolution"]["proposal"]["allocation"]["targets"]["target"][
            "taken"
        ]

    for name, reason in [("unknown", "recency"), ("incomparable", "potency")]:
        hold = call(trial(name))
        require(reason in hold["missing"].values() and "initial" not in hold, "hold")
    # Deliberately perturb only the boundary, outside the pinned fixtures.
    for source in ("condition", "effect"):
        unknown = deepcopy(trial("mixed"))
        if source == "condition":
            unknown["snapshot"]["conditions"]["target"] = ["unreviewed"]
        else:
            unknown["snapshot"]["base"]["effects"]["new"]["rule"] = "unreviewed"
        unknown["expected"] = digest(canonical(unknown["snapshot"]))
        require(call(unknown)["missing"] == source + " coverage", "unknown provider")
    tied = deepcopy(trial("mixed"))
    spans = tied["snapshot"]["spans"]
    spans["new"]["start"] = spans["old"]["start"]
    tied["expected"] = digest(canonical(tied["snapshot"]))
    require(call(tied)["authority"] == "current_turn_authority", "tie")
    spans["old"]["cast_order"] = 2
    spans["new"]["cast_order"] = 1
    tied["expected"] = digest(canonical(tied["snapshot"]))
    require(call(tied)["selection"]["suppressed"] == ["new"], "adjudication")
    batch = trial("mixed")
    first = call(batch)
    plan = first["initial"]
    require(
        first["selection"]["suppressed"] == ["old"]
        and plan["mode"] == "normal"
        and plan["dice"] == {"new": 4, "minus": -4}
        and plan["bonus"] == 1,
        "roll contributions",
    )
    require(taken(answer(batch, plan, [12])) == 0, "meeting DC")
    second = answer(batch, plan, [11])
    check = second["check"]
    require(second["initial"]["total"] == 14 and "resolution" not in second, "pending")
    require(
        check["ability"] == "constitution"
        and check["dc"] == 10
        and check["dice"] == plan["dice"]
        and check["bonus"] == 1
        and check["mode"] == "normal"
        and sum(c["applies"] for c in check["trace"]) == 2,
        "scope",
    )
    for face, kind in [(6, "end"), (7, "maintained")]:
        result = answer(batch, check, [face])
        require(
            taken(result) == 11
            and result["maintenance"] == {"id": "held", "kind": kind},
            "concentration",
        )
        require(call(batch) == result, "unstable retry")
    for name, mode, total in [
        ("advantage", "advantage", 20),
        ("disadvantage", "disadvantage", 7),
    ]:
        sample = trial(name)
        req = call(sample)["initial"]
        require(req["mode"] == mode and req["count"] == 2, "category")
        require(answer(sample, req, [2, 17])["initial"]["total"] == total, "keep")
    forced = call(trial("automatic"))
    require(
        forced["initial"]["forced"]
        and "request" not in forced["initial"]
        and taken(forced) == 11,
        "override",
    )
    for name, amount in [
        ("stronger", 11),
        ("restored", 5),
        ("protected", 11),
        ("down", 11),
    ]:
        sample = trial(name)
        result = answer(sample, call(sample)["initial"], [1])
        require(taken(result) == amount, name)
        if name in ("protected", "down"):
            decision = result["resolution"]["report"]["maintenance"]["held"]
            if name == "protected":
                require(decision["kind"] == "protected", "exception")
            else:
                require(
                    decision["kind"] == "end" and decision["cause"] == "incapacitated",
                    "terminal",
                )
    changed = deepcopy(batch)
    changed["answers"]["initial"]["d20"] = [10]
    call(changed, True)
    for key, value in [("expected", "stale"), ("dc", 16), ("base", 4)]:
        call({**batch, key: value}, True)
    for key, value in [
        ("d20", [21]),
        ("d20", [1, 1]),
        ("dice", {"new": 5, "minus": 1}),
        ("dice", {"old": 3, "minus": 1}),
        ("request", plan["request"]),
    ]:
        bad = deepcopy(batch)
        bad["answers"]["maintenance"][key] = value
        call(bad, True)
    call({**batch, "cast": {**batch["cast"], "saves": []}}, True)
    call({**trial("automatic"), "answers": batch["answers"]}, True)
    print(
        "overlap",
        len(vectors),
        "snapshots",
        len(cases),
        "accepted",
        len(results),
        "rejected",
        rejected,
        "digest",
        digest(canonical(results)),
    )
