"""Independent examples. Expected outcomes never enter the graph or worker."""

from semantic_lifting.reviewed import require


def examples():
    rows = []

    def test(lines, key, facts, expected, *variants):
        for extra, assertions in [({}, expected), *variants]:
            v = {**facts, **extra}
            require(assertions is None or assertions, key)
            rows.append(dict(clauses=lines, key=key, facts=v, expected=assertions))

    test(
        [2],
        "identity",
        dict(
            classes=["Fighter"],
            background="Soldier",
            species="Orc",
            alignment="neutral",
            revision="sheet2",
            origin="starting",
        ),
        dict(
            job="Fighter",
            level=1,
            xp=0,
            alignment="neutral",
            background="Soldier",
            species="Orc",
            revision="sheet2",
            origin="starting",
        ),
        (dict(classes=["Fighter", "Rogue"]), None),
    )
    test(
        [3],
        "assign",
        dict(values=[8, 10, 12, 13, 14, 15], axis=0, increase=1, eligible=True),
        dict(score=9, modifier=-1),
        (dict(axis=5, increase=2), dict(score=17, modifier=3)),
        (dict(values=[8] * 6), None),
        (dict(eligible=False), None),
    )
    test(
        [4],
        "origin",
        dict(
            languages=["A", "B"],
            standard=["A", "B", "C"],
            size="Small",
            speed=30,
            additional=["D"],
        ),
        dict(kind="Humanoid", common="Common", speed=30, size="Small", extras=1),
        (dict(languages=["C", "C"]), None),
    )
    test(
        [5],
        "training",
        dict(ability=3, skill=True, tool=True, relevant=True, save=False, trained=True),
        dict(modifier=5, advantage=True),
        (dict(save=True, trained=False), dict(modifier=3, advantage=False)),
        (dict(relevant=False), dict(modifier=5, advantage=False)),
    )
    test(
        [6],
        "passive",
        dict(perception=4, advantage=True, disadvantage=False),
        dict(passive=19),
        (dict(disadvantage=True), dict(passive=14)),
        (dict(advantage=False, disadvantage=True), dict(passive=9)),
    )
    test(
        [7],
        "vitality",
        dict(die=10, constitution=2, bonus=1),
        dict(maximum=13, dice=1),
        (dict(die=6, bonus=0), dict(maximum=8, dice=1)),
        (dict(die=7), None),
    )
    test(
        [8],
        "defense",
        dict(
            dex=3,
            bases=["armor", "other"],
            chosen="armor",
            alternatives=dict(armor=14, other=16),
            eligible=True,
            bonus=2,
        ),
        dict(ac=16),
        (dict(chosen="unarmored", eligible=False), dict(ac=13)),
        (dict(chosen="unknown"), None),
    )
    test(
        [9, 10],
        "check",
        dict(
            a=6,
            b=16,
            advantage=3,
            disadvantage=0,
            modifier=4,
            threshold=20,
            replace=0,
            replacement=2,
            used=False,
        ),
        dict(natural=16, total=20, success=True, spent=False),
        (dict(disadvantage=1), dict(natural=6, total=10, success=False)),
        (dict(advantage=0, disadvantage=1, replace=1), dict(natural=2, spent=True)),
        (dict(used=True, replace=2), None),
    )
    test(
        [11],
        "inspire",
        dict(
            has_one=True,
            grant=False,
            pass_to_pc=False,
            other=False,
            party=True,
            immediate=True,
            sides=8,
            original=8,
            new=1,
        ),
        dict(held=False, recipient=False, face=1),
        (dict(grant=True, pass_to_pc=True), dict(held=True, recipient=True, face=8)),
        (dict(grant=True, pass_to_pc=True, other=True), None),
        (dict(immediate=False), None),
    )
    test(
        [12],
        "initiative",
        dict(
            dex=3,
            surprise=True,
            impaired=False,
            unseen=False,
            a=14,
            b=5,
            pair="among_pcs",
            tie=True,
        ),
        dict(init=8, decider="players"),
        (dict(unseen=True, pair="between_pc_and_monster"), dict(init=17, decider="GM")),
    )
    test(
        [13, 27],
        "allowance",
        dict(
            own=True, granted=False, trigger=False, refresh=False, pool="action", left=1
        ),
        dict(remaining=0, resume=False),
        (dict(pool="bonus"), None),
        (dict(granted=True, pool="bonus"), dict(remaining=0)),
        (dict(own=False), None),
        (dict(pool="reaction", trigger=True, own=False), dict(resume=True)),
        (
            dict(pool="reaction", trigger=True, own=True, left=0, refresh=True),
            dict(remaining=0),
        ),
        (dict(left=0), None),
    )
    test(
        [14],
        "incident",
        dict(used=0, kind="object", window="move", attack=False),
        dict(cost=0, route="incidental", counted=1),
        (dict(used=1), dict(cost=1, route="Utilize", counted=2)),
        (dict(kind="brief", used=1), dict(cost=0, counted=1)),
        (dict(kind="equip", attack=True), dict(cost=0)),
        (dict(kind="equip"), None),
    )
    test(
        [24],
        "purchase",
        dict(
            cash=20500,
            price=500,
            coins=50,
            gear_oz=2384,
            strength=10,
            size="Medium",
            carried=True,
            equipped=False,
        ),
        dict(left=20000, capacity=2400, can_carry=True, equipped=False),
        (dict(coins=51), dict(can_carry=False)),
        (dict(carried=False, equipped=True), None),
        (dict(price=20501), None),
    )
    test(
        [103],
        "ruling",
        dict(decider="GM", legal=True, test=True, source="table"),
        dict(legal=True, roll=True, source="table"),
        (dict(decider="attacker"), None),
        (dict(legal=False), dict(roll=False)),
    )
    test(
        [104],
        "order",
        dict(authority="P", chooser="P", pending=["a", "b"], selected=["b", "a"]),
        dict(first="b"),
        (dict(selected=["a", "a"]), None),
        (dict(chooser="GM"), None),
    )
    walk = dict(
        own=True,
        speed=30,
        extra=0,
        used=5,
        feet=5,
        occupant="empty",
        terrain=False,
        stand=False,
        prone=False,
        move="walk",
        special=False,
        requires_check=False,
        passed=False,
    )
    travel_start = len(rows)
    test(
        [15, 105],
        "travel",
        walk,
        dict(spent=10, left=20, down=False),
        (dict(terrain=True, occupant="incapacitated", move="swim"), dict(spent=20)),
        (dict(occupant="ally", move="climb"), dict(spent=15)),
        (dict(occupant="tiny_occupant", move="climb", special=True), dict(spent=10)),
        (dict(occupant="other"), None),
        (dict(own=False), None),
        (dict(move="swim", requires_check=True), None),
        (dict(move="crawl", terrain=True, prone=True), dict(spent=20, down=True)),
        (dict(stand=True, prone=True), dict(spent=25, down=False)),
        (dict(stand=True, prone=True, speed=0), None),
        (dict(speed=8), None),
    )
    rows[travel_start]["then"] = [
        dict(
            key="travel",
            facts=dict(walk, speed=20, move="swim"),
            resume={"used": "spent"},
            expected=dict(spent=20, left=0),
        )
    ]
    test(
        [106],
        "jump",
        dict(
            run=10,
            high=False,
            strength=16,
            distance=12,
            left=15,
            obstacle=3,
            athletics=10,
            check=True,
            rough=True,
            acrobatics=9,
        ),
        dict(limit=16, clear=True, down=True, remaining=3),
        (dict(run=9), None),
        (dict(athletics=9), dict(clear=False)),
        (dict(acrobatics=10), dict(down=False)),
        (
            dict(high=True, obstacle=0, distance=6, rough=False),
            dict(limit=6, remaining=9),
        ),
        (dict(high=True, obstacle=0, run=0, distance=3), dict(limit=3)),
        (dict(left=11), None),
    )
    test(
        [16],
        "visibility",
        dict(
            degree="half",
            see_attacker=False,
            see_target=True,
            sight_required=True,
            reveal=True,
        ),
        dict(attack="advantage", bonus=2, blocked=False, revealed=True),
        (
            dict(degree="three_quarters", see_target=False),
            dict(attack="normal", bonus=5, blocked=True, revealed=False),
        ),
        (dict(degree="total"), dict(blocked=True)),
        (
            dict(see_target=False, sight_required=False, see_attacker=True),
            dict(attack="disadvantage", blocked=False),
        ),
    )
    test(
        [17],
        "response",
        dict(
            trigger=True,
            visible=True,
            protected=False,
            teleport=False,
            forced=False,
            ready=True,
            method="melee_weapon",
        ),
        dict(permitted=True, cost=1, timing="immediately_before_leaving", resume=True),
        *(
            (x, dict(permitted=False, cost=0))
            for x in [
                dict(forced=True),
                dict(teleport=True),
                dict(protected=True),
                dict(visible=False),
                dict(method="ranged"),
                dict(ready=False),
            ]
        ),
    )
    grip_start = len(rows)
    test(
        [25],
        "unarmed",
        dict(
            strength=3,
            bonus=2,
            form="grapple",
            larger=1,
            free=True,
            ability="strength",
            total=12,
            selected_by_target=True,
        ),
        dict(grabbed=True, dc=13, damage=0),
        (dict(form="hit"), dict(damage=4)),
        (dict(form="push", ability="dexterity", free=False), dict(push=5)),
        (dict(form="prone"), dict(down=True)),
        (dict(total=13), dict(grabbed=False)),
        (dict(free=False), None),
        (dict(larger=2), None),
        (dict(selected_by_target=False), None),
    )
    grip = dict(
        grabbed=True,
        escape=False,
        total=12,
        dc=13,
        separated=False,
        disabled=False,
        release=False,
        speed=30,
        tiny=False,
        smaller=1,
        feet=10,
        other=True,
    )
    rows[grip_start]["then"] = [
        dict(
            key="grip",
            facts=grip,
            resume={"grabbed": "grabbed", "dc": "dc"},
            expected=dict(held=True, current=0),
        )
    ]
    test(
        [26],
        "grip",
        grip,
        dict(held=True, current=0, disadvantage=True, extra=10, cost=0),
        (dict(smaller=2, other=False), dict(extra=0, disadvantage=False)),
        (dict(tiny=True), dict(extra=0)),
        (dict(escape=True, total=13), dict(held=False, current=30, cost=1)),
        (dict(separated=True), dict(held=False)),
        (dict(disabled=True), dict(held=False)),
        (dict(release=True), dict(held=False, cost=0)),
    )
    return rows
