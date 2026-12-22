"""Reference vectors and integration controls. Answers never enter the compiler."""

import json
import os
import subprocess
from pathlib import Path

from scripts.mitigation_replay import state
from semantic_lifting.reviewed import canonical, digest, require


def effect(action, cast, owner, targets):
    events = []
    for i, target in enumerate(targets, 1):
        event = {"tick": i, "kind": "enter", "target": target, "result": "failure"}
        if action == "sleep":
            event["traits"] = {"does_not_sleep": False, "immune_to_exhaustion": False}
        events.append(event)
    return {
        "ruleset": "srd-5.2.1",
        "action": action,
        "cast": cast,
        "owner": owner,
        "targets": targets,
        "events": events,
    }


def request():
    return {
        "ledger": ["earlier"],
        "answers": [],
        "tick": 10,
        "terminal": {},
        "effects": [effect("sleep", "sleep1", "owner", {"a": ["external"], "b": []})],
    }


def spell_input(name, level, faces, saves):
    cast = {
        "ruleset": "srd-5.2.1",
        "action": name,
        "id": "hit",
        "level": level,
        "faces": faces,
        "targets": list(saves),
        "saves": [{"target": k, "success": v} for k, v in saves.items()],
    }
    return {
        "request": request(),
        "cast": cast,
        "states": [state(k, 100, 100, 0, "Fire") for k in saves],
    }


def replay(folder, vectors):
    binary = Path(os.environ["CARGO_TARGET_DIR"]) / "release/concentration-replay"
    path = folder / "event.json"
    count = 0

    def call(batch, error=None, policy="subscriptions"):
        nonlocal count

        def file(name):
            return folder / (name + ".json")

        program = file(batch["cast"]["action"]) if "cast" in batch else "--fixtures"
        path.write_bytes(canonical(batch))
        proc = subprocess.run(
            [
                binary,
                file(policy),
                file("allocation"),
                program,
                path,
                file("sleep"),
                file("spell_hideous_laughter"),
            ],
            check=False,
            capture_output=True,
        )
        if error:
            require(
                proc.returncode == 1
                and not proc.stdout
                and error.encode() in proc.stderr,
                str(proc),
            )
            count += 1
            return None
        require(proc.returncode == 0, proc.stderr.decode())
        data = json.loads(proc.stdout)
        require(
            data["settled"] == (not data["holds"] and not data["pending"]),
            "premature settlement",
        )
        require((data["source"] in data["ledger"]) == data["settled"], "ledger")
        return data

    # The final two cases specify external terminal states. No death inference
    # and no results copied from expected fields into the request.
    terminal = [None] * 5 + ["unconscious_at_zero", "dead"]
    records = []
    for i, (v, end) in enumerate(zip(vectors, terminal, strict=True)):
        f = v["facts"]
        s = state(
            "owner",
            f["current_hp"],
            f["maximum_hp"],
            f["temporary_hp"],
            "Fire",
            (f["resistance_count"], f["vulnerability_count"], int(f["immune"])),
            f["adjustment"],
        )
        req = request()
        if end:
            req["terminal"]["owner"] = end
        batch = {
            "request": req,
            "hit": {
                "source": "hit",
                "kind": "Fire",
                "incoming": f["damage"],
                "state": s,
            },
        }
        result = call(batch)
        if f["constitution_save_total"] is not None:
            require(len(result["pending"]) == 1, "expected check")
            token = next(iter(result["pending"]))
            req["answers"] = [
                {"id": token, "answer": {"total": f["constitution_save_total"]}}
            ]
            result = call(batch)
        hit = result["allocation"]["targets"]["owner"]
        active = result["effects"]["sleep1"]
        actual = {
            "damage_taken": hit["taken"],
            "temporary_hp": hit["temporary"],
            "actual_hp": hit["hp"],
            "hp_state": end or "not_at_zero",
            **active["status"],
        }
        require(actual == v["expected"], str((i, actual, v["expected"])))
        ended = actual["concentration"].startswith("ended")
        frame = active["frame"]
        require(frame["maintained"] != ended and frame["tick"] == 10, "maintenance")
        for row in frame["targets"].values():
            require(
                bool(row["owned"]) != ended and bool(row["pending"]) != ended,
                "dependent cleanup",
            )
        require(
            "external" in frame["targets"]["a"]["active"], "independent source lost"
        )
        require(result["settled"] == (i not in {2, 4}), "hold")
        records.append(result)
    print("reviewed", len(records), digest(canonical(records)))

    # One shared roll. Two holders, overlapping recipients, independent scopes.
    circle = spell_input(
        "spell_circle_of_death",
        {"slot": 6},
        [1, 2, 3, 4, 5, 6, 7, 7],
        {"owner": False, "a": True},
    )
    req = circle["request"]
    req["effects"].append(effect("spell_hideous_laughter", "laugh", "other", {"a": []}))
    circle["states"][0]["temporary"] = 40
    opened = call(circle)
    require(call(circle) == opened and len(opened["pending"]) == 2, "stable prompts")
    prompts = {p["cast"]: (key, p["request"]) for key, p in opened["pending"].items()}
    holder, save = prompts["sleep1"]
    repeat, wis = prompts["laugh"]
    require(
        save
        == {"kind": "maintenance", "ability": "constitution", "dc": 17, "damage": 35}
        and wis == {"kind": "repeat", "ability": "wisdom", "advantage": True},
        "roles",
    )
    targets = opened["effects"]["sleep1"]["frame"]["targets"]
    require(not targets["a"]["owned"] and targets["b"]["pending"], "local wake")
    failed = {"id": holder, "answer": {"total": 16}}
    passed = {"id": holder, "answer": {"total": 17}}
    kept = {"id": repeat, "answer": {"success": False}}
    req["answers"] = [failed]
    partial = call(circle)
    require(
        list(partial["pending"]) == [repeat]
        and not partial["effects"]["sleep1"]["frame"]["maintained"],
        "independent prompt",
    )
    req["answers"] = [failed, kept]
    settled = call(circle)
    require(
        settled["settled"]
        and settled["effects"]["laugh"]["frame"]["targets"]["a"]["pending"]
        and not settled["effects"]["sleep1"]["frame"]["targets"]["b"]["pending"],
        "ownership",
    )
    require(settled["allocation"] == opened["allocation"], "duplicate damage")
    req["answers"] = [passed, {"id": repeat, "answer": {"success": True}}]
    opposite = call(circle)
    require(
        opposite["effects"]["sleep1"]["frame"]["targets"]["b"]["pending"]
        and not opposite["effects"]["laugh"]["frame"]["maintained"],
        "opposite outcomes",
    )
    for change in [
        {"answers": [failed, failed]},
        {"answers": [{"id": holder, "answer": {"success": True}}]},
        {"ledger": settled["ledger"]},
        {"tick": 11},
        {"tick": 2},
        {"effects": req["effects"][:1]},
        {"effects": req["effects"] * 2},
    ]:
        call({**circle, "request": {**req, **change}}, "InvalidRequest")
    req["answers"] = []
    corrupt = json.loads((folder / "subscriptions.json").read_bytes())
    del corrupt["canonical_sha256"]
    corrupt["decision"]["routes"][0]["steps"][0]["dc"]["minimum"] = 1
    corrupt["canonical_sha256"] = digest(canonical(corrupt))
    (folder / "corrupt.json").write_bytes(canonical(corrupt))
    call(circle, "InvalidArtifact", "corrupt")
    # When a single parent requires two decisions, resolve maintenance
    # before soliciting a repeat that may become irrelevant.
    paired = spell_input(
        "spell_circle_of_death", {"slot": 6}, [4] * 8, {"a": False, "other": False}
    )
    parent = paired["request"]
    parent["effects"] = [effect("spell_hideous_laughter", "laugh", "other", {"a": []})]
    first = call(paired)
    token, question = next(iter(first["pending"].items()))
    require(
        len(first["pending"]) == 1 and question["request"]["kind"] == "maintenance",
        "parent first",
    )
    parent["answers"] = [{"id": token, "answer": {"total": 15}}]
    stopped = call(paired)
    require(
        stopped["settled"] and not stopped["effects"]["laugh"]["frame"]["maintained"],
        "cancel dependent",
    )
    parent["answers"] = [{"id": token, "answer": {"total": 16}}]
    second = call(paired)
    key, question = next(iter(second["pending"].items()))
    require(
        question["request"]["advantage"] and question["actor"] == "a", "deferred repeat"
    )
    parent["answers"].append({"id": key, "answer": {"success": False}})
    resumed = call(paired)
    require(
        resumed["settled"] and resumed["effects"]["laugh"]["frame"]["maintained"],
        "resume",
    )
    # Both recipients wake at one tick. No holder damaged.
    two = spell_input(
        "spell_circle_of_death", {"slot": 6}, [4] * 8, {"a": False, "b": False}
    )
    local = call(two)["effects"]["sleep1"]["frame"]
    require(
        local["maintained"]
        and all(r["phase"] == "ended" for r in local["targets"].values()),
        "same tick",
    )
    acid = spell_input(
        "spell_acid_splash", {"character": 5}, [5, 5], {"owner": True, "a": True}
    )
    zero = call(acid)
    require(
        zero["settled"]
        and zero["effects"]["sleep1"]["frame"]["targets"]["a"]["pending"],
        "save prevents event",
    )
    for faces, level, dc in [([1, 1], 1, 10), ([7] * 9, 8, 30)]:
        touch = spell_input(
            "spell_inflict_wounds", {"slot": level}, faces, {"owner": False}
        )
        response = call(touch)
        require(
            next(iter(response["pending"].values()))["request"]["dc"] == dc,
            "DC boundary",
        )
    touch["states"][0]["hp"] = 3
    require(
        call(touch)["holds"][0]["reason"] == "terminal_state_required",
        "unresolved terminal state",
    )
    touch["states"][0].update(hp=0, temporary=100)
    require(
        any("allocation" in h for h in call(touch)["holds"]), "lost allocation ruling"
    )
    print(
        "shared",
        digest(canonical(settled)),
        "rejections",
        count,
        "binary",
        digest(binary.read_bytes()),
    )
