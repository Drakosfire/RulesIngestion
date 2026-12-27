"""Observed facts and independent outcomes, never submitted executable expressions."""

from copy import deepcopy
from ..context.predicates import area, chosen
from ..interaction.detection import source


def request(k, f, alternate):
    def actor(who):
        return dict(
            state=dict(
                target=who, hp=40, maximum=40, temporary=0, defenses=[], adjustments=[]
            ),
            actor=dict(scope="character"),
        )

    giver = actor("leader") | dict(can_act=True)
    blade = dict(
        available=True,
        ability="Dexterity",
        bonus=f["bonus"],
        modifier=f["modifier"],
        reach=5,
        dice=f["dice"],
        sides=f["die"],
        kind="Piercing",
    )
    ally = actor("ally") | dict(
        can_react=True,
        rider=True,
        rider_level=f["rogue"],
        rider_dice=dict(dice=f["count"], sides=f["size"]),
        weapons=dict(blade=blade),
        unarmed=dict(ability="Strength", bonus=f["unarmed"], modifier=f["flat"] - 1),
    )
    foe = actor("foe") | dict(ac=15, actor=dict(scope="monster"))
    ledger = dict(
        revision=4,
        cursor=15,
        turn=12,
        owner="leader",
        resolved=[],
        available={"Bonus Action": True, "Action": alternate},
        reactions=dict(leader=dict(start=12, last=9), ally=dict(start=10, last=8)),
        turn_use=dict(ally=10),
    )
    q = dict(
        action=k,
        tick=3,
        owner="leader",
        recipient="ally",
        event="order",
        turn=12,
        cursor=15,
        revision=4,
        expected=4,
        ledger=ledger,
        actors=dict(leader=giver, ally=ally, foe=foe),
        sources=[],
        grant=dict(actor="leader", action=k, eligible=True, revision=4),
        targets=dict(
            foe=dict(feet=15, eligible=True, advantage=False, disadvantage=False)
        ),
        nearby=dict(foe=dict(id="leader", allied=True, incapacitated=False, feet=5)),
    )
    if alternate:
        q["ally"] = True
    else:
        giver.update({"class": "Fighter", "class_level": f["level"]})
        q.update(
            index=1, parent="attack", willing=True, observed=dict(see=False, hear=True)
        )
        ledger.update(
            attack=dict(
                id="attack",
                kind="Attack",
                active=True,
                replaceable=True,
                limit=2,
                used=1,
                maneuver_used=False,
            ),
            pools=dict(
                superiority=dict(
                    owner="leader",
                    sides=f["sides"],
                    capacity=f["capacity"],
                    remaining=3,
                )
            ),
        )
    return q


def examples(k, f, alt):
    base = request(k, f, alt)
    rows = []

    def add(
        tag, expected=None, *, before=None, reply=None, stale=False, available=True
    ):
        q = deepcopy(base)
        for path, value in (before or {}).items():
            *first, last = path.split(".")
            row = q
            for field in first:
                row = row[field]
            row[last] = value
        rows.append((tag, q, reply, expected, stale, available))

    def attack(faces, damage=None, **kw):
        hit = (
            dict(
                target="foe", kind="weapon", weapon="blade", mode="thrown", faces=faces
            )
            | kw
        )
        if hit["kind"] == "unarmed":
            hit.pop("weapon")
        if damage is not None:
            hit["damage"] = damage
        return hit

    def harm(**kw):
        return dict(base=[3]) | ({} if alt else dict(paid=[6])) | kw

    faces = [5, 12] if alt else [12]
    ordinary = attack(faces, harm())
    result = {
        "strike.roll.total": 19,
        "strike.impact.amount": 7 if alt else 13,
        "strike.after.state.hp": 33 if alt else 27,
        "strike.roll.mode": "advantage" if alt else "normal",
    }
    add("hit", result, reply=ordinary)
    add("decline", {"accepted": False}, reply=False)
    add(
        "natural miss",
        {"strike.roll.success": False},
        reply=attack([1, 1] if alt else [1]),
        before={"actors.foe.ac": 1},
    )
    add(
        "hit plus optional",
        {"strike.impact.amount": 19 if alt else 25, "ledger.turn_use.ally": 12},
        reply=attack(faces, harm(optional=[3, 4, 5])),
    )
    add(
        "optional used on different turn",
        {"strike.damage.optional": 6},
        before={"ledger.turn_use.ally": 11},
        reply=attack(faces, harm(optional=[2, 2, 2])),
    )
    add(
        "natural critical",
        {
            "strike.critical": True,
            "strike.damage.modifier": 4,
            "strike.impact.amount": 22 if alt else 34,
        },
        before={"actors.foe.ac": 50},
        reply=attack(
            [19, 20] if alt else [20],
            harm(base=[3, 3], optional=[2] * 6, **({} if alt else dict(paid=[5, 7]))),
        ),
    )
    add(
        "combined resistance",
        {"strike.after.state.hp": 37 if alt else 34},
        reply=ordinary,
        before={
            "actors.foe.state.defenses": [
                dict(source="r", kind="resistance", damage_type="Piercing")
            ]
        },
    )
    add(
        "lethal",
        {"strike.after.state.hp": 0, "strike.after.actor.dead": True},
        reply=ordinary,
        before={"actors.foe.state.hp": 5},
    )
    add(
        "long",
        {
            "strike.roll.mode": "normal" if alt else "disadvantage",
            "strike.roll.success": True,
        },
        before={"targets.foe.feet": 60},
        reply=attack([12] if alt else [12, 20], harm()),
    )
    add(
        "melee",
        result,
        reply=ordinary | dict(mode="melee"),
        before={"targets.foe.feet": 5},
    )
    add(
        "new own turn", result, reply=ordinary, before={"ledger.reactions.ally.last": 9}
    )
    add(
        "reaction already paid",
        reply=ordinary,
        before={"ledger.reactions.ally.last": 11},
        available=False,
    )
    add("too far", reply=ordinary, before={"targets.foe.feet": 61})
    add("late decline", reply=False, stale=True)
    add("bad recipient", before={"recipient": "leader"})
    add("stale revision", before={"expected": 3})
    add("duplicate event", before={"ledger.resolved": ["order"]})
    add("ungranted", before={"grant.eligible": False})
    add("unauthorized target", reply=ordinary, before={"targets.foe.eligible": False})
    add("rolled miss damage", reply=attack([1, 1] if alt else [1], harm()))
    add("invalid die", reply=attack(faces, harm(base=[5])))
    add(
        "once per turn",
        reply=attack(faces, harm(optional=[3, 4, 5])),
        before={"ledger.turn_use.ally": 12},
    )
    add("not a critical", reply=attack(faces, harm(base=[1, 2])))
    add("wrong weapon", reply=ordinary | dict(weapon="other"))
    add("slot on nonspell", before={"slot": 0})
    slow = source("slow", 3, dc=14, caster="foe", revision=4, **area(chosen("ally")))
    add("slow", reply=ordinary, before={"sources": [slow]}, available=False)
    add(
        "slow refused reaction",
        {"accepted": False},
        reply=False,
        before={"sources": [slow]},
        available=False,
    )
    add(
        "blocked reaction",
        reply=ordinary,
        before={"actors.ally.can_react": False},
        available=False,
    )
    if alt:
        add("not an ally", before={"ally": False})
        add("spent bonus", before={"ledger.available.Bonus Action": False})
        add("no paid rider", reply=attack(faces, harm(paid=[4])))
        add(
            "no unarmed",
            reply=attack(faces, {}, kind="unarmed", mode="melee"),
            before={"targets.foe.feet": 4},
        )
        add(
            "advantage without nearby ally",
            {"strike.damage.optional": 9},
            reply=attack(faces, harm(optional=[3] * 3)),
            before={"nearby": {}},
        )
    else:
        add("no contact", before={"observed.hear": False})
        add(
            "sight only",
            result,
            reply=ordinary,
            before={"observed": dict(see=True, hear=False)},
        )
        add("unwilling", before={"willing": False})
        add("no die", before={"ledger.pools.superiority.remaining": 0})
        add("spent attack", before={"ledger.attack.used": 2})
        add("wrong action", before={"ledger.attack.kind": "Magic"})
        add("already modified", before={"ledger.attack.maneuver_used": True})
        add("bad class level", before={"actors.leader.class_level": 4})
        add(
            "first attack",
            {"ledger.attack.used": 1},
            reply=ordinary,
            before={"ledger.attack.used": 0, "index": 0},
        )
        add(
            "no qualifying ally",
            reply=attack(faces, harm(optional=[2] * 3)),
            before={"nearby.foe.feet": 6},
        )
        add(
            "incapacitated ally",
            reply=attack(faces, harm(optional=[2] * 3)),
            before={"nearby.foe.incapacitated": True},
        )
        add(
            "unarmed damage",
            {"strike.impact.amount": 6},
            reply=attack([15], dict(paid=[5]), kind="unarmed", mode="melee"),
            before={"targets.foe.feet": 5},
        )
        add(
            "disadvantage blocks optional",
            reply=attack([11, 19], harm(optional=[3] * 3)),
            before={"targets.foe.disadvantage": True},
        )
        add("missing paid die", reply=attack(faces, dict(base=[2])))
    return rows
