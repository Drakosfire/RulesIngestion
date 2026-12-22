"""Drive the actual factory, then consume its payload with prior Rust controls."""

import json
import os
import subprocess
from copy import deepcopy
from pathlib import Path

from scripts.multitarget_replay import reply, trial
from semantic_lifting.reviewed import canonical, digest, require


def replay(out, records, snapshots):
    bins = Path(os.environ["CARGO_TARGET_DIR"]) / "release"
    path = out / "action.json"
    logs = []
    rejected = 0

    def call(cmd, data, reject=False):
        nonlocal rejected
        path.write_bytes(canonical(data))
        p = subprocess.run(cmd, capture_output=True, check=False)
        if reject:
            require(
                p.returncode == 1 and b"InvalidRequest" in p.stderr and not p.stdout,
                str(p),
            )
            rejected += 1
            return None
        require(p.returncode == 0, p.stderr.decode())
        result = json.loads(p.stdout)
        logs.append(result)
        return result

    def event(source):
        return {
            "source": source,
            "expected": digest(canonical(source)),
            "combat": {
                "event": "attempt",
                "revision": 1,
                "eligible": ["safe", "spare"],
                "remaining": deepcopy(source.get("pools", {})),
                "turn_spends": 0,
                "authorized_pools": sorted(source.get("pools", {})),
                "scaling_level": 13,
                "traits": {
                    "safe": {"immune_to_exhaustion": False, "does_not_sleep": False},
                    "spare": {"immune_to_exhaustion": False, "does_not_sleep": True},
                },
            },
            "answers": [],
        }

    def ask(t, kind=None, *, reject=False, book="factory"):
        result = call(
            [bins / "action-factory", out / (book + ".json"), out / "sleep.json", path],
            t,
            reject,
        )
        if kind:
            require(
                result.get("decision", {}).get("kind") == kind,
                str((kind, result))[:520],
            )
        return result

    def answer(t, req, value):
        t["answers"].append({"request": req["request"], "value": value})

    def settle(t, amounts, snap):
        r = ask(t)
        require(
            r["status"] == "resolve_batch"
            and r["batch"]
            == json.loads((out / "multitarget.json").read_bytes())["canonical_sha256"],
            "batch pin",
        )
        cast = r["cast"]
        artifact = out / (r["action"] + ".json")
        require(
            r["program"] == json.loads(artifact.read_bytes())["canonical_sha256"],
            "spell pin",
        )
        batch = trial(snap, r["action"], cast["level"], cast["faces"])
        batch.update(caster=r["actor"], targets=r["targets"], dc=r["dc"], cast=cast)
        batch["facts"] = {
            k: batch["facts"].get(k, batch["facts"]["safe"]) for k in r["targets"]
        }
        cmd = [
            bins / "multitarget",
            out,
            artifact,
            path,
            out / "sleep.json",
            out / "spell_hideous_laughter.json",
        ]
        begin = call(cmd, batch)
        require(
            len(begin["rolls"]) == len(amounts)
            and all(p["ability"] == r["ability"] for p in begin["rolls"].values()),
            "save scope",
        )
        reply(batch, begin, {"safe": 20, "spare": 1})
        final = call(cmd, batch)
        require(final["settled"], "not settled")
        actual = final["proposal"]["event"]["allocation"]["targets"]
        require({k: v["taken"] for k, v in actual.items()} == amounts, "amounts")

    acid, circle, touch, sleep, mira, ephanna = records
    for source, count, sides, amounts in [
        (acid, 3, 6, {"safe": 0, "spare": 9}),
        (circle, 10, 8, {"safe": 15, "spare": 30}),
        (touch, 2, 10, {"spare": 6}),
    ]:
        t = event(source)
        if source is circle:
            pick = ask(t, "payment")
            choices = pick["decision"]["options"]
            require([p["level"] for p in choices] == [6, 7], "slot levels")
            answer(t, pick, choices[-1])
        if source is touch:
            t["combat"]["remaining"]["2"] = 0
        target = ask(t, "single" if source is touch else "area_members")
        require(ask(t) == target, "unstable")
        wrong = deepcopy(t)
        answer(wrong, target, ["safe", "spare"] if source is touch else ["foreign"])
        ask(wrong, reject=True)
        answer(t, target, list(amounts))
        roll = ask(t, "shared_damage")
        require(
            (roll["decision"]["count"], roll["decision"]["sides"]) == (count, sides),
            "pool",
        )
        bad = deepcopy(t)
        bad["combat"]["revision"] += 1
        ask(bad, reject=True)
        bad = deepcopy(t)
        answer(bad, roll, [sides + 1] * count)
        ask(bad, reject=True)
        answer(t, roll, [3] * count)
        settle(t, amounts, snapshots["acid" if source is acid else "circle"])
    t = event({**acid, "action": "opaque-action"})
    require(ask(t)["status"] == "hold", "unbound")
    target = ask(t, "area_members", book="transfer")
    answer(t, target, ["safe"])
    answer(t, ask(t, "shared_damage", book="transfer"), [1, 2, 3])
    require(ask(t, book="transfer")["status"] == "control_only", "sibling")
    require(ask(event(ephanna))["reason"] == "source edition", "edition")
    exhausted = event(circle)
    exhausted["combat"]["remaining"] = {"6": 0, "7": 0}
    require(ask(exhausted)["status"] == "hold", "empty")
    unknown = event(circle)
    unknown["combat"]["remaining"] = {"6": 0}
    prompt = ask(unknown, "remaining")
    require(prompt["decision"]["capacities"] == {"7": 1}, "only unknown stock")
    over = deepcopy(unknown)
    answer(over, prompt, {"7": 2})
    ask(over, reject=True)
    answer(unknown, prompt, {"7": 1})
    ask(unknown, "area_members")
    spent = event(circle)
    spent["combat"]["turn_spends"] = 1
    require(ask(spent)["reason"] == "slot limit", "turn spend")
    unqualified = event(acid)
    del unqualified["combat"]["scaling_level"]
    require(
        ask(unqualified)["reason"] == "missing scaling level",
        "do not infer caster tier",
    )
    single = event(acid)
    single["combat"]["scaling_level"] = 1
    answer(single, ask(single, "area_members"), ["safe"])
    require(
        ask(single, "shared_damage")["decision"]["count"] == 1,
        "scaling follows reviewed facts",
    )
    unbound = event(mira)
    unbound["source"] = dict(mira, revision=2)
    ask(unbound, reject=True)
    reduced = event({**mira, "profile": {**mira["profile"], "slots": 0}})
    ask(reduced, "choose_eligible")
    empty = event({**mira, "profile": {**mira["profile"], "slots": 0, "free": 0}})
    require(ask(empty)["status"] == "hold", "no grant")
    for actor in (mira, sleep):
        t = event(actor)
        t["combat"]["maintained"] = "prior"
        if actor is mira:
            pick = ask(t, "grant")
            require(
                set(pick["decision"]["options"])
                == {"wizard_prepare", "initiate_spell"},
                "grants",
            )
            other = deepcopy(t)
            answer(other, pick, "wizard_prepare")
            ask(other, "replace_concentration")
            answer(t, pick, "initiate_spell")
            pay = ask(t, "payment")
            require(
                [v["resource"] for v in pay["decision"]["options"]]
                == ["free", "slots"],
                "choices",
            )
            answer(t, pay, pay["decision"]["options"][0])
        else:
            t["combat"]["remaining"]["2"] = 0
        replace = ask(t, "replace_concentration")
        cancel = deepcopy(t)
        answer(cancel, replace, False)
        require(ask(cancel)["status"] == "cancelled", "cancel")
        answer(t, replace, True)
        answer(t, ask(t, "choose_eligible"), ["safe", "spare"])
        roll = ask(t, "save_totals")
        require(
            roll["decision"]["targets"] == ["safe"]
            and roll["decision"]["ability"] == "wisdom",
            "exception",
        )
        answer(t, roll, {"safe": 1})
        r = ask(t)
        require(
            r["status"] == "resolve_entry"
            and r["automatic"] == ["spare"]
            and r["replace"] == "prior",
            "entry",
        )
        applied = call(
            [bins / "effect-replay", out / "sleep.json", path], [r["encounter"]]
        )[0]["proposal"]["targets"]
        require(
            "incapacitated" in applied["safe"]["owned"]
            and not applied["spare"]["owned"],
            "effect",
        )
    print(
        "responses", len(logs), "rejected", rejected, "digest", digest(canonical(logs))
    )
