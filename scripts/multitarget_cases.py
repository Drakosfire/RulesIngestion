"""Synthetic qualified encounter facts only. Never imported by the compiler."""

import json
import os
import subprocess
from pathlib import Path


def snapshots():
    from semantic_lifting.reviewed import digest, require

    buddy = Path(os.environ["B"])
    for name, sha in [
        (
            "scripts/combat_interactions.py",
            "8235866d28f0d391c772d773db357a23066131da6567ffc1c7569154d9a9e0b5",
        ),
        (
            "tests/test_combat_interactions.py",
            "bbd868ef74b4a1fdaf637134c36fc84bd4b9f56abede6ab632102bfb7d1ae633",
        ),
    ]:
        require(digest((buddy / name).read_bytes()) == sha, "Buddy adapter changed")
    env = {
        **os.environ,
        "PYTHONPATH": os.pathsep.join(
            [str(buddy / "src"), str(buddy), str(buddy / "tests")]
        ),
    }
    proc = subprocess.run(
        [os.environ["BP"], str(Path(__file__).resolve())],
        env=env,
        cwd=buddy,
        capture_output=True,
        check=False,
    )
    require(proc.returncode == 0, proc.stderr.decode())
    return json.loads(proc.stdout)


def build():
    from scripts.combat_interactions import interaction_snapshot
    from test_combat_actor_snapshot import active, record, review
    from test_combat_interactions import context, with_history

    cases = {}
    for name, kind in [("acid", "Acid"), ("circle", "Necrotic")]:
        actors = [
            {
                "id": i,
                "hp": 5 if i == "low" else 60,
                "max_hp": 60,
                "conditions": ["restrained"] if i == "safe" else [],
            }
            for i in (
                "caster",
                "low",
                "owner",
                "other",
                "safe",
                "hit",
                "spare",
                "prior",
                "fast",
            )
        ]
        rows = [
            ("rest", "owner", ["hit", "spare"], "sleep"),
            ("laugh", "other", ["hit"], "spell_hideous_laughter"),
            ("old", "prior", ["safe", "hit"], "spell_bless"),
            ("new", "low", ["safe"], "spell_bless"),
            ("speed", "fast", ["safe"], "spell_haste"),
        ]
        saved = record(actors, [active(k, a, t) for k, a, t, _ in rows])
        with_history(saved, {})
        facts = review(saved)
        facts.update(
            ruleset="srd-5.2.1",
            effects={k: {"rule": rule} for k, _, _, rule in rows},
            actors={
                a["id"]: {"defenses_complete": True, "features_complete": True}
                for a in actors
            },
        )
        facts["actors"]["hit"]["adjustments"] = [
            {"kind": "resistance", "key": "innate", "damage_types": [kind]}
        ]
        extra = context(saved, facts)
        extra.update(
            ranks={k: {"potency": 1} for k in ("old", "new")},
            conditions={"safe": ["glossary_restrained"]},
        )
        cases[name] = interaction_snapshot(saved, facts, extra)
    return cases


if __name__ == "__main__":
    print(json.dumps(build()))
