"""Drive only the pending requests of the release binary."""

import json
import os
import subprocess
from copy import deepcopy
from pathlib import Path

from semantic_lifting.reviewed import canonical, digest, require


def replay(out, cases):
    path = out / "attempt.json"
    cmd = [Path(os.environ["CARGO_TARGET_DIR"]) / "release/attacks", out, path]
    results = []
    rejected = 0

    def call(data, invalid=False):
        nonlocal rejected
        path.write_bytes(canonical(data))
        p = subprocess.run(cmd, capture_output=True, check=False)
        if invalid:
            require(
                p.returncode == 1 and b"InvalidRequest" in p.stderr and not p.stdout,
                str(p),
            )
            rejected += 1
            return None
        require(p.returncode == 0, str((p.stderr, data["answers"][-1:])))
        return json.loads(p.stdout)

    def trial(
        name,
        targets=(),
        faces=(),
        *,
        mode="normal",
        tier=2,
        save=1,
        ordered=True,
        apply=False,
        hold=None,
    ):
        snapshot = cases[name]
        data = {
            "snapshot": snapshot,
            "expected": digest(canonical(snapshot)),
            "cast": "cast",
            "eligible": {
                k: {
                    "scope": "character",
                    "advantage": mode in ("advantage", "both"),
                    "disadvantage": mode in ("disadvantage", "both"),
                }
                for k in ("a", "b")
            },
            "ordered": ordered,
            "answers": [],
            "ledger": [],
        }
        prompts = []
        for _ in range(60):
            result = call(data)
            require(call(data) == result, "interrupted replay changed")
            if result["status"] != "ask":
                break
            require(set(result) == {"status", "decision", "request"}, "partial writes")
            q = result["decision"]
            prompts.append(q)
            kind = q["kind"]
            if kind == "slot":
                require(q["options"] == [2, 3], "slot choices")
                value = tier
            elif kind == "targets":
                require(len(targets) == q["count"], str(q))
                value = targets
            elif kind == "damage":
                value = {"faces": [5] * q["count"], "apply": apply}
            else:
                require(kind in ("attack", "concentration"), str(q))
                face = faces[q["index"]] if kind == "attack" else save
                value = {
                    "d20": face if isinstance(face, list) else [face],
                    "dice": {k: 2 for k in q["dice"]},
                }
            data["answers"].append({"request": result["request"], "value": value})
        results.append(result)
        if hold:
            require(result == {"status": "hold", "reason": hold}, str(result))
            return None
        require(result["status"] == "proposal", str(result))
        require(
            ("slot" in [p["kind"] for p in prompts]) == (name == "rays"), "slot scope"
        )
        return result["events"], result, data

    for level, n in [(1, 1), (5, 2), (6, 2), (11, 3), (17, 4)]:
        for action, count, dice in [("eldritch_blast", n, 1), ("fire_bolt", 1, n)]:
            events, proposal, _ = trial(
                action + str(level), ["a"] * count, [12] * count
            )
            require(
                len(events) == count
                and all(e["damage"] == 5 * dice for e in events)
                and events[-1]["life"]["hp"] == 50 - 5 * count * dice
                and proposal["payment"] is None,
                "scaling",
            )
    events, _, data = trial("verified", ["a", "b"], [9, 20], apply=True)
    require(
        [e["damage"] for e in events] == [9, 14]
        and events[1]["critical"]
        and events[0]["roll"]["total"] == 16,
        "critical bonus",
    )
    events, _, _ = trial("verified", ["a", "b"], [9, 8])
    require(events[0]["damage"] == 5 and events[1]["damage"] == 5, "optional split")
    for mode, face, hit in [
        ("advantage", [1, 20], True),
        ("disadvantage", [1, 20], False),
        ("both", 8, False),
    ]:
        events, _, _ = trial("eldritch_blast6", ["a", "b"], [face, face], mode=mode)
        require(events[0]["hit"] == hit and ("damage" in events[0]) == hit, "mode")
    for name, face, hit in [("low", 1, False), ("high", 20, True)]:
        events, _, _ = trial(name, ["a", "a"], [face, face])
        require(all(e["hit"] == hit == e["roll"]["success"] for e in events), "natural")
    for save in (1, 9):
        events, p, _ = trial("ongoing", ["a", "a"], [7, 7], save=save)
        require(
            events[0]["allocation"]["taken"] == 2
            and events[0]["maintenance"]["held"]["dc"] == 10
            and events[1]["hit"] == (save == 9)
            and p["ended"] == (["held"] if save == 1 else []),
            "between hits",
        )
        if save == 9:
            require(
                events[1]["life"]["hp"] == 46 and "held" in events[1]["maintenance"],
                "per hit",
            )
    for slot in (2, 3):
        events, p, _ = trial(
            "rays", ["a", "b", "a", "b"][: slot + 1], [9, 20, 1, 10], tier=slot
        )
        require(
            p["payment"] == {"slot": slot, "spent": 1, "remaining": 3 - slot}
            and events[0]["life"]["hp"] == 45
            and events[1]["life"]["hp"] == 30
            and not events[2]["hit"]
            and len({e["source"] for e in events}) == slot + 1,
            "rays",
        )
        if slot == 3:
            require(events[3]["life"]["hp"] == 20, "split repeat")
    trial("unverified", hold="unverified bonus")
    trial("missing", ["a", "a"], hold="AC")
    trial("verified", ordered=False, hold="attack order")
    trial("fragile", ["a", "a"], [10], hold="changed life state")
    for key, value in [
        ("cast", "another"),
        ("expected", "stale"),
        ("ledger", ["cast"]),
        ("answers", data["answers"] * 2),
    ]:
        call({**data, key: value}, True)
    for index, value in [
        (0, ["a", "x"]),
        (0, ["b", "a"]),
        (1, {"d20": [0], "dice": {}}),
        (2, {"faces": [11], "apply": True}),
        (-1, {"faces": [1], "apply": True}),
    ]:
        altered = deepcopy(data)
        altered["answers"][index]["value"] = value
        call(altered, True)
    # Counterfactuals over qualified input. Re-bind the synthetic review
    # explicitly so these exercise coverage rather than the stale-data check.
    cases = dict(cases)

    def variant(name, base, change):
        v = deepcopy(cases[base])
        change(v)
        v["review"]["snapshot"] = digest(canonical(v["interaction"]))
        cases[name] = v

    variant(
        "minus",
        "ongoing",
        lambda v: v["interaction"]["base"]["effects"]["held"].update(rule="spell_bane"),
    )
    events, _, _ = trial("minus", ["a", "a"], [9, 11])
    require(
        not events[0]["hit"] and events[1]["hit"] and events[1]["roll"]["total"] == 16,
        "penalty",
    )
    variant(
        "foreign",
        "ongoing",
        lambda v: v["interaction"]["base"]["effects"]["held"].update(rule="unknown"),
    )
    trial("foreign", hold="effect coverage")
    variant(
        "empty",
        "rays",
        lambda v: v["review"]["grant"].update(remaining={"1": 2, "3": 0}),
    )
    trial("empty", hold="slots")
    variant("spent", "rays", lambda v: v["review"]["grant"].update(turn_spends=1))
    trial("spent", hold="turn limit")
    variant("wrong", "verified", lambda v: v["review"]["grant"].update(source="other"))
    trial("wrong", hold="feature prerequisites")
    variant("lacking", "ongoing", lambda v: v["review"].update(save_bonuses={}))
    trial("lacking", ["a", "a"], [10], hold="save bonus")
    variant(
        "blocked",
        "ongoing",
        lambda v: v["interaction"]["base"]["actors"]["a"].update(
            defenses_complete=False
        ),
    )
    trial("blocked", ["a", "a"], [10], hold="defenses")
    variant(
        "buffer",
        "ongoing",
        lambda v: v["interaction"]["base"]["actors"]["a"].update(temporary=3),
    )
    events, _, _ = trial("buffer", ["a", "a"], [7, 7], save=9)
    require(
        events[0]["life"]["temporary"] == 1 and events[1]["life"]["hp"] == 49,
        "temporary hp",
    )
    changed = deepcopy(data)
    changed["snapshot"]["ac"]["a"] = 19
    changed["expected"] = digest(canonical(changed["snapshot"]))
    call(changed, True)
    require(
        digest(canonical(results))
        == "a039ae8e6328b0468ef87db1398c8c3fb40c445f62aec2da17f6b04771122377"
        and rejected == 10,
        "reviewed transcript changed",
    )
    print(
        "attack replay",
        len(results),
        "rejected",
        rejected,
        "digest",
        digest(canonical(results)),
    )
