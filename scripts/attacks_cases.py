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
            "scripts/combat_attacks.py",
            "500c836e62794167c64f979d05735f72d566269319dfd2769b884a0d6b5220ff",
        ),
        (
            "tests/test_combat_attacks.py",
            "1fe7729c32be8cf5e5b20e05c4b8ca556d5d1726e005cfb3ffc6ea612c645299",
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
    from scripts.combat_attacks import attack_snapshot, digest, interaction_snapshot
    from test_combat_actor_snapshot import UID, active, record, review
    from test_combat_interactions import context, with_history

    cases = {}

    def make(
        name,
        action="eldritch_blast",
        level=6,
        selected=False,
        printed=None,
        held=False,
        resist=False,
        ac=16,
        hp=50,
    ):
        actors = [
            {"id": i, "hp": 50, "max_hp": 50, "ac": 14} for i in ("caster", "a", "b")
        ]
        actors[0]["player_sheet"] = {
            "pc_id": "actor",
            "native_world_id": "native",
            "revision": 1,
            "operation_id": UID,
            "initiative_bonus": None,
        }
        actors[1].update(ac=ac, hp=hp)
        saved = record(actors, [active("held", "a", ["caster"])] if held else [])
        with_history(saved, {})
        facts = review(saved)
        facts.update(
            ruleset="srd-5.2.1",
            actors={
                a["id"]: {"defenses_complete": True, "features_complete": True}
                for a in actors
            },
            effects={"held": {"rule": "spell_bless"}} if held else {},
        )
        key = "spell_" + action
        feature = "invocation_agonizing_blast"
        if selected:
            facts["actors"]["caster"]["features"] = [feature]
        if resist:
            facts["actors"]["a"]["adjustments"] = [
                {
                    "key": "innate",
                    "kind": "resistance",
                    "damage_types": ["Force", "Fire"],
                }
            ]
        extra = context(saved, facts)
        base = interaction_snapshot(saved, facts, extra)
        warlock = action == "eldritch_blast"
        prof = 2 + (level - 1) // 4
        grant = {
            "occurrence": "entry",
            "action": key,
            "source": "warlock" if warlock else "wizard",
            "level": level,
            "class_level": level,
            "ability": "Charisma" if warlock else "Intelligence",
            "modifier": 4,
            "proficiency": prof,
            "printed_attack": prof + 4,
            "printed_damage_bonus": printed,
            "selections": {feature: [key]} if selected else {},
            "remaining": {"1": 1, "2": 2, "3": 1, "4": 0}
            if action == "scorching_ray"
            else {},
            "turn_spends": 0,
        }
        checked = {
            "snapshot": digest(base),
            "actor": "caster",
            "origin": base["base"]["actors"]["caster"]["origin"],
            "grant": grant,
            "save_bonuses": {"a": {"constitution": 1}},
        }
        cases[name] = attack_snapshot(saved, facts, extra, checked)

    for level in (1, 5, 6, 11, 17):
        for k in ("eldritch_blast", "fire_bolt"):
            make(k + str(level), k, level)
    make("verified", selected=True, printed=4)
    make("unverified", printed=4)
    make("missing", ac="unknown")
    make("high", ac=40)
    make("low", ac=1)
    make("fragile", hp=2)
    make("ongoing", held=True, resist=True)
    make("rays", "scorching_ray", held=True, resist=True)
    return cases


if __name__ == "__main__":
    print(json.dumps(build()))
