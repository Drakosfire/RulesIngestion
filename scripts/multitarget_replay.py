"""Only occurrence facts and requested faces enter the offline engine."""

import json
import os
import subprocess
from copy import deepcopy
from pathlib import Path

from scripts.concentration_replay import effect
from semantic_lifting.reviewed import canonical, digest, require


def trial(snapshot, action, level, faces):
    targets = ["safe", "low", "hit", "owner", "other"]
    return {
        "snapshot": snapshot,
        "expected": digest(canonical(snapshot)),
        "caster": "caster",
        "cast": {
            "action": action,
            "ruleset": "srd-5.2.1",
            "id": "hit1",
            "level": level,
            "faces": faces,
        },
        "targets": targets,
        "facts": {
            k: {
                "scope": "character",
                "bonuses": {"dexterity": 1, "constitution": 1, "wisdom": 1},
            }
            for k in targets
        },
        "histories": {
            "rest": effect(
                "sleep", "rest", "owner", {"hit": ["external"], "spare": []}
            ),
            "laugh": effect("spell_hideous_laughter", "laugh", "other", {"hit": []}),
        },
        "repeat_dc": {"laugh": 14},
        "answers": {},
        "dc": 15,
        "ledger": ["prior"],
    }


def reply(t, opened, faces):
    for key, r in opened["rolls"].items():
        if "success" in r:
            continue
        actor = json.loads(key)[-1]
        if actor in faces:
            t["answers"][key] = {
                "request": r["request"],
                "d20": [faces[actor]] * r["count"],
                "dice": {k: 3 for k in r["dice"]},
            }


def replay(out, cases):
    binary = Path(os.environ["CARGO_TARGET_DIR"]) / "release/multitarget"
    path = out / "event.json"
    results = []
    rejected = 0

    def call(t, reject=False):
        nonlocal rejected
        path.write_bytes(canonical(t))
        p = subprocess.run(
            [
                binary,
                out,
                out / (t["cast"]["action"] + ".json"),
                path,
                out / "sleep.json",
                out / "spell_hideous_laughter.json",
            ],
            capture_output=True,
            check=False,
        )
        if reject:
            require(
                p.returncode == 1 and not p.stdout and b"InvalidRequest" in p.stderr,
                str(p),
            )
            rejected += 1
            return None
        require(p.returncode == 0, p.stderr.decode())
        result = json.loads(p.stdout)
        require(result["settled"] == (result["proposal"] is not None), "partial commit")
        results.append(result)
        return result

    for name, action, level, faces, total, safe in [
        ("acid", "spell_acid_splash", {"character": 5}, [5, 6], 11, 0),
        (
            "circle",
            "spell_circle_of_death",
            {"slot": 6},
            [1, 2, 3, 4, 5, 6, 7, 7],
            35,
            17,
        ),
    ]:
        t = trial(cases[name], action, level, faces)
        start = call(t)
        require(not start["settled"] and len(start["rolls"]) == 5, str(start)[:330])
        rolls = {json.loads(k)[-1]: r for k, r in start["rolls"].items()}
        require(
            rolls["safe"]["dice"] == {"new": 4}
            and rolls["safe"]["mode"] == "normal"
            and rolls["hit"]["dice"] == {"old": 4},
            "per-recipient",
        )
        reply(t, start, {"safe": 11})
        partial = call(t)
        require(not partial["settled"] and call(t) == partial, "resume")
        reply(t, partial, {"low": 1, "owner": 1, "other": 1, "hit": 1})
        checks = call(t)
        pending = [r for r in checks["rolls"].values() if "success" not in r]
        require(
            len(pending) == 2 and all(r["dc"] == max(10, total // 2) for r in pending),
            str(checks["missing"]),
        )
        reverse = trial(cases[name], action, level, faces)
        reverse["targets"].reverse()
        reply(reverse, call(reverse), {"other": 1, "owner": 1, "hit": 1, "low": 1})
        reply(reverse, call(reverse), {"safe": 11})
        require(call(reverse) == checks, "reply order")
        # Lose a modifier to terminal damage before a later save. An equally
        # ranked older grant must resume without altering the initial save.
        boundary = deepcopy(cases[name])
        for key in ("old", "new"):
            boundary["base"]["effects"][key]["targets"].append("owner")
        fallback = trial(boundary, action, level, faces)
        opened = call(fallback)
        reply(fallback, opened, {k: 1 for k in fallback["targets"]})
        later = call(fallback)
        require(
            [
                r["dice"]
                for k, r in later["rolls"].items()
                if json.loads(k)[-1] == "owner"
            ]
            == [{"new": 4}, {"old": 4}],
            "restore after loss",
        )
        overlap = trial(boundary, action, level, faces)
        overlap["targets"].append("prior")
        overlap["facts"]["prior"] = deepcopy(overlap["facts"]["owner"])
        reply(overlap, call(overlap), {k: 1 for k in overlap["targets"]})
        held = call(overlap)
        require(
            not held["settled"] and ["owner", "maintenance order"] in held["missing"],
            "ambiguous ordering",
        )
        failed = deepcopy(t)
        reply(failed, checks, {"owner": 1, "other": 1})
        canceled = call(failed)
        require(
            canceled["settled"]
            and set(canceled["proposal"]["ended"]) == {"new", "rest", "laugh"},
            "parent ends",
        )
        reply(t, checks, {"owner": 20, "other": 20})
        repeat = call(t)
        pending = [r for r in repeat["rolls"].values() if "success" not in r]
        require(
            len(pending) == 1
            and pending[0]["mode"] == "advantage"
            and pending[0]["ability"] == "wisdom",
            "repeat",
        )
        reply(t, repeat, {"hit": 20})
        result = call(t)
        require(
            result["settled"] and result["proposal"]["ended"] == ["laugh", "new"],
            "settlement",
        )
        event = result["proposal"]["event"]
        hits = event["allocation"]["targets"]
        require(
            [hits[k]["taken"] for k in t["targets"]]
            == [safe, total, total // 2, total, total],
            "allocation",
        )
        require(
            event["life"]["low"]["incapacitated"]
            and event["ledger"] == ["hit1", "prior"],
            "life",
        )
        rest = event["effects"]["rest"]["frame"]["targets"]
        require(
            not rest["hit"]["owned"]
            and rest["spare"]["owned"]
            and "external" in rest["hit"]["active"],
            "wake",
        )
        t["targets"].reverse()
        t["answers"] = dict(reversed(list(t["answers"].items())))
        require(call(t) == result, "reorder")
        require(event["tick"] == cases[name]["base"]["tick"] + 1, "one tick")
        stale = deepcopy(t)
        stale["snapshot"]["base"]["revision"] += 1
        stale["expected"] = digest(canonical(stale["snapshot"]))
        call(stale, True)
        wrong = deepcopy(t)
        replies = wrong["answers"]
        a, b = [k for k in replies if json.loads(k)[0] == "maintenance"]
        replies[a], replies[b] = replies[b], replies[a]
        call(wrong, True)
        call({**t, "ledger": event["ledger"]}, True)
        call({**t, "expected": "stale"}, True)
        call({**t, "targets": t["targets"] + ["safe"]}, True)
        call({**t, "dc": 16}, True)
        changed = deepcopy(t)
        changed["histories"]["rest"]["owner"] = "other"
        call(changed, True)
        invalid = deepcopy(t)
        invalid["answers"].update({"foreign": next(iter(t["answers"].values()))})
        call(invalid, True)
        call(
            {
                **t,
                "answers": {
                    **failed["answers"],
                    **{
                        k: v
                        for k, v in t["answers"].items()
                        if json.loads(k)[0] == "repeat"
                    },
                },
            },
            True,
        )
    call(trial(cases["acid"], "spell_inflict_wounds", {"slot": 1}, [5, 6]), True)
    print(
        "accepted",
        len(results),
        "rejected",
        rejected,
        "digest",
        digest(canonical(results)),
    )
