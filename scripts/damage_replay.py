"""Black-box controls. Expected outcomes never enter the compiler."""

import json
import os
import subprocess
from pathlib import Path

from semantic_lifting.reviewed import canonical, digest, require


def replay(folder):
    binary = Path(os.environ["CARGO_TARGET_DIR"]) / "release/damage-replay"
    cases = {
        "spell_inflict_wounds": (
            "constitution",
            "Necrotic",
            "slot",
            [
                (1, [6, 7], [False], [13]),
                (1, [6, 7], [True], [6]),
                (2, [8, 9, 10], [True], [13]),
                (9, [10] * 10, [False], [100]),
            ],
        ),
        "spell_circle_of_death": (
            "constitution",
            "Necrotic",
            "slot",
            [
                (6, [1, 2, 3, 4, 5, 6, 7, 7], [False, True, False], [35, 17, 35]),
                (7, [8] * 9 + [7], [True, False], [39, 79]),
                (9, [1] * 14, [True], [7]),
            ],
        ),
        "spell_acid_splash": (
            "dexterity",
            "Acid",
            "character",
            [
                (level, [5] * count, [True, False], [0, total])
                for level, count, total in [
                    (1, 1, 5),
                    (4, 1, 5),
                    (5, 2, 10),
                    (10, 2, 10),
                    (11, 3, 15),
                    (16, 3, 15),
                    (17, 4, 20),
                    (20, 4, 20),
                ]
            ],
        ),
    }

    def call(program, casts, ledger, fail=False):
        batch = folder / "batch.json"
        batch.write_bytes(canonical({"casts": casts, "ledger": ledger}))
        proc = subprocess.run(
            [binary, program, batch], capture_output=True, check=False
        )
        if fail:
            require(
                proc.returncode == 1
                and not proc.stdout
                and (
                    b"InvalidRequest" in proc.stderr
                    or b"InvalidArtifact" in proc.stderr
                    or b"WrongRuleset" in proc.stderr
                ),
                str(proc),
            )
            return None
        require(proc.returncode == 0, proc.stderr.decode())
        return json.loads(proc.stdout)

    for name, (ability, kind, basis, examples) in cases.items():
        program = folder / (name + ".json")
        artifact = json.loads(program.read_bytes())
        casts = []
        expected = []
        for index, (level, faces, saves, amounts) in enumerate(examples):
            targets = [f"t{i}" for i in range(len(saves))]
            key = f"cast{index}"
            casts.append(
                {
                    "id": key,
                    "action": name,
                    "ruleset": artifact["ruleset_id"],
                    "level": {basis: level},
                    "targets": targets,
                    "faces": faces,
                    "saves": [
                        {"target": t, "success": s}
                        for t, s in reversed(list(zip(targets, saves, strict=True)))
                    ],
                }
            )
            expected.append(
                {
                    "artifact": artifact["canonical_sha256"],
                    "cast": key,
                    "damage_type": kind,
                    "ability": ability,
                    "total": sum(faces),
                    "amounts": dict(zip(targets, amounts, strict=True)),
                }
            )
        result = call(program, casts, ["older"])
        require(
            result
            == {
                "proposals": expected,
                "ledger": sorted(["older"] + [c["id"] for c in casts]),
            },
            "unexpected " + name,
        )
        require(call(program, casts, ["older"]) == result, "nondeterminism")
        c = casts[0]
        wrong = [
            {"action": "other"},
            {"ruleset": "other"},
            {"id": ""},
            {"level": {basis: 0}},
            {"level": {basis: 21}},
            {"level": {"character" if basis == "slot" else "slot": 1}},
            {"faces": c["faces"][:-1]},
            {"faces": [0] + c["faces"][1:]},
            {"faces": [11] + c["faces"][1:]},
            {"targets": [], "saves": []},
            {"saves": c["saves"][1:]},
            {"saves": [{"target": "unknown", "success": False}] + c["saves"][1:]},
            {"targets": ["u", "u"], "saves": [{"target": "u", "success": True}] * 2},
            {"targets": ["u", "v"], "saves": [{"target": "u", "success": True}] * 2},
        ]
        if name == "spell_inflict_wounds":
            wrong.append(
                {
                    "targets": ["u", "v"],
                    "saves": [{"target": t, "success": True} for t in ["u", "v"]],
                }
            )
        for patch in wrong:
            call(program, [{**c, **patch}], [], True)
        call(program, [c, c], [], True)
        call(program, [c], result["ledger"], True)
        tampered = folder / "bad.json"
        del artifact["canonical_sha256"]
        artifact["decision"]["routes"][0]["steps"][0]["base"] += 1
        artifact["canonical_sha256"] = digest(canonical(artifact))
        tampered.write_bytes(canonical(artifact))
        call(tampered, [c], [], True)
        print(
            name,
            len(examples),
            "casts",
            len(wrong) + 3,
            "rejections",
            digest(canonical(result)),
        )
    print("binary", digest(binary.read_bytes()))
