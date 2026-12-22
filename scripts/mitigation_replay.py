"""Scoring only. Keep the reference fixtures out of the graph compiler."""

import json
import os
import subprocess
from pathlib import Path

from scripts.damage_replay import replay as prior
from semantic_lifting.reviewed import canonical, digest, require


def defenses(kind, counts):
    return [
        {"kind": name, "source": f"{name}-{i}", "damage_type": kind}
        for name, n in zip(
            ("resistance", "vulnerability", "immunity"), counts, strict=True
        )
        for i in range(n)
    ]


def state(target, hp, maximum, temp, kind, counts=(0, 0, 0), adjust=0):
    return {
        "target": target,
        "hp": hp,
        "maximum": maximum,
        "temporary": temp,
        "defenses": defenses(kind, counts),
        "adjustments": [{"add": adjust}],
    }


def fixtures(cases):
    # Numeric expectations come directly from the reviewed examples. Narrative
    # cases below project just the allocation fields, never terminal rulings.
    rows = []

    def add(key, amount, who, **expected):
        require(key in cases and cases[key]["expected"] is not None, key)
        rows.append(({"kind": "Fire", "incoming": amount, "state": who}, expected))

    for key in (
        "printed_damage_order",
        "same_damage_resistance_and_vulnerability_each_once",
        "immunity_no_damage_of_type",
        "printed_massive_damage_example",
        "resistance_changes_massive_damage_outcome",
    ):
        item = cases[key]
        f = item["facts"]
        who = state(
            key,
            f.get("current_hp", 100),
            f.get("maximum_hp", 100),
            0,
            "Fire",
            (f["resistance_count"], f["vulnerability_count"], int(f["immune"])),
            f["adjustment"],
        )
        if item["kind"] == "damage":
            add(key, f["damage"], who, taken=item["expected"])
        else:
            add(
                key,
                f["damage"],
                who,
                hp=item["expected"]["hp"],
                dropped=True,
                excess=3 if f["resistance_count"] else 12,
            )
    key = "printed_buffer_example"
    f = cases[key]["facts"]
    expect = cases[key]["expected"]
    add(
        key,
        f["damage"],
        state(key, f["hp"], 10, f["temporary_hp"], "Fire"),
        hp=expect["actual_hp"],
        temporary=expect["temporary_hp"],
    )
    key = "absorption_does_not_reduce_concentration_dc"
    for temp, lost in [(30, 0), (20, 7)]:
        add(
            key,
            55,
            state(key, 20, 20, temp, "Fire", (1, 0, 0)),
            taken=27,
            lost=lost,
            temporary=max(temp - 27, 0),
        )
    key = "adjustment_order_precedes_concentration_and_buffer"
    add(
        key,
        55,
        state(key, 20, 20, 60, "Fire", (1, 1, 0)),
        taken=54,
        after_resistance=27,
        temporary=6,
        lost=0,
    )
    key = "immunity_distinct_from_numeric_zero"
    for counts, reason in [((1, 0, 0), "numeric_zero"), ((0, 0, 1), "immune")]:
        add(key, 1, state(key, 20, 20, 0, "Fire", counts), taken=0, reason=reason)
    trigger = "fully_absorbed_damage_trigger"
    threshold = "lethal_threshold_damage_basis"
    for key, temp, amount, excess, holds in [
        ("fully_absorbed_damage_at_zero", 5, 3, 0, [trigger]),
        ("buffer_crosses_lethal_threshold", 4, 10, 6, [threshold]),
        (
            "full_absorption_and_lethal_threshold_depend_on_trigger",
            12,
            10,
            0,
            [trigger, threshold],
        ),
    ]:
        add(
            key,
            amount,
            state(key, 0, 10, temp, "Fire"),
            already_zero_hit=True,
            dropped=False,
            temporary=max(temp - amount, 0),
            excess=excess,
            holds=holds,
        )
    return rows


def replay(folder, cases):
    prior(folder)
    binary = Path(os.environ["CARGO_TARGET_DIR"]) / "release/allocation-replay"
    policy = folder / "allocation.json"
    failures = 0

    def call(spell, data, error=None, artifact=policy):
        nonlocal failures
        path = folder / "request.json"
        path.write_bytes(canonical(data))
        res = subprocess.run(
            [binary, artifact, spell, path], capture_output=True, check=False
        )
        if error:
            require(
                res.returncode == 1 and not res.stdout and error.encode() in res.stderr,
                str(res),
            )
            failures += 1
            return None
        require(res.returncode == 0, res.stderr.decode())
        return json.loads(res.stdout)

    rows = fixtures(cases)
    results = call("--fixtures", [r for r, _ in rows])
    for (req, want), got in zip(rows, results, strict=True):
        require(
            got["taken"] == got["lost"] + got["absorbed"] + got["excess"], "allocation"
        )
        for k, v in want.items():
            require(
                (sorted(got[k]) if k == "holds" else got[k]) == v, str((req, k, v, got))
            )
    print(len(rows), "fixture projections", digest(canonical(results)))

    def event(name, level, faces, saves, states):
        spell = folder / ("spell_" + name + ".json")
        doc = json.loads(spell.read_bytes())
        cast = {
            "action": doc["rule_id"],
            "ruleset": doc["ruleset_id"],
            "id": "cast",
            "faces": faces,
            "level": level,
            "targets": list(saves),
            "saves": [{"target": t, "success": s} for t, s in saves.items()],
        }
        return spell, {
            "ledger": ["older"],
            "events": [{"cast": cast, "states": states}],
        }

    def check(spell, batch, want):
        out = call(spell, batch)
        require(
            out == call(spell, batch) and out["ledger"] == ["cast", "older"], "replay"
        )
        result = out["results"][0]
        for k, values in want.items():
            got = result["targets"][k]
            require(
                [
                    got[f]
                    for f in (
                        "incoming",
                        "taken",
                        "temporary",
                        "hp",
                        "excess",
                        "reason",
                    )
                ]
                == values,
                str(got),
            )
        call(spell, {**batch, "ledger": out["ledger"]}, "InvalidRequest")
        print(spell.stem, digest(canonical(out)))
        return result["targets"]

    a = state("a", 44, 44, 5, "Necrotic", (2, 0, 0))
    b = state("b", 45, 45, 0, "Necrotic", (0, 2, 0))
    c = state("c", 154, 200, 7, "Necrotic", (1, 1, 1))
    spell, batch = event(
        "circle_of_death",
        {"slot": 6},
        [1, 2, 3, 4, 5, 6, 7, 7],
        {"a": True, "b": False, "c": False},
        [c, b, a],
    )
    result = check(
        spell,
        batch,
        {
            "a": [17, 8, 0, 41, 0, "damage"],
            "b": [35, 70, 0, 0, 25, "damage"],
            "c": [35, 0, 7, 154, 0, "immune"],
        },
    )
    require(result["b"]["dropped"] and len(result["a"]["matched"]) == 2, "trace")
    original = batch["events"][0]
    for states in [
        [a, b],
        [a, b, b],
        [a, b, {**c, "hp": 201}],
        [a, b, {**c, "target": "other"}],
        [a, b, {**c, "defenses": c["defenses"] * 2}],
        [
            a,
            b,
            {
                **c,
                "defenses": [
                    {"kind": "immunity", "source": "", "damage_type": "Necrotic"}
                ],
            },
        ],
    ]:
        call(
            spell,
            {**batch, "events": [{**original, "states": states}]},
            "InvalidRequest",
        )
    call(spell, {**batch, "events": [original, original]}, "InvalidRequest")
    bad = json.loads(policy.read_bytes())
    del bad["canonical_sha256"]
    bad["decision"]["routes"][0]["steps"][0]["divisor"] = 3
    bad["canonical_sha256"] = digest(canonical(bad))
    altered = folder / "altered.json"
    altered.write_bytes(canonical(bad))
    call(spell, batch, "InvalidArtifact", altered)
    target = state("x", 10, 12, 5, "Necrotic", (1, 1, 0), -2)
    target["adjustments"].append({"multiply": 2})
    spell, batch = event(
        "inflict_wounds", {"slot": 2}, [8, 9, 10], {"x": True}, [target]
    )
    check(spell, batch, {"x": [13, 22, 0, 0, 7, "damage"]})
    spell, batch = event(
        "acid_splash",
        {"character": 11},
        [5, 5, 5],
        {"a": False, "b": True},
        [a, {**b, "adjustments": [{"add": 8}]}],
    )
    check(
        spell,
        batch,
        {"a": [15, 15, 0, 34, 0, "damage"], "b": [0, 0, 0, 45, 0, "save_prevented"]},
    )
    print(failures, "allocation rejections", digest(binary.read_bytes()))
