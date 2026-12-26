"""Reviewed oracle for conditional, multi-recipient grants. Never used in lowering."""

from copy import deepcopy

from scripts.compose_cases import actor, case, event, run
from semantic_lifting.reviewed import require


def request(key, slot, ids):
    q = case(key, 2, slot)
    q["selected"] = [dict(actor=k, touch=True, independent=[]) for k in ids]
    q["actors"] = {k: actor(k) for k in ids}
    return q


def exercise(key, program):
    cases = {}

    def add(name, base, **fields):
        cases[name] = deepcopy(dict(base, **fields))
        return cases[name]

    one = request(key, 2, "b")
    two = request(key, 3, "bc")
    add(
        "expiry",
        one,
        events=[event(1, "check", 602, sees=True), event(2, "check", 603, sees=False)],
    )
    add("maximum", request(key, 9, "bcdefghi"))
    add("fewer", request(key, 3, "b"))
    for kind in ("attack_roll", "deals_damage", "casts_spell"):
        q = add(
            kind,
            two,
            events=[
                event(1, kind, who="c", sees=False),
                event(2, "check", who="b", sees=False),
                event(3, "check", who="c", sees=False),
            ],
        )
        q["selected"][0]["independent"] = ["other"]
    add(
        "source",
        two,
        events=[
            event(1, "concentration_end", who="a", cast="other"),
            event(2, "concentration_end", who="a", cast="g"),
        ],
    )
    add("outside", two, events=[event(1, "attack_roll", who="a")])
    add(
        "local",
        two,
        events=[
            event(1, "end_grant", who="c", cast="g"),
            event(2, "casts_spell", who="c"),
        ],
    )
    add("hold_too_many", request(key, 2, "bc"))
    add("hold_duplicate", request(key, 3, "bb"))
    add("hold_empty", one, selected=[])
    add("hold_missing", two)["actors"].pop("c")
    add("hold_touch", two)["selected"][1]["touch"] = False
    add("hold_slot", request(key, 1, "b"))
    add("hold_empty_pool", one)["ledger"]["remaining"]["2"] = 0
    add("hold_stale", one, revision=11)
    add("hold_sight", one, events=[event(1, "check")])
    add("hold_unknown", one, events=[event(1, "unknown")])
    add("hold_duplicate_event", one, events=[event(1, "check", sees=False)] * 2)
    add(
        "hold_order",
        one,
        events=[event(2, "check", sees=False), event(1, "check", sees=False)],
    )
    out = run({key: program}, list(cases.values()))
    by_name = {}
    for (label, q), value in zip(cases.items(), out, strict=True):
        if label.startswith("hold_"):
            require(value == {"status": "hold"}, label)
            continue
        require(
            value["status"] == "settled"
            and value["payment"] == dict(spent=1, slot=q["slot"], remaining=1),
            label + " payment",
        )
        r = value["result"]
        require(r["until"] == 603 and r["concentration"] is True, label + " duration")
        by_name[label] = r

    def trace(k):
        return by_name[k]["trace"]

    seen, expired = trace("expiry")
    require(
        seen["active"]
        and seen["benefits"]["outgoing"] is None
        and not seen["benefits"]["untargetable_by_sight"]
        and not expired["active"]
        and expired["benefits"] is None,
        "expiry or sight",
    )
    for kind in ("attack_roll", "deals_damage", "casts_spell"):
        trigger, other, after = trace(kind)
        require(
            trigger["benefits"]
            == dict(
                outgoing="advantage",
                incoming="disadvantage",
                initiative="advantage",
                concealed=True,
                untargetable_by_sight=True,
            )
            and trigger["remaining"] == []
            and other["sources"] == ["other"]
            and after["benefits"] is None,
            kind,
        )
    require(
        [e["remaining"] for e in trace("source")] == [["b", "c"], []], "concentration"
    )
    require(
        by_name["local"]["remaining"] == ["b"]
        and by_name["outside"]["remaining"] == ["b", "c"],
        "scope",
    )
    require(
        by_name["maximum"]["remaining"] == list("bcdefghi")
        and by_name["fewer"]["remaining"] == ["b"],
        "scaling",
    )
    return len(cases)
