"""Independent replay expectations, never imported by the compiler."""

from copy import deepcopy
from scripts.compose_cases import actor, case, event, run
from semantic_lifting.reviewed import require


def roll(face=10, modifier=2):
    return dict(ability="Constitution", face=face, modifier=modifier)


def retry(i, who, t, bonus):
    return event(i, "turn_end", t, who, cast="g", roll=roll(modifier=bonus))


def exercise(key, program, sight, hearing):
    def request(slot, ids):
        q = case(key, 2, slot)
        q.update(
            concentration="other",
            actors={k: actor(k) for k in ids},
            selected=[
                dict(
                    actor=k,
                    distance=120,
                    visible=True,
                    choice=(sight, hearing)[i % 2],
                    roll=roll(),
                    immunities=[],
                    independent=["another"],
                )
                for i, k in enumerate(ids)
            ],
        )
        return q

    cases = {}

    def add(name, q, **fields):
        cases[name] = deepcopy(dict(q, **fields))
        return cases[name]

    def attack(i, who, against, adv=False):
        return event(
            i, "attack", 3, who, against=against, advantage=adv, disadvantage=False
        )

    one = request(2, "b")
    two = request(3, "bc")
    for slot in range(2, 10):
        add(str(slot), request(slot, "bcdefghi"[: slot - 1]))
    add("subset", one, **{k: two[k] for k in ("grant", "ledger", "slot")})
    add("mixed", two)["selected"][0]["roll"] = roll(13)
    add("all_pass", one)["selected"][0]["roll"] = roll(20)
    immune = add("immunity", two)
    for row in immune["selected"]:
        row["immunities"] = [sight]
    add(
        "retry",
        two,
        events=[
            retry(1, "b", 4, 4),
            retry(2, "c", 4, 5),
            retry(3, "b", 5, 5),
            attack(4, "b", "c") | {"tick": 5},
        ],
    )
    add("expiry", two, events=[event(1, "elapsed", 12), event(2, "turn_end", 13, "b")])
    add("focus", two, events=[event(1, "concentration_end", 4, "a", cast="other")])
    add(
        "effects",
        two,
        events=[
            attack(1, "b", "a"),
            attack(2, "a", "b"),
            attack(3, "b", "a", True),
            attack(4, "c", "a"),
            attack(5, "a", "c"),
            *[
                event(i, "check", 3, who, requires=sense)
                for i, (who, sense) in enumerate(
                    [
                        ("b", "sight"),
                        ("c", "hearing"),
                        ("b", "hearing"),
                        ("c", "sight"),
                        ("b", "other"),
                    ],
                    6,
                )
            ],
        ],
    )
    accepted = set(cases)
    for label, changes in {
        "range": {"distance": 121},
        "visibility": {"visible": False},
        "choice": {"choice": "unknown"},
        "wrong": {"roll": dict(roll(), ability="Wisdom")},
        "bad": {"roll": roll(0)},
        "source": {"independent": ["g"]},
        "unknown": {"actor": "z"},
    }.items():
        add(label, two)["selected"][1].update(changes)
    add("duplicate", two)["selected"][1]["actor"] = "b"
    add("excess", one, selected=two["selected"])
    add("missing", one)["selected"][0].pop("choice")
    add("stale", one, expected=9)
    add("empty", one)["ledger"]["remaining"]["2"] = 0
    add("unanswered", one, events=[event(1, "turn_end", 4)])
    add("twice", one, events=[retry(1, "b", 4, 1), retry(2, "b", 4, 1)])
    add("stale_cast", one, events=[dict(retry(1, "b", 4, 1), cast="s")])
    add("late", one, events=[retry(1, "b", 13, 1)])
    add("released", one, events=[retry(1, "b", 4, 5), retry(2, "b", 5, 2)])
    add("duplicate_event", two, events=[retry(1, "b", 4, 2), retry(1, "c", 4, 2)])
    add("wrong_focus", two, events=[event(1, "concentration_end", 4, "a", cast="g")])
    rows = run({key: program}, list(cases.values()))
    reports = {}
    for (name, q), row in zip(cases.items(), rows, strict=True):
        if name not in accepted:
            require(row == {"status": "hold"}, name)
            continue
        require(
            row["status"] == "settled"
            and row["payment"] == dict(spent=1, slot=q["slot"], remaining=1),
            name,
        )
        r = row["result"]
        expect = {t["actor"]: t["choice"] for t in q["selected"]}
        if name in {"mixed", "immunity", "all_pass"}:
            del expect["b"]
        if name in {"expiry", "retry"}:
            expect.clear()
        require(
            r["active"] == expect
            and r["dc"] == 15
            and r["expires"] == 13
            and r["concentration"] == (None if name == "focus" else "other")
            and r["independent"] == {t["actor"]: ["another"] for t in q["selected"]},
            name,
        )
        reports[name] = r

    def trace(name):
        return reports[name]["trace"]

    require(
        [list(t["active"]) for t in trace("retry")] == [["b", "c"], ["b"], [], []]
        and trace("retry")[-1]["result"]["mode"] == "normal",
        "independent retry",
    )
    require([len(t["active"]) for t in trace("expiry")] == [2, 0], "expiry")
    effects = [v["result"] for v in trace("effects")]
    require(
        [v["mode"] for v in effects[:5]]
        == ["disadvantage", "advantage", "normal", "normal", "normal"]
        and [v["automatic_failure"] for v in effects[5:]]
        == [True, True, False, False, False],
        "sense effects",
    )
    require(
        [reports["effects"]["applied"][k]["lost"] for k in "bc"]
        == ["sight", "hearing"],
        "lost senses",
    )
    return dict(settled=len(accepted), held=len(cases) - len(accepted))
