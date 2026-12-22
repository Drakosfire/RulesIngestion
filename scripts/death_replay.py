"""Frozen outcome comparisons. No expected fields enter the Rust requests."""

import json
import os
import subprocess
from pathlib import Path
from zipfile import ZipFile

from scripts.concentration_replay import request, spell_input
from scripts.mitigation_replay import state
from semantic_lifting.reviewed import canonical, digest, require

START = {"start": {"owner": "owner"}}


def medicine(total):
    return {
        "medicine": {
            "ability": "Wisdom",
            "skill": "Medicine",
            "action": "Help",
            "total": total,
        }
    }


def damage(amount, critical=False, rulings=None):
    return {
        "damage": {
            "kind": "Fire",
            "incoming": amount,
            "choices": {"critical": critical, "rulings": rulings or {}},
        }
    }


def initial(f):
    return state(
        "owner",
        f.get("current_hp", f.get("hp", 0)),
        f.get("maximum_hp", f.get("maximum_hit_points", 20)) or 20,
        f.get("temporary_hp", f.get("old", 0)),
        "Fire",
        (
            f.get("resistance_count", 0),
            f.get("vulnerability_count", 0),
            int(f.get("immune", False)),
        ),
        f.get("adjustment", 0),
    )


def history(f, *events):
    monster = f.get("monster") or f.get("death_rule_scope") == "ordinary_monster_death"
    scope = (
        "monster_as_character"
        if f.get("gm_treats_as_character")
        else "monster"
        if monster
        else "character"
    )
    actor = {
        "scope": scope,
        "dead": not f.get("alive", True),
        **{
            k: f[k]
            for k in ("stable", "successes", "failures", "other_unconscious")
            if k in f
        },
    }
    return {
        "state": initial(f),
        "actor": actor,
        "events": [{"tick": i, "event": e} for i, e in enumerate(events, 1)],
    }


def save(prompt, face, total):
    return {"save": {"id": prompt["id"], "natural": face, "total": total}}


def score(call, row):
    f = row["facts"].copy()
    kind = row.get("kind", "hit")
    if kind == "damage":
        f.update(hp=100, maximum_hp=100)
        return call(history(f, damage(f["damage"])))["trace"][0]["allocation"]["taken"]
    if kind == "healing":
        return call(history(f, {"healing": {"amount": f["offered_hp"]}}))["trace"][0][
            "healing"
        ]
    if kind == "drop":
        if f["maximum_hp"] == 0:
            event = "maximum_zero"
            f.update(hp=10, maximum_hp=10)
        else:
            event = damage(f["damage"])
        a = call(history(f, event))["actor"]
        return {
            "hp": a["hp"],
            "state": "unconscious_at_zero" if a["state"] == "dying" else a["state"],
            **({"cause": a["cause"]} if a["cause"] else {}),
        }
    if kind == "death_save":
        start = (
            START
            if f["event"] == "start_of_own_turn"
            else {"start": {"owner": "other"}}
        )
        if row["id"] == "living_monster_using_character_rules_can_make_save":
            f.update(monster=True, gm_treats_as_character=True)
        prompt = call(history(f, start))["prompt"]
        if not prompt:
            return None
        a = call(history(f, start, save(prompt, f["roll"], f.get("total", f["roll"]))))[
            "actor"
        ]
        return {
            **{k: a[k] for k in ("successes", "failures", "hp")},
            "state": "conscious_if_only_zero_hp_unconsciousness"
            if a["state"] == "alive" and not a["sources"]
            else a["state"],
        }
    if kind == "hit":
        if row.get("id") == "critical_hit_at_zero_ends_stable":
            f["stable"] = True
        result = call(
            history(f, damage(f["damage"], f.get("critical", False), f.get("rulings")))
        )
        a = result["actor"]
        base = {"actual_hp": a["hp"], "temporary_hp": a["temporary"]}
        if result["hold"]:
            return {**base, "adjudication": [result["hold"]]}
        if f["hp"] == 0:
            base.update({k: a[k] for k in ("failures", "stable", "dead")})
        return base
    if kind == "stabilize":
        return call(history(f, medicine(f["medicine_total"])))["actor"]["stable"]
    if kind == "untreated_recovery":
        a = call(
            history(
                f,
                {"recovery": {"hours": f["recovery_hours_rolled_on_d4"]}},
                {"elapse": {"hours": f["elapsed_hours"]}},
            )
        )["actor"]
        return {
            "hp": a["hp"],
            "remains_unconscious_from_zero_hp": "zero_hp" in a["sources"],
        }
    require(kind == "buffer_event", "unrecognized fixture")
    if f["event"] == "finish_long_rest":
        return {
            "temporary_hp": call(
                history({"hp": 5, "temporary_hp": 4}, "finish_long_rest")
            )["actor"]["temporary"]
        }
    a = call(
        history(
            f, {"temporary": {"offer": f["offer"], "take": f["choice"] == "take_new"}}
        )
    )["actor"]
    base = {"temporary_hp": a["temporary"], "healing": a["hp"] > f["hp"]}
    if f["hp"] == 0:
        base["restores_consciousness"] = not a["incapacitated"]
    return base


def controls(call, vectors):
    for v in vectors:
        f = v["facts"]
        req = request()
        del req["terminal"]
        batch = {
            "request": req,
            "actors": {"owner": {"scope": "character"}},
            "hit": {
                "source": "hit",
                "kind": "Fire",
                "incoming": f["damage"],
                "state": initial(f),
            },
        }
        result = call(batch)
        if f["constitution_save_total"] is not None:
            (token,) = result["pending"]
            req["answers"] = [
                {"id": token, "answer": {"total": f["constitution_save_total"]}}
            ]
            result = call(batch)
        hit = result["allocation"]["targets"]["owner"]
        active = result["effects"]["sleep1"]
        actor = result["life"]["owner"]
        status = {
            "dead": "dead",
            "dying": "unconscious_at_zero",
            "alive": "not_at_zero",
        }[actor["state"]]
        actual = {
            "damage_taken": hit["taken"],
            "temporary_hp": actor["temporary"],
            "actual_hp": actor["hp"],
            "hp_state": status,
            **active["status"],
        }
        require(actual == v["expected"], str((actual, v["expected"])))
        ended = actual["concentration"].startswith("ended")
        frame = active["frame"]
        require(frame["maintained"] != ended and frame["tick"] == 10, "maintenance")
        for target in frame["targets"].values():
            require(
                bool(target["owned"]) != ended and bool(target["pending"]) != ended,
                "cleanup",
            )
        require("external" in frame["targets"]["a"]["active"], "independent source")
        if actor["hp"] == 0:
            require(
                result["settled"]
                and not result["pending"]
                and actor["incapacitated"] != actor["dead"],
                "termination",
            )
    req["terminal"] = {"owner": "dead"}
    call(batch, True)
    loss = {
        "request": request(),
        "actors": {"owner": {"scope": "character"}},
        "maximum_zero": {"source": "loss", "state": initial({"hp": 10})},
    }
    result = call(loss)
    active = result["effects"]["sleep1"]
    require(
        result["settled"]
        and result["life"]["owner"]["dead"]
        and not active["frame"]["maintained"]
        and active["status"] == {"concentration": "ended_by_death"},
        "maximum loss without hit",
    )
    # A genuine zero-HP hit may need two successive decisions. Resume from the same snapshot.
    hit = {
        "source": "at-zero",
        "kind": "Fire",
        "incoming": 10,
        "state": initial({"hp": 0, "maximum_hp": 10, "temporary_hp": 12}),
    }
    req = request()
    req["effects"] = []
    buffered = {
        "request": req,
        "actors": {"owner": {"scope": "character", "stable": True}},
        "hit": hit,
    }
    first = "fully_absorbed_damage_trigger"
    second = "lethal_threshold_damage_basis"
    for key in (first, second):
        result = call(buffered)
        require(
            len(result["holds"]) == 1
            and list(result["holds"][0]["allocation"]) == [key],
            "ruling order",
        )
        buffered.setdefault("rulings", {}).setdefault("owner", {})[key] = "damage_taken"
    result = call(buffered)
    require(result["settled"] and result["life"]["owner"]["dead"], "joint adjudication")
    buffered["rulings"]["owner"] = {first: "hp_penetrating_damage"}
    result = call(buffered)
    require(
        result["settled"] and result["life"]["owner"]["stable"], "second ruling moot"
    )
    buffered["rulings"]["owner"] = {first: "invalid"}
    call(buffered, True)
    circle = spell_input(
        "spell_circle_of_death",
        {"slot": 6},
        [1, 2, 3, 4, 5, 6, 7, 7],
        {"owner": False, "other": False},
    )
    circle["actors"] = {k: {"scope": "character"} for k in ("owner", "other")}
    circle["states"] = [
        state(k, 7, 20, t, "Necrotic") for k, t in (("owner", 20), ("other", 0))
    ]
    result = call(circle)
    require(
        result["settled"]
        and not result["effects"]["sleep1"]["frame"]["maintained"]
        and result["life"]["owner"]["state"] == "dying"
        and result["life"]["other"]["dead"],
        "shared spell",
    )


def sequences(call):
    f = {"hp": 7, "maximum_hp": 20}
    events = [damage(26, True)]
    drop = call(history(f, *events))["trace"][0]
    a = drop["actor"]
    require(
        a["state"] == "dying"
        and a["failures"] == 0
        and drop["drop_held"]
        and a["incapacitated"]
        and a["prone"],
        "drop boundary",
    )
    c = a["consequences"]
    require(
        c["attack_advantage"]
        and c["critical_distance_ft"] == 5
        and c["automatic_fail_abilities"] == ["strength", "dexterity"]
        and c["speed"] == 0
        and not c["can_increase"]
        and not c["aware"],
        "consequences",
    )
    for face, total in [(8, 10), (9, 9), (15, 15), (1, 22)]:
        events.append(START)
        p = call(history(f, *events))
        require(p == call(history(f, *events)) and not p["settled"], "retry")
        events.append(save(p["prompt"], face, total))
    require(call(history(f, *events))["actor"]["dead"], "third failure")
    call(history(f, *events, {"healing": {"amount": 1}}), True)
    f = {"hp": 0, "successes": 1, "failures": 1, "other_unconscious": ["curse"]}
    repeated = history(f, START, medicine(10))
    repeated["events"][1]["tick"] = 1
    call(repeated, True)
    opened = call(history(f, START))
    call(history(f, START, save(opened["prompt"], 21, 21)), True)
    call(history({"hp": 0, "stable": True}, {"recovery": {"hours": 5}}), True)
    call(history({"hp": 0, "stable": True, "failures": 1}, START), True)
    answer = save(opened["prompt"], 20, 2)
    call(history(f, START, START), True)
    call(history(f, START, answer, answer), True)
    healed = call(history(f, START, answer))["actor"]
    require(
        healed["hp"] == 1
        and healed["sources"] == ["curse"]
        and healed["incapacitated"]
        and healed["prone"],
        "independent ownership",
    )
    for event in (medicine(10), {"healing": {"amount": 2}}, damage(2, True)):
        closed = call(history(f, START, event))
        require(closed["settled"] and not closed["prompt"], "cancel")
        call(history(f, START, event, answer), True)
    timeline = [medicine(12), {"recovery": {"hours": 3}}, damage(1)]
    a = call(history(f, *timeline))["actor"]
    require(
        a["failures"] == 1 and not a["stable"] and a["hours_remaining"] is None,
        "interrupted recovery",
    )
    call(history(f, *timeline, {"elapse": {"hours": 3}}), True)
    require(call(history(f, *timeline, START))["prompt"], "resubscribe")
    require(
        call(history(f, {"healing": {"amount": 0}}))["actor"]["failures"] == 1,
        "zero healing",
    )
    require(
        call(history({"hp": 0, "failures": 2}, damage(1)))["actor"]["dead"],
        "failed from damage",
    )
    require(
        call(history({"hp": 0}, damage(0)))["hold"] == "zero_adjusted_damage_trigger",
        "numeric zero",
    )


def replay(folder, fixtures, vectors):
    records = []

    def file(key):
        return folder / (key + ".json")

    rejections = 0

    def call(batch, reject=False, policy="life"):
        nonlocal rejections
        path = file("input")
        path.write_bytes(canonical(batch))
        args = [
            Path(os.environ["CARGO_TARGET_DIR"]) / "release/life-replay",
            file(policy),
            file("subscriptions"),
            file("allocation"),
        ]
        if "events" in batch:
            args.extend(["--history", path])
        else:
            args.extend(
                [
                    file(batch["cast"]["action"]) if "cast" in batch else "--fixtures",
                    path,
                    file("sleep"),
                    file("spell_hideous_laughter"),
                ]
            )
        proc = subprocess.run(args, capture_output=True, check=False)
        if reject:
            require(
                proc.returncode == 1
                and (b"InvalidRequest" if policy == "life" else b"InvalidArtifact")
                in proc.stderr
                and not proc.stdout,
                str(proc),
            )
            rejections += 1
            return None
        require(proc.returncode == 0, str((batch, proc.stderr)))
        result = json.loads(proc.stdout)
        if "ledger" in result:
            require(
                result["settled"]
                == (not result["pending"] and not result["holds"])
                == (result["source"] in result["ledger"]),
                "ledger",
            )
        records.append(result)
        return result

    with ZipFile(fixtures) as z:

        def read(name):
            return json.loads(z.read("rules_graph/" + name + ".json"))

        pages = read("page17-damage-fixtures") + read("page18-zero-hp-fixtures")
        rows = [row for row in pages if "knockout" not in row["id"]]
        buffer = [
            v
            for case in read("srd-zero-hp-buffer-outcomes")["cases"]
            for v in case["replay"]
        ]
    require(len(rows) == 27 and len(pages) == 33 and len(buffer) == 12, "inventory")
    for i, row in enumerate(rows + buffer):
        actual = score(call, row)
        require(actual == row["expected"], str((i, row, actual)))
    controls(call, vectors)
    sequences(call)
    # Verify the admission boundary even when a modified program is rehashed.
    art = json.loads(file("life").read_bytes())
    del art["canonical_sha256"]
    art["decision"]["routes"][0]["steps"][0]["rules"]["saves"]["success_at"] += 1
    art["canonical_sha256"] = digest(canonical(art))
    file("tampered").write_bytes(canonical(art))
    call(history({"hp": 0}, START), True, "tampered")
    print(
        "rejections",
        rejections,
        "binary",
        digest(
            (Path(os.environ["CARGO_TARGET_DIR"]) / "release/life-replay").read_bytes()
        ),
    )
    print(
        "pages",
        len(rows),
        "buffer",
        len(buffer),
        "concentration",
        len(vectors),
        "records",
        len(records),
        digest(canonical(records)),
    )
