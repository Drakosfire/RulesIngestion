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

    def make(
        name, spells, conditions=(), maintained=None, feature=False, hp=30, legacy=False
    ):
        actors = [
            {
                "id": "target",
                "hp": hp,
                "max_hp": 30,
                "conditions": [str(i) + c for i, c in enumerate(conditions)],
            },
            {"id": "caster", "hp": 30, "max_hp": 30},
        ]
        effects = []
        identities = {}
        ranks = {}
        for key, rule, potency, choice in spells:
            actor = "source-" + key
            actors.append({"id": actor, "hp": 30, "max_hp": 30})
            effects.append(active(key, actor, ["target", "caster"]))
            identities[key] = {"rule": "spell_" + rule}
            if choice:
                identities[key]["choice"] = choice
            ranks[key] = {"potency": potency}
        if maintained:
            effects.append(active("held", "target", ["caster"]))
            identities["held"] = {"rule": "spell_" + maintained}
        saved = record(actors, effects)
        if not legacy:
            with_history(saved, {})
        facts = review(saved)
        facts.update(
            ruleset="srd-5.2.1",
            effects=identities,
            actors={
                a["id"]: {"defenses_complete": True, "features_complete": True}
                for a in actors
            },
        )
        if feature:
            facts["actors"]["target"]["features"] = ["ranger_relentless_hunter"]
        extra = context(saved, facts)
        extra.update(ranks=ranks, conditions={"target": list(conditions)})
        cases[name] = interaction_snapshot(saved, facts, extra)

    common = [
        ("old", "bless", 1, None),
        ("new", "bless", 1, None),
        ("minus", "bane", 1, None),
        ("fast", "haste", 1, None),
        ("slow", "slow", 1, None),
    ]
    restrained = ["glossary_restrained"]
    make("mixed", common, restrained, "sleep", True)
    make("unknown", common, legacy=True)
    make("advantage", common)
    make("disadvantage", common[:3], restrained * 2)
    make("automatic", common, ["unconscious"])
    make("protected", common, restrained, "hunters_mark", True)
    make("down", common, restrained, "hunters_mark", True, 5)
    acid = ("acid", "protection_from_energy", 1, "Acid")
    make("restored", [acid])
    for case, power in [("stronger", 2), ("incomparable", None)]:
        make(case, [acid, ("fire", "protection_from_energy", power, "Fire")])
    return cases


if __name__ == "__main__":
    print(json.dumps(build()))
