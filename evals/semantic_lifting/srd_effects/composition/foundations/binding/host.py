"""Replay accepted synthetic widget sheets through the installed Buddy and worker."""

import csv
import json
import os
import sys
from collections import Counter
from hashlib import sha256
from pathlib import Path
from uuid import uuid4
import re

from apps.live_control_server.services import (
    combat_cast as c,
    equipment_selection as mastery,
    funding,
)
from tests.test_character_binding import accepted, sheet, widget, NameObject, b
from tests.test_equipment_recognition import printed, rec, resolve
from tests.test_equipment_selection import advance

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "capabilities"))
from host_replay import fixture_fields


def run(folder):
    e = os.environ
    src = Path(e["F"])
    rows = list(csv.DictReader((src / "trace.csv").open()))
    party = json.loads((src / "characters.json").read_bytes())
    catalog = {r["id"]: r for r in csv.DictReader(open(e["BASELINE"]))}
    spells = c._attack_catalog()["rows"] + c.save_cast.catalog()
    program = json.loads((Path(e["AB"]) / "attacks.json").read_bytes())
    attack = {r["id"]: r["steps"][0] for r in program["decision"]["routes"]}
    bindings = json.loads((Path(e["AB"]) / "binding.json").read_bytes())
    assert bindings == json.loads((folder / "binding.json").read_bytes())
    claims = {}
    trace = []
    for row in rows:
        assert row["Character"] in {a["name"] for a in party}
        row["binding"] = "carry previous verdict"
    for a in party:
        owner = a["job"]
        title = a["name"]
        audit = [x for x in rows if x["Character"] == title]
        grant_rows = [r for r in audit if r["Source screen"]]
        fields = fixture_fields(a)
        fields.update({"CLASS  LEVEL": owner + " 1", "CharacterName": title})
        for i, k in enumerate(a["master"]):
            fields["weaponMastery" + str(i)] = k
        lines = [
            re.sub(r" ([+-][0-9]+) · ", r" · \1 · ", " · ".join(v.split(" · ")[:2]))
            for v in a["attacks"]
        ]
        facts = []
        for i, row in enumerate(grant_rows, 20):
            key = row["Gold cited"]
            source = row["Grant"]
            raw = catalog[key]
            name = raw["name"]
            if source != owner:
                continue
            (g,) = [g for g in a["grants"] if g["source"] == owner]
            fields.update(
                spellCastingClass0=owner,
                spellCastingAbility0={"W": "WIS", "H": "CHA", "I": "INT"}[g["ability"]],
                spellAtkBonus0=str(g["attack"]),
                spellSaveDC0=str(g["dc"]),
            )
            spec = next((r for r in spells if r["action"] == key), None)
            # Render the deterministic fixture's printed spell attack from the
            # installed print template. This is a positive binding test only.
            if key in attack and spec:
                step = attack[key]
                count = step["dice"]
                if step["scale"] == "dice" and step["growth"]["basis"] == "character":
                    count = step["growth"]["tiers"][0][1]
                lines.append(
                    f"{name} · +{g['attack']} · {count}d{step['sides']} {spec['type']}"
                )
            field = "spellName" + str(i)
            fields[field] = name
            fields["spellPage" + str(i)] = (
                spec["references"][0] if spec else "unavailable"
            )
            fields["spellSource" + str(i)] = owner
            fields["spellSaveHit" + str(i)] = str(g["attack"])
            fields["spellPrepared" + str(i)] = (
                "No" if row["Source screen"] == "book only" else "Yes"
            )
            facts.append((row, field))
        pdf, _ = sheet(
            [widget(k, str(v), FT=NameObject("/Tx")) for k, v in fields.items()]
        )
        h, _, version = accepted(pdf)
        pair = (h, b.replay(h))
        gear = "\n".join(
            n.replace("_", " ") + (" (" + str(count) + ")" if count > 1 else "")
            for n, count in a["gear"].items()
        )
        saved, snapshot, x, items = printed(gear, "\n".join(lines))
        s = snapshot.sheet
        s.classes = fields["CLASS  LEVEL"]
        s.species = a["origin"]
        s.proficiency = a["pb"]
        s.level = 1
        s.abilities = {
            v: a["scores"][j]
            for j, v in zip("SDCIWH", ("str", "dex", "con", "int", "wis", "cha"))
        }
        s.speed = str(a["speed"])
        stats = vars(s)
        from apps.live_control_server.services import (
            standard_actions,
            standard_program,
            action_economy,
        )

        turn = action_economy.Turn(saved, "a", stats, [], "probe")
        menu = standard_actions.inspect(turn, saved.draft.entities[0], stats, [])
        assert (len(menu["roots"]), len(menu["forms"]), turn.summary()["attacks"]) == (
            12,
            24,
            1,
        )
        dash, price = standard_program.project(
            "extend", dict(speed=menu["movement"]["speed"])
        )
        assert dash["value"] == a["speed"] and not turn.reason(price)
        choices = mastery.selection(pair, stats)
        assert {v["name"] for v in choices.values()} == set(a["master"]), owner
        rec.recognize(items, snapshot, [])
        mastery.apply(items, choices)
        verified = []
        for key, choice in choices.items():
            item = next(
                i
                for i in items
                if i.get("recognition", {}).get("binding", {}).get("definition") == key
            )
            match = item["recognition"]
            assert match.get("mastery") == choice["property"], (owner, key)
            arrow = next(
                (
                    j
                    for j in items
                    if key in j.get("recognition", {}).get("for_weapons", [])
                ),
                None,
            )
            op = x.model_copy(
                update=dict(
                    item=item["key"],
                    ammunition=arrow["key"] if arrow else None,
                    cast=uuid4(),
                    mode="ranged" if arrow else "melee",
                    feet=5,
                    answers=[],
                )
            )
            draft, _, units, _ = resolve((saved, snapshot, op, items), [16], [2])
            result = advance(saved, draft)
            assert units == int(bool(arrow)) and result.draft.entities[1].hp < 12
            assert any(
                e.name == match["mastery"]
                or e.standard.kind == "light"
                and mastery.light(item)
                for e in result.draft.effects.active
            )
            verified.append(key)
            for row in audit:
                if row["Gold cited"] == choice["effect"]:
                    row["binding"] = "selected strike replay"
            claims.setdefault(key, []).append(owner + "/strike")
        status = c.sheet_status(pair, stats)
        offers = c.available(
            pair, stats, c.Offers(revision=1, actor="a", offers=version)
        )
        assert {r["occurrence"] for r in offers["rows"]} == {
            k for k, v in status.items() if v == "bound"
        }
        for row, field in facts:
            (span,) = [s for s in pair[1].evidence.spans if s.locator.field == field]
            row["binding"] = status[span.id]
            if row["Source screen"] == "book only":
                assert status[span.id] != "bound"
                row["binding"] = "book only"
            if row["Source screen"] == "worker hold":
                assert status[span.id] == "bound", (owner, field, row["Gold cited"])
            if status[span.id] == "bound":
                claims.setdefault(row["Gold cited"], []).append(owner + "/class")
        grants = funding.sources(stats, pair)
        routes = []
        if grants:
            balances = {
                k: (0, funding.release()[1]["accounts"][k]["capacity"])
                for g in grants.values()
                for k in g["accounts"]
            }
            routes = funding.project(grants, version, balances)["routes"]
        for row in grant_rows:
            if row["Grant"] != owner:
                routes_here = [
                    r
                    for r in routes
                    if r["action"] == row["Gold cited"]
                    and any(
                        row["Grant"]
                        in (
                            v.get("origin"),
                            v.get("label"),
                            k.removeprefix(owner.lower() + "_")
                            .replace("_", " ")
                            .title(),
                        )
                        or (v.get("selection") and row["Grant"] == "Magic Initiate")
                        for k, v in grants.items()
                        if k in r["sources"]
                    )
                ]
                row["binding"] = "funded" if routes_here else "inspection"
                if routes_here:
                    claims.setdefault(row["Gold cited"], []).append(
                        owner + "/funded/" + row["Grant"]
                    )
            if (
                catalog[row["Gold cited"]]["status"] != "constructed"
                and row["binding"] == "inspection"
            ):
                row["binding"] = "held in Gold"
        for row in grant_rows:
            if row["binding"] not in ("bound", "funded"):
                claims.setdefault(row["Gold cited"], []).append(
                    owner + "/" + row["binding"] + "/" + row["Grant"]
                )
        trace.append(
            dict(
                job=owner,
                choices=sorted(verified),
                funded=len(routes),
                rows=len(audit),
                results=dict(Counter(r["binding"] for r in grant_rows)),
            )
        )
    hist = Counter(x["binding"] for x in rows)
    assert hist == {
        "carry previous verdict": 913,
        "bound": 26,
        "funded": 15,
        "inspection": 15,
        "held in Gold": 6,
        "book only": 2,
        "selected strike replay": 11,
    }
    assert sum(len(a["choices"]) for a in trace) == 11
    raw = json.dumps(rows, sort_keys=True, separators=(",", ":")).encode()
    (folder / "rows.json").write_bytes(raw)
    summary = dict(
        actors=trace,
        index=claims,
        rows=len(rows),
        counts=dict(hist),
        trace=sha256(raw).hexdigest(),
    )
    (folder / "transfer.json").write_text(
        json.dumps(summary, sort_keys=True, indent=2) + "\n"
    )


if __name__ == "__main__":
    run(Path(sys.argv[1]))
