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
            "scripts/combat_actor_snapshot.py",
            "1a80eb5eedb4ae0787d8f63bf657c5c3d6ab53770141ff3fc71700a39004c625",
        ),
        (
            "tests/test_combat_actor_snapshot.py",
            "711f05cad2cf6aa6a44b9ec3fd6ff4fef4bacaff0bbf82a3e861a18d9f4df5c2",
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
    from test_combat_actor_snapshot import (
        UID,
        active,
        mechanics,
        project,
        record,
        review,
    )

    cases = {}

    def make(
        name,
        *,
        choice="Acid",
        grant=True,
        dual=False,
        qualifier=False,
        bypass=False,
        incomplete=False,
        mark=None,
        feature=False,
        other_holder=False,
        unbound=False,
        hp=30,
        maximum=30,
        missing=False,
    ):
        entities = [
            {
                "id": k,
                "hp": hp if k == "a" else 30,
                "max_hp": maximum if k == "a" else 30,
            }
            for k in ("a", "b", "c", "caster")
        ]
        entities[0]["player_sheet"] = {
            "pc_id": "actor",
            "native_world_id": "native",
            "revision": 1,
            "operation_id": UID,
            "initiative_bonus": None,
        }
        entries = [{"kind": "immunity", "key": "native", "damage_types": ["acid"]}]
        entities[2]["mechanics_snapshot"] = mechanics(entries)
        effects = []
        identities = {}
        if grant:
            effects.append(active("ward", "caster", ["b"]))
            identities["ward"] = {
                "rule": "spell_protection_from_energy",
                "choice": choice,
            }
        if mark:
            effects.append(active("maintained", "a", ["c"]))
            identities["maintained"] = {"rule": mark}
        saved = record(entities, effects, revision=1 if grant else 2)
        facts = review(saved)
        facts.update(ruleset="srd-5.2.1", effects=identities)
        for e in entities:
            facts["actors"][e["id"]] = {
                "defenses_complete": True,
                "features_complete": True,
            }
        a = facts["actors"]["a"]
        if incomplete:
            a["defenses_complete"] = False
        if missing:
            a["features_complete"] = False
        if feature:
            a["features"] = ["ranger_relentless_hunter"]
        if dual or qualifier or bypass:
            facts["actors"]["b"]["adjustments"] = [
                {
                    "key": "local",
                    "damage_types": ["Acid"],
                    "kind": "resistance",
                    "qualifiers": ["nonmagical"] if qualifier else [],
                    "bypasses": ["special"] if bypass else [],
                }
            ]
        if other_holder:
            facts["actors"]["b"]["features"] = ["ranger_relentless_hunter"]
        if unbound:
            del facts["effects"]["ward"]
        cases[name] = project(saved, facts)

    make("base")
    make("dual", dual=True)
    make("other", choice="Fire")
    make("ended", grant=False)
    make("unknown", incomplete=True)
    make("choice", choice=None)
    make("unsupported", choice="Poison")
    make("qualifier", grant=False, qualifier=True)
    make("bypass", grant=False, bypass=True)
    for name, spell, feature, hp, maximum in [
        ("protected", "spell_hunters_mark", True, 30, 30),
        ("different", "sleep", True, 30, 30),
        ("ordinary", "spell_hunters_mark", False, 30, 30),
        ("down", "spell_hunters_mark", True, 10, 30),
        ("lethal", "spell_hunters_mark", True, 5, 5),
    ]:
        make(name, mark=spell, feature=feature, hp=hp, maximum=maximum)
    make("unread", mark="spell_hunters_mark", missing=True)
    make("foreign", mark="spell_hunters_mark", other_holder=True)
    make("unbound", unbound=True)
    return cases


if __name__ == "__main__":
    print(json.dumps(build()))
