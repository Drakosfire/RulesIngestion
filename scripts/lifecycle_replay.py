"""Evaluation only. Convert supplied clock and choice facts after compilation."""

import json
import os
import subprocess
from pathlib import Path
from zipfile import ZipFile

from scripts.lifecycle_gate import CASES
from semantic_lifting.reviewed import canonical, digest, require


def invoke(out, engine, name, batch, program, *, invalid=False):
    inp = out / (name + ".requests")
    inp.write_bytes(canonical(batch))
    cmd = [engine, out / (program + ".json"), inp]
    first = subprocess.run(cmd, capture_output=True, check=False)
    if invalid:
        require(
            first.returncode and b"InvalidRequest" in first.stderr and not first.stdout,
            name,
        )
        return
    require(first.returncode == 0, first.stderr.decode())
    require(subprocess.check_output(cmd) == first.stdout, "unstable replay")
    (out / (name + ".trace")).write_bytes(first.stdout)
    return json.loads(first.stdout)


def fixtures(cases, artifact, names):
    batch = []
    triggers = {
        "initial": "enter",
        "repeat": "turn_end",
        "damage_target": "target_takes_damage",
        "legal_wake": "actor_within_5_ft_spends_action_to_wake_target",
        "end_concentration": "end_maintenance",
    }
    for c in cases:
        targets = {
            k: [
                names.get(condition, condition)
                for flag, condition in (
                    ("prone", "prone"),
                    ("external_unconscious", "unconscious"),
                )
                if facts.get(flag)
            ]
            for k, facts in c["actors"].items()
        }
        events = []
        for tick, event in enumerate(c["events"], 1):
            e = {
                "tick": tick,
                "kind": triggers[event["kind"]],
                "target": event.get("target"),
            }
            if event["kind"] in ("initial", "repeat"):
                e.update(
                    traits={
                        "does_not_sleep": event.get("automatic_success", False),
                        "immune_to_exhaustion": False,
                    },
                    voluntary=event.get("choose_failure", False),
                    result=event.get("result"),
                )
            events.append(e)
        batch.append(
            {
                "cast": "cast-1",
                "owner": c["caster"],
                "action": artifact["rule_id"],
                "ruleset": artifact["ruleset_id"],
                "targets": targets,
                "events": events,
            }
        )
    return batch


def snapshot(result, names):
    f = result["proposal"]
    phases = {
        "unspecified": "repeat_success_lifecycle_unspecified",
        "sustained": "unconscious",
    }
    actors = {}
    for k, r in f["targets"].items():
        actors[k] = {
            "phase": phases.get(r["phase"], r["phase"]),
            **{
                flag: names.get(flag, flag) in r["active"]
                for flag in ("incapacitated", "prone", "unconscious")
            },
        }
        require(
            (r["pending"] is not None) == (r["phase"] == "pending"), "pending drift"
        )
    return {"concentration": f["maintained"], "actors": actors}


def score(args, programs):
    engine = Path(os.environ["CARGO_TARGET_DIR"]) / "release/effect-replay"
    with ZipFile(args.archive) as z:
        cases = json.loads(z.read(CASES))["cases"]
    require(
        len(cases) == len({c["id"] for c in cases}) == 14
        and set(programs) == {"base", "renamed"},
        "inventory",
    )
    for label, program in programs.items():
        names = args.rename if label == "renamed" else {}
        inputs = fixtures(cases, program, names)
        results = invoke(args.out, engine, label, inputs, label)
        for case, row in zip(cases, results, strict=True):
            require(
                row["artifact"] == program["canonical_sha256"]
                and row["sources"] == program["decision"]["lifecycle"]["proof"],
                "trace identity",
            )
            require(snapshot(row, names) == case["expected"], case["id"])
            require(len(row["trace"]) == len(case["events"]), "tick count")
        print(label, len(results), digest((args.out / (label + ".trace")).read_bytes()))
    extra = {
        "ruleset": programs["base"]["ruleset_id"],
        "action": args.action,
        "owner": "caster",
        "cast": "instance",
        "targets": {"caster": [], "other": []},
    }
    first = {
        "kind": "enter",
        "tick": 1,
        "target": "other",
        "result": "failure",
        "traits": {"does_not_sleep": False, "immune_to_exhaustion": False},
    }
    second = dict(first, tick=2, target="caster")
    combined = dict(extra, events=[first, second])
    row = invoke(args.out, engine, "chain", [combined], "base")[0]
    require(
        row["trace"][0]["proposal"]["maintained"]
        and not row["proposal"]["maintained"]
        and all(
            not v["pending"] and not v["owned"]
            for v in row["proposal"]["targets"].values()
        ),
        "same tick",
    )
    require(
        any("interrupt" in item for item in row["trace"][1]["proof"]), "causal trace"
    )
    for label, events in {
        "early": [dict(first, kind="turn_end")],
        "duplicate": [first, first],
        "missing": [dict(first, result=None)],
        "late": [first, second, dict(first, tick=3, kind="turn_end")],
        "other": [first, dict(second, kind="turn_end")],
        "cancelled": [
            first,
            {"tick": 2, "kind": "target_takes_damage", "target": "other"},
            dict(first, tick=3, kind="turn_end"),
        ],
    }.items():
        invoke(
            args.out, engine, label, [dict(extra, events=events)], "base", invalid=True
        )
    print("chain and six rejected histories passed", digest(engine.read_bytes()))


def transfer(args, programs):
    """Predictions fixed before inspecting compiled transfer behavior."""
    program = programs["base"]
    engine = Path(os.environ["CARGO_TARGET_DIR"]) / "release/effect-replay"

    def trial(events, owner="actor", external=()):
        return {
            "cast": "cast-2",
            "owner": owner,
            "action": args.action,
            "ruleset": program["ruleset_id"],
            "targets": {"t": list(external)},
            "events": [
                {"tick": idx, "kind": kind, "target": "t", "result": value}
                for idx, (kind, value) in enumerate(events, 1)
            ],
        }

    start = ("enter", "failure")
    hurt = ("takes_damage", "failure")
    turn = ("end_of_own_turn", "failure")
    batch = [
        trial([start]),
        trial([start], "t"),
        trial([start, turn, hurt, turn]),
        trial([start, turn, ("takes_damage", "success")]),
        trial([start, hurt, ("end_of_own_turn", "success")]),
        trial([start, ("end_of_own_turn", "success")], external=["prone"]),
        trial([("enter", "success")]),
    ]
    rows = invoke(args.out, engine, "transfer", batch, "base")

    def state(i):
        return rows[i]["proposal"]["targets"]["t"]

    for i in (0, 2):
        r = state(i)
        require(
            rows[i]["proposal"]["maintained"]
            and set(r["owned"]) == {"incapacitated", "prone"}
            and r["pending"]
            and r["blocked"] == ["prone"],
            "multi-grant and rearm",
        )
    for i in (1, 3, 4, 5):
        r = state(i)
        require(
            not rows[i]["proposal"]["maintained"]
            and not r["owned"]
            and r["pending"] is None
            and r["active"] == (["prone"] if i == 5 else []),
            "release",
        )
    require(any("interrupt" in x for x in rows[1]["trace"][0]["proof"]), "holder")
    require(not state(6)["active"] and not state(6)["pending"], "initial success")
    for row in rows:
        for tick in row["trace"]:
            save = next(x for x in tick["proof"] if "success" in x)
            require(
                save["ability"] == "wisdom"
                and save["advantage"] == (tick["event"]["kind"] == "takes_damage"),
                "trigger modifier",
            )
    invoke(
        args.out,
        engine,
        "foreign",
        [trial([start, ("turn_end", "success")])],
        "base",
        invalid=True,
    )
    print(
        "transfer",
        len(rows),
        "plus foreign boundary rejection",
        digest((args.out / "transfer.trace").read_bytes()),
    )
