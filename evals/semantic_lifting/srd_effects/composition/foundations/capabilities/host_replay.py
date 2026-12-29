"""Offline accepted-field projection using the frozen Buddy tree and real worker.
Run with temporary funding data and the published twelve-character inputs.
"""

from types import SimpleNamespace as Obj
import json
from pathlib import Path
import sys
import shutil
import tempfile
from uuid import uuid4
from hashlib import sha256

from apps.live_control_server.services import attack_worker, funding as f, roll_cast
from contracts.character_interpretation import Widget
from tests.test_funding import fixture, apply


def fixture_fields(actor):
    result = {
        "BACKGROUND": actor["background"],
        "ProfBonus": str(actor["pb"]),
        "spellSlotHeader1": str(actor["slots"]),
    }
    for g in actor["grants"]:
        if g["source"] != "Magic Initiate":
            continue
        k = {"W": "WIS", "H": "CHA"}[g["ability"]]
        result.update(spellCastingAbility1=k, spellCastingClass1=actor["feat"])
        result[k] = str(actor["scores"][g["ability"]])
        for i, title in enumerate(g["cantrips"] + g["prepared"]):
            result[f"spellName{i}"] = title.replace("_", " ")
            result[f"spellSource{i}"] = actor["feat"]
    return result


def pair(fields):
    spans = [
        Obj(id=str(i), text=v, page=1, locator=Widget(field=k, occurrence=1))
        for i, (k, v) in enumerate(fields.items())
    ]
    reading = Obj(
        interpretation=Obj(entries=[], unresolved=[]), evidence=Obj(spans=spans)
    )
    return Obj(original=Obj(reading=reading)), reading


def exercise(crew):
    seen = set()
    casts = 0
    for person in crew:
        saved, stats, _ = fixture(person["job"], person["species"])
        fields = fixture_fields(person)
        stats.update(
            proficiency=person["pb"],
            speed=str(person["speed"]) + " ft",
            abilities={
                k: person["scores"][s]
                for s, k in zip("SDCIWH", ["str", "dex", "con", "int", "wis", "cha"])
            },
        )
        grants = f.sources(stats, pair(fields))
        stock = {
            k: (0, f.release()[1]["accounts"][k]["capacity"])
            for v in grants.values()
            for k in v["accounts"]
        }
        state = grants, "a" * 64, stock
        if not grants:
            print(person["name"], "no release")
            continue
        view = f.project(*state)
        print(
            person["name"], sorted(set(c["label"] for c in view["routes"])), flush=True
        )
        if "spellCastingAbility1" in fields:
            assert not f.sources(
                dict(stats, classes=person["job"] + " 2", level=2), pair(fields)
            )
            for bad in [
                dict(spellCastingAbility1="STR"),
                dict(spellCastingClass1="Other"),
                dict(spellName1=fields["spellName0"]),
                dict(spellSource1="Class"),
                dict(BACKGROUND="Other"),
            ]:
                assert not f.sources(stats, pair(dict(fields, **bad)))
            assert len(view["routes"]) == 4
            assert set(c["label"] for c in view["routes"]) == {
                fields[f"spellName{i}"] for i in range(3)
            }
        for c in view["routes"]:
            key = c["key"]
            pool = c["pool"]
            effect = c["effect"]
            if effect["kind"] == "bundle":
                for old, replacement, want in [
                    (0, None, 2),
                    (4, "take_new", 2),
                    (4, "keep_old", 4),
                ]:
                    saved.draft.entities[0].temp_hp = old
                    facts = dict(replace=replacement)
                    changed = apply(saved, stats, state, choice=key, facts=facts)
                    assert changed.draft.entities[0].temp_hp == want
                    assert (
                        changed.draft.effects.active[0].standard.value
                        == person["speed"]
                    )
                    assert [(p.pool, p.remaining) for p in changed.draft.pools] == [
                        (pool, 1)
                    ]
                    assert [e.pool for e in changed.draft.expenditures] == ["bonus"]
                    undone = f.cast_commit.undo(changed, changed.draft.last_cast.cast)
                    assert undone.entities[0].temp_hp == old
                    for occurrence in ("finish_short_rest", "finish_long_rest"):
                        refreshed = apply(
                            changed,
                            stats,
                            (grants, state[1], {pool: (1, 1)}),
                            occurrence=occurrence,
                        )
                        assert refreshed.draft.pools[0].remaining == 2
                        expires = (
                            occurrence == "finish_long_rest"
                            and replacement != "keep_old"
                        )
                        assert refreshed.draft.entities[0].temp_hp == (
                            0 if expires else want
                        )
                        before = f.cast_commit.undo(
                            refreshed, refreshed.draft.last_cast.cast
                        )
                        assert before.entities[0].temp_hp == want
                        assert (
                            before.entities[0].temp_expires
                            == changed.draft.entities[0].temp_expires
                        )
                seen.add((person["name"], c["action"]))
                continue
            if effect["kind"] != "program":
                continue
            facts = dict(target="b")
            ports = effect["program"]["ports"]
            subs = ports.get("subscriptions", {})
            if "granted" in subs:
                facts.update(visible=True, distance=30)
            elif "context" in subs:
                facts.update(unarmored=True, willing=True, touch=True, modifier=3)
            elif "light" in subs:
                facts = dict(object="Ring", unattended=True, size="Tiny", touch=True)
            elif "automatic" in ports:
                facts.update(willing=True, touch=True, skill="Stealth")
            else:
                assert (c["attack"], c["dc"]) == (5, 13)
                if "save" in ports:
                    facts.update(total=10, distance=20, visible=True)
                else:
                    facts.update(face=15, distance=20)
                x = f.Use(
                    revision=saved.revision,
                    actor="a",
                    cast=uuid4(),
                    funding=view["token"],
                    choice=key,
                    commit=True,
                    facts=facts,
                )
                question = f.settle(
                    saved,
                    saved.draft.entities[0],
                    x,
                    f.action_economy.Turn(saved, "a", stats, [], x.cast),
                    state,
                )
                assert question["status"] == "ask"
                facts["dice"] = [2] * question["decision"]["count"]
            output = apply(saved, stats, state, choice=key, facts=facts)
            draft = output.draft
            if "context" in subs:
                assert (
                    roll_cast.project_armor(output)["projections"]["b"]["effective"]
                    == 16
                )
            elif "light" in subs:
                assert draft.effects.active[0].capability.detail == "Ring"
            elif "automatic" in ports:
                assert (
                    draft.effects.active[0].capability.value == 4
                    and draft.effects.active[0].concentration
                )
            elif "granted" in subs:
                assert draft.effects.active[0].rounds_left == 600
            else:
                assert draft.entities[1].hp == 12 - sum(facts["dice"])
                if ports.get("attack", {}).get("next"):
                    assert draft.effects.active[0].next_attack.mode == "advantage"
            assert len(draft.pools) == int(pool is not None)
            if pool:
                assert (draft.pools[0].pool, draft.pools[0].remaining) == (
                    f.physical(pool),
                    stock[pool][1] - 1,
                )
                if pool.startswith("pact_magic"):
                    changed = apply(
                        output,
                        stats,
                        (grants, state[1], {k: (1, 0) for k in stock}),
                        occurrence="finish_short_rest",
                    )
                    assert [
                        (r.pool, r.remaining)
                        for r in changed.draft.funding_history[-1].receipts
                    ] == [("slot:1", 1)]
            seen.add((person["name"], c["action"]))
            casts += 1
    assert len(seen) == 14 and casts == 18 and len({k for _, k in seen}) == 8, (
        seen,
        casts,
    )
    print("13 spell occurrences across seven spells, 18 price routes and one bundle.")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as path:
        directory = Path(path)
        shutil.copytree(attack_worker.BUNDLE, directory, dirs_exist_ok=True)
        raw = Path(sys.argv[1]).read_bytes()
        (directory / "funding.json").write_bytes(raw)
        f.PIN = sha256(raw).hexdigest()
        attack_worker.BUNDLE = directory
        exercise(json.loads(Path(sys.argv[2]).read_bytes()))
        attack_worker.stop()
