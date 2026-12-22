"""Synthetic reviewed player and monster occurrences. Verify source models in Buddy's environment."""

import json
import os
import subprocess
from pathlib import Path


def project(records):
    from semantic_lifting.reviewed import canonical, require

    b = Path(os.environ["B"])
    result = subprocess.run(
        [os.environ["BP"], str(Path(__file__).resolve())],
        cwd=b,
        input=canonical(records),
        capture_output=True,
        check=False,
        env={
            **os.environ,
            "PYTHONPATH": os.pathsep.join([str(b / "src"), str(b)]),
        },
    )
    require(result.returncode == 0, result.stderr.decode())
    return json.loads(result.stdout)


def cases(graph, archive, live, keys):
    from zipfile import ZipFile

    from scripts.h4_replay import facts

    with ZipFile(archive) as z:
        fixture = json.loads(z.read("rules_graph/srd-mira-gold.json"))["fixture"]
    row = facts(fixture, next(c for c in fixture["cases"] if c["id"] == "both_sources"))
    names = {
        n["name"]: k
        for k, n in graph.nodes.items()
        if n.get("kind") == "Spell" and n.get("name")
    }
    for field in ("prepared", "book", "cantrips"):
        row[field] = [names[n] for n in row[field]]
    row.update(choice=names[row["choice"]], instances=1, turn_spends=0)
    records = []
    for key in keys:
        n = graph.nodes[key]
        records.append(
            {
                "type": "monster",
                "name": n["name"],
                "key": key,
                "level": n["level"],
                "edition": "srd-5.2.1",
            }
        )
    records.extend(
        [
            {
                "type": "player",
                "actor": "Mira",
                "key": row["action"],
                "name": "Sleep",
                "edition": "srd-5.2.1",
                "profile": row,
            },
            {
                "type": "player",
                "actor": "Ephanna",
                "key": row["action"],
                "name": live["name"],
                "edition": live["reference"],
                "grant": live["grant"],
            },
        ]
    )
    return project(records)


def adapt(row):
    import hashlib

    from apps.live_control_server.integrations.dungeonmind_statblocks.generated.models import (
        SpellcastingMechanicOutput,
    )
    from contracts.character_interpretation import Evidence

    def pin(x):
        return hashlib.sha256(json.dumps(x, sort_keys=True).encode()).hexdigest()

    base = {
        "actor": row.get("actor", "caster"),
        "edition": row["edition"],
        "action": row["key"],
        "kind": row["type"],
        "revision": 1,
    }
    if row["type"] == "monster":
        level = row["level"]
        group = {
            "usage": {"kind": "spell_slots" if level else "at_will"},
            "level": level,
            "slots": 2 if level else None,
            "spells": [{"name": row["name"], "source_id": row["key"]}],
        }
        data = SpellcastingMechanicOutput.model_validate(
            {
                "casting_mode": "prepared",
                "caster_level": 13,
                "save_dc": 15,
                "groups": [group]
                + (
                    [
                        {
                            "level": level + 1,
                            "usage": {"kind": "spell_slots"},
                            "slots": 1,
                            "spells": [{"name": "Other prepared spell"}],
                        }
                    ]
                    if level
                    else []
                ),
            }
        ).model_dump(mode="json")
        group = data["groups"][0]
        return {
            **base,
            "pin": pin(data),
            "occurrence": "element1/0/0",
            "action": group["spells"][0]["source_id"],
            "usage": group["usage"]["kind"],
            "level": group["level"],
            "pools": {
                str(g["level"]): g["slots"]
                for g in data["groups"]
                if g["usage"]["kind"] == "spell_slots"
            },
            "dc": data["save_dc"],
            "caster_level": data["caster_level"],
        }
    record = Evidence.model_validate_json(
        json.dumps(
            {
                "schema": "evidence/v1",
                "source": {
                    "managed_world": "test",
                    "native_world": "demo",
                    "pc": row["actor"],
                    "revision": 1,
                    "sha256": pin(row),
                },
                "extractor": {"method": "fixture", "version": "1"},
                "spans": [
                    {
                        "id": "entry",
                        "ordinal": 0,
                        "page": 1,
                        "path": ["sheet"],
                        "text": row["name"],
                        "locator": {"field": "spellName1", "occurrence": 0},
                    }
                ],
            }
        )
    )
    return {
        **base,
        "occurrence": record.spans[0].id,
        "pin": record.source.sha256,
        "profile": row.get("profile"),
        "grant": row.get("grant"),
    }


if __name__ == "__main__":
    import sys

    print(json.dumps([adapt(row) for row in json.load(sys.stdin)]))
