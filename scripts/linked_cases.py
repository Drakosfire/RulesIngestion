"""Black-box controls and transfer expectations independent of the compiler."""

from copy import deepcopy

from scripts.compose_cases import case, event, run
from semantic_lifting.reviewed import require, canonical, digest

CIRCLE = "spell_circle_of_death"
COLOR = "spell_color_spray"
SUN = "spell_sunburst"
ILLUSION = "spell_phantasmal_killer"


def roll(passed=False, ability="Constitution"):
    return dict(ability=ability, face=13 if passed else 10, modifier=2)


def request(key, level, kind, slot=None):
    q = case(key, level, slot)
    area = kind != "single"
    ids = "bc" if area else "b"
    if area:
        q["area"] = dict(
            kind=kind, origin_distance=150 if kind == "sphere" else 0, members=list(ids)
        )
    q.update(
        concentration="other",
        selected=[
            dict(
                actor=k,
                visible=True,
                distance=5,
                immunities=[],
                independent=["old"],
                roll=roll(ability="Constitution" if area else "Wisdom"),
            )
            for k in ids
        ],
    )
    return q


def attack(i, who, against):
    return event(
        i, "attack", 4, who, against=against, advantage=False, disadvantage=False
    )


def check(i):
    return event(i, "check", 4, requires="sight")


def retry(i, who, passed, t=5, ability="Constitution", **kw):
    return event(i, "turn_end", t, who, cast="g", roll=roll(passed, ability), **kw)


def batch(key, program, valid, bad, partial=False):
    cases = {**valid, **bad}
    rows = run({key: program}, list(cases.values()))
    results = {}
    for (name, q), row in zip(cases.items(), rows, strict=True):
        if name in bad:
            require(row == {"status": "hold"}, "accepted " + name)
            continue
        require(
            row["status"] == ("component" if partial else "settled"),
            "unexpected hold " + name,
        )
        if partial:
            require(
                row["held"] == ["dispel_spell_darkness"] and "payment" not in row,
                "partial settlement",
            )
        require(
            row["quote" if partial else "payment"]
            == dict(spent=1, slot=q["slot"], remaining=1),
            "charge " + name,
        )
        r = row["result"]
        require(
            r["independent"] == {v["actor"]: ["old"] for v in q["selected"]}
            and r["dc"] == 15,
            "source scope",
        )
        results[name] = r
    return results, dict(
        positive=len(valid), negative=len(bad), sha256=digest(canonical(rows))
    )


def impacts(r, kind, items):
    hp = {"b": 40, "c": 40}
    for hit, (who, n) in zip(r["impacts"], items, strict=True):
        hp[who] -= n
        require(
            (
                hit["who"],
                hit["amount"],
                hit["allocation"]["damage_type"],
                hit["allocation"]["hp"],
            )
            == (who, n, kind, hp[who]),
            "allocation",
        )


def controls(names, programs):
    k = names.get(CIRCLE, CIRCLE)
    qs = {}
    for slot in (6, 7):
        q = request(k, 6, "sphere", slot)
        q["damage"] = [1] + [2] * (7 + 2 * (slot - 6))
        q["selected"][1]["roll"] = roll(True)
        qs[str(slot)] = q
    r, d = batch(k, programs[k], qs, dict(extra=dict(q, damage=q["damage"] + [1])))
    for slot, total in (("6", 15), ("7", 19)):
        impacts(r[slot], "Necrotic", [("b", total), ("c", total // 2)])
        require(not r[slot]["active"], "pool leaked grant")
    k = names.get(COLOR, COLOR)
    q = request(k, 1, "cone")
    q["selected"][1]["roll"] = roll(True)
    q["events"] = [check(1), event(2, "caster_next_turn_end", 5, "a", cast="g")]
    r, c = batch(k, programs[k], dict(cone=q), dict(pool=dict(q, damage=[1])))
    v = r["cone"]
    require(
        not v["impacts"]
        and v["trace"][0]["result"]["automatic_failure"]
        and v["trace"][0]["active"] == {"b": names.get("blinded", "blinded")}
        and not v["active"],
        "fixed grant",
    )
    return dict(circle=d, color=c)


def sunlight(key, p, sight):
    q = request(key, 8, "sphere")
    q.update(components_only=True, damage=[1] + [2] * 11)
    both = {"b": sight, "c": sight}
    v = dict(
        both=q,
        expiry=dict(q, events=[event(1, "elapsed", 12), event(2, "turn_end", 13)]),
        release=dict(
            q,
            events=[
                check(1),
                attack(2, "a", "b"),
                attack(3, "b", "a"),
                retry(4, "b", True),
                retry(5, "c", False),
            ],
        ),
    )
    for name in ("mixed", "immune", "saved"):
        v[name] = deepcopy(q)
    v["mixed"]["selected"][1]["roll"] = roll(True)
    v["reversed"] = dict(v["mixed"], selected=v["mixed"]["selected"][::-1])
    v["immune"]["selected"][0]["immunities"] = [sight]
    for row in v["saved"]["selected"]:
        row["roll"] = roll(True)
    bad = dict(
        full=dict(q, components_only=False),
        stale=dict(q, revision=9),
        distance=dict(q, area=dict(q["area"], origin_distance=151)),
        membership=dict(q, area=dict(q["area"], members=["b"])),
        missing=dict(q, events=[event(1, "turn_end", 5)]),
        repeat=dict(q, events=[retry(1, "b", False, damage=q["damage"])]),
        wrong_pool=dict(q, damage=[7] * 12),
        ineligible=dict(q, eligible=False),
    )
    for name, patch in dict(
        unknown=dict(actor="z"),
        duplicate=dict(actor="c"),
        choice=dict(choice=sight),
        injected=dict(success=True),
        wrong=dict(roll=roll(ability="Wisdom")),
        outside=dict(distance=61),
    ).items():
        bad[name] = deepcopy(q)
        bad[name]["selected"][0].update(patch)
    r, stats = batch(key, p, v, bad, True)
    for name, value in r.items():
        impacts(
            value,
            "Radiant",
            [
                ("b", 11 if name == "saved" else 23),
                ("c", 11 if name in ("mixed", "reversed", "saved") else 23),
            ],
        )
        active = dict(
            expiry={},
            release={"c": sight},
            immune={"c": sight},
            mixed={"b": sight},
            reversed={"b": sight},
            saved={},
        ).get(name, both)
        require(
            value["active"] == active
            and value["expires"] == 13
            and value["concentration"] == "other",
            "independent release " + name,
        )
    require(
        r["reversed"] == r["mixed"] and r["immune"]["applied"]["b"]["immune"],
        "permutation or immunity",
    )
    require(r["expiry"]["trace"][0]["active"] == both, "early expiry")
    t = [e["result"] for e in r["release"]["trace"]]
    require(
        t[0]["automatic_failure"]
        and [x["mode"] for x in t[1:3]] == ["advantage", "disadvantage"]
        and [x["success"] for x in t[3:]] == [True, False],
        "condition behavior",
    )
    return stats


def illusion(key, p, owner):
    def make(slot):
        q = request(key, 4, "single", slot)
        q["damage"] = [1] + [2] * (slot - 1)
        return q

    q = make(4)

    def end(i, passed, t=5, **kw):
        return retry(i, "b", passed, t, "Wisdom", **kw)

    v = dict(
        base=q,
        scaled=make(5),
        passed=deepcopy(q),
        expiry=dict(q, events=[event(1, "elapsed", 13)]),
        loss=dict(
            q, events=[event(1, "concentration_end", 4, "a", cast="g"), check(2)]
        ),
        series=dict(
            q,
            events=[
                attack(1, "b", "a"),
                check(2),
                attack(3, "a", "b"),
                end(4, False, damage=[2, 3, 4, 5]),
                end(5, True, 6),
                event(6, "check", 6, requires="sight"),
            ],
        ),
        scaled_repeat=dict(make(6), events=[end(1, False, damage=[3] * 6)]),
    )
    v["passed"]["selected"][0]["roll"] = roll(True, "Wisdom")
    bad = dict(
        missing=dict(q, events=[end(1, False)]),
        extra=dict(q, events=[end(1, True, damage=[2] * 4)]),
        stale=dict(q, events=[end(1, True), end(2, False, 6, damage=[1] * 4)]),
        count=dict(q, damage=[1] * 5),
        duplicate=dict(q, events=[end(1, False, damage=[2] * 4), end(2, True)]),
        empty=dict(q, ledger=dict(q["ledger"], remaining={"4": 0})),
        hidden=deepcopy(q),
        scope=dict(q, selected=q["selected"] + [dict(q["selected"][0], actor="c")]),
    )
    bad["hidden"]["selected"][0]["visible"] = False
    r, stats = batch(key, p, v, bad)
    for name, value in r.items():
        active = name in ("base", "scaled", "scaled_repeat")
        require(
            value["active"] == ({"b": owner} if active else {})
            and value["concentration"] == ("g" if active else None)
            and value["expires"] == 13
            and value["initial_audience"] == ([] if name == "passed" else ["b"])
            and value["applied"]["b"]["lost"] is None,
            "penalty scope " + name,
        )
        amounts = dict(
            scaled=[9], scaled_repeat=[11, 18], series=[7, 14], passed=[3]
        ).get(name, [7])
        impacts(value, "Psychic", [("b", n) for n in amounts])
    t = [e["result"] for e in r["series"]["trace"]]
    require(
        [x["mode"] for x in (t[0], t[1], t[2], t[5])]
        == ["disadvantage", "disadvantage", "normal", "normal"]
        and not t[1]["automatic_failure"]
        and r["loss"]["trace"][1]["result"]["mode"] == "normal",
        "penalties",
    )
    return stats
