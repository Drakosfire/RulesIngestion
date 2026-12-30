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
        dict(
            values=[8, 10, 12, 13, 14, 15],
            axis=0,
            eligible=["str", "dex", "cha"],
            selected=["str", "cha"],
        ),
        dict(stat="str", score=9, modifier=-1, increase=1),
        (dict(axis=5), dict(stat="cha", score=17, modifier=3, increase=2)),
        (dict(axis=3), dict(score=13, increase=0)),
        (dict(selected=["str", "dex", "cha"], axis=5), dict(increase=1, score=16)),
        (dict(values=[8] * 6), None),
        (dict(selected=["str", "str"]), None),
        (dict(selected=["con", "str"]), None),
        (dict(selected=["cha"]), None),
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
            funding=["background", "class"],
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
        (dict(funding=["class"]), None),
        (dict(carried=True, equipped=True), dict(equipped=True, can_carry=True)),
    )
    test(
        [103],
        "ruling",
        dict(decider="GM", legal=True, test=True, source="table"),
        dict(legal=True, roll=True, source="table"),
        (dict(decider="attacker"), None),
        (dict(legal=False), dict(roll=False)),
    )
    rows[-3]["then"] = [
        dict(
            key="check",
            facts=dict(
                a=7,
                b=1,
                advantage=0,
                disadvantage=0,
                modifier=3,
                threshold=10,
                replace=0,
                replacement=1,
                used=False,
            ),
            expected=dict(total=10, success=True),
        )
    ]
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
        drop=False,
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
        (dict(drop=True, feet=0), dict(spent=5, down=True)),
        (dict(drop=True, speed=0, used=0, feet=0), None),
    )
    rows[travel_start]["then"] = [
        dict(
            key="allowance",
            facts=dict(
                own=True,
                granted=False,
                trigger=False,
                refresh=False,
                pool="action",
                left=1,
            ),
            expected=dict(remaining=0),
        ),
        dict(
            key="travel",
            facts=dict(walk, speed=20, move="swim"),
            resume={"used": "spent"},
            expected=dict(spent=20, left=0),
        ),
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
    rows[-7]["then"] = [
        dict(
            key="allowance",
            facts=dict(
                own=False,
                granted=False,
                trigger=False,
                refresh=False,
                pool="reaction",
                left=1,
            ),
            resume=dict(trigger="permitted"),
            expected=dict(resume=True, remaining=0),
        )
    ]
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
    obs = dict(
        active=[],
        charmer=False,
        fear_visible=False,
        toward_fear=False,
        willing=True,
        observer_sees=False,
        visual=True,
        auditory=False,
        harmful=False,
        attack=True,
        distance=5,
        speed=31,
        level=0,
        weight=100,
        concentrating=True,
        prone_before=False,
        ability="dexterity",
    )
    adv, dis, normal = "advantage", "disadvantage", "normal"

    def status(line, states, want, *extra, **over):
        test([line], "status", {**obs, "active": states, **over}, want, *extra)

    status(
        107,
        ["blind"],
        dict(auto_fail=True, incoming=adv, outgoing=dis),
        (dict(visual=False), dict(auto_fail=False)),
        (dict(active=["deaf"], auditory=True), dict(auto_fail=True)),
        (dict(active=["deaf"]), dict(auto_fail=False)),
        (dict(active=["other"]), None),
    )
    status(
        108,
        ["charm"],
        dict(eligible=False, social=adv),
        (dict(attack=False, harmful=True), dict(eligible=False)),
        (dict(attack=False), dict(eligible=True)),
        (dict(charmer=False), dict(eligible=True, social=normal)),
        charmer=True,
    )
    status(
        109,
        ["fear"],
        dict(approach=False, outgoing=dis, check=dis),
        (dict(fear_visible=False), dict(approach=False, outgoing=normal, check=normal)),
        (dict(willing=False), dict(approach=True)),
        fear_visible=True,
        toward_fear=True,
    )
    status(
        110,
        ["unable"],
        dict(
            act=False,
            bonus=False,
            react=False,
            speak=False,
            focus=False,
            initiative=dis,
        ),
    )
    rows[-1]["then"] = [
        dict(
            key="status",
            facts=obs,
            resume={"concentrating": "focus"},
            expected=dict(act=True, focus=False),
        )
    ]
    status(
        111,
        ["invisible"],
        dict(
            incoming=dis, outgoing=adv, targetable=False, concealed=True, initiative=adv
        ),
        (
            dict(observer_sees=True),
            dict(incoming=normal, outgoing=normal, targetable=True, initiative=adv),
        ),
        (
            dict(active=["invisible", "blind", "unable"]),
            dict(initiative=normal, outgoing=normal, incoming=normal),
        ),
    )
    status(
        112,
        [],
        dict(incoming=adv, outgoing=dis, stand=15, rightable=True),
        (dict(distance=6), dict(incoming=dis)),
        (dict(speed=0), dict(rightable=False)),
        prone_before=True,
    )
    status(113, ["poison"], dict(poison=True, check=dis, outgoing=dis))
    status(
        114,
        ["restrained"],
        dict(motion=0, save=dis, incoming=adv, outgoing=dis),
        (dict(ability="strength"), dict(save=normal)),
    )
    for i, key in enumerate(("stun", "paralysis", "stone", "out"), 115):
        specific = dict(
            stun=dict(motion=31),
            paralysis=dict(crit=True, motion=0),
            stone=dict(
                load=1000,
                ages=False,
                changed_owned=True,
                stone=True,
                resists=True,
                motion=0,
                poison=False,
            ),
            out=dict(aware=False, drop=True, out=True, prone=True, motion=0, crit=True),
        )
        status(
            i,
            [key, "poison"] if key == "stone" else [key],
            dict(act=False, focus=False, incoming=adv, failed=True, **specific[key]),
            (dict(ability="strength", distance=6), dict(failed=True, crit=False)),
            (dict(ability="wisdom"), dict(failed=False)),
        )
    effects = {"Unconscious": "out", "Prone": "prone"}
    rows[-3].update(
        effects=effects,
        then=[
            dict(
                key="status",
                facts=obs,
                resume={"prone_before": "prone", "concentrating": "focus"},
                effects=effects,
                expected=dict(aware=True, prone=True, focus=False, out=False),
            )
        ],
    )
    rows[-3]["then"].append(
        dict(
            key="travel",
            facts=dict(walk, used=0, feet=0, stand=True),
            resume=dict(prone="prone", speed="motion"),
            effects={"Prone": "down"},
            expected=dict(spent=15, down=False),
        )
    )
    status(
        119,
        [],
        dict(penalty=4, motion=21, dead=False),
        (dict(level=6, speed=25), dict(penalty=12, motion=0, dead=True)),
        (dict(level=7), None),
        level=2,
    )
    rows[-2]["patch"] = {"defeated": "dead"}
    test(
        [18],
        "strike",
        dict(
            natural=20,
            bonus=-10,
            ac=30,
            forced=False,
            fixed=3,
            qualifying=2,
            dice=4,
            total=14,
        ),
        dict(hit=True, critical=True, damage=17, required=4),
        (
            dict(natural=1, bonus=50, dice=0, total=0),
            dict(hit=False, critical=False, damage=0),
        ),
        (
            dict(natural=12, ac=12, bonus=0, dice=2, total=4, fixed=-5),
            dict(hit=True, critical=False, damage=0),
        ),
        (dict(natural=15, ac=10, bonus=0, forced=True), dict(critical=True, damage=17)),
        (dict(dice=2), None),
    )
    test(
        [21],
        "mercy",
        dict(melee=True, final=0, maximum=22),
        dict(hp=1, rest="short_rest", out=True, prone=True),
        (dict(melee=False), None),
        (dict(final=1), None),
    )
    aid = dict(
        was_prone=True,
        before=1,
        maximum=22,
        knocked=True,
        action=True,
        other_actor=True,
        medicine=9,
        other_cause=False,
        finished=False,
        amount=0,
    )
    rows[-3].update(
        patch={"hp": "hp"},
        effects=effects,
        then=[
            dict(
                key="aid",
                facts=aid,
                resume={"before": "hp", "knocked": "out"},
                expected=dict(out=True, remains=True),
                patch={"hp": "hp"},
            ),
            dict(
                key="aid",
                facts=dict(aid, medicine=10),
                resume={"before": "hp", "knocked": "remains"},
                expected=dict(out=False, remains=False),
                patch={"hp": "hp"},
                effects={"Unconscious": "out", "Prone": "was_prone"},
            ),
        ],
    )
    test(
        [21],
        "aid",
        aid,
        dict(remains=True, out=True, was_prone=True),
        (dict(medicine=10, action=False), dict(out=True)),
        (dict(medicine=10, other_actor=False), dict(out=True)),
        (dict(finished=True), dict(out=False)),
        (dict(amount=99), dict(hp=22, out=False)),
        (dict(amount=1, other_cause=True), dict(out=True, remains=False)),
    )
    short = dict(
        kind="short",
        start=12,
        wait=0,
        prior=0,
        slept=0,
        light=60,
        meditation=0,
        segment=60,
        breaks=0,
        event="finish",
        resume_now=False,
        stopped=False,
        trance=False,
        asleep_now=False,
        hp=12,
        maximum=20,
        original=22,
        temp=3,
        dice=1,
        spend=True,
        die=10,
        roll=1,
        con=-2,
        reduced=8,
        normal=12,
        exhaustion=2,
        protected=0,
    )
    long = dict(
        short,
        kind="long",
        wait=960,
        slept=360,
        light=120,
        segment=480,
        dice=0,
        spend=False,
        roll=0,
    )
    brief, full = "finish_short_rest", "finish_long_rest"

    def rest(line, base, want, recharge=None, **extra):
        facts = {**base, **extra}
        test([line], "rest", facts, want)
        q = rows[-1]
        q["patch"] = {"hp": "health", "max_hp": "cap", "temp_hp": "buffer"}
        if recharge is not None:
            q["recharge"] = recharge
        return q

    rest(
        22,
        short,
        dict(
            health=13,
            available=0,
            occurrence=brief,
            remaining=2,
            score_after=8,
            buffer=3,
        ),
        1,
    )
    rest(22, short, dict(health=20, available=0), roll=10, con=2)
    rest(22, short, dict(health=12, available=1), spend=False, roll=0)
    for v in [
        dict(start=0),
        dict(segment=59, light=59),
        dict(dice=0),
        dict(roll=11),
        dict(stopped=True),
        dict(event="hour_of_exertion"),
    ]:
        rest(22, short, None, **v)
    rest(
        23,
        long,
        dict(
            health=22,
            cap=22,
            score_after=12,
            available=1,
            remaining=1,
            buffer=0,
            occurrence=full,
        ),
        2,
    )
    rest(23, long, dict(remaining=2), protected=2)
    rest(23, long, dict(remaining=0), exhaustion=1)
    rest(
        23,
        long,
        dict(occurrence=full, sleeping=False),
        trance=True,
        meditation=240,
        segment=240,
        slept=0,
        light=0,
    )
    rest(
        23,
        long,
        dict(occurrence="none", sleeping=True),
        event="observe",
        asleep_now=True,
        slept=90,
        light=0,
        segment=90,
    )
    rest(
        23,
        long,
        dict(occurrence="none", sleeping=False),
        event="observe",
        slept=90,
        light=15,
        segment=105,
    )
    rest(23, long, None, asleep_now=True)
    for v in [
        dict(start=0),
        dict(wait=959),
        dict(slept=359, light=121),
        dict(slept=359, segment=479),
        dict(meditation=240, segment=240, slept=0, light=0),
        dict(spend=True),
        dict(segment=481),
    ]:
        rest(23, long, None, **v)
    events = ["rolls_initiative", "casts_non_cantrip", "takes_damage"]
    for event in events:
        rest(
            120,
            short,
            dict(occurrence="none", health=12, available=1, closed=True),
            0,
            event=event,
            spend=False,
            roll=0,
        )
        rest(120, short, None, event=event)
    rest(
        120,
        short,
        dict(occurrence="none", closed=False),
        0,
        event="casts_cantrip",
        spend=False,
        roll=0,
    )
    for event in events + ["hour_of_exertion"]:
        rest(
            121,
            long,
            dict(occurrence="none", closed=True),
            event=event,
            slept=0,
            light=59,
            segment=59,
        )
        rest(
            121,
            long,
            dict(occurrence=brief, closed=True, health=12, available=0, remaining=2),
            1,
            event=event,
            slept=0,
            light=60,
            segment=60,
        )
    q = rest(
        121,
        long,
        dict(occurrence=brief, closed=False, interruptions=1, total=60),
        event="rolls_initiative",
        resume_now=True,
        slept=60,
        light=0,
        segment=60,
    )

    def follow(want, **extra):
        q["then"].append(
            dict(
                key="rest",
                facts={**long, **extra},
                expected=want,
                patch=q["patch"],
                resume=dict(
                    prior="total",
                    breaks="interruptions",
                    stopped="closed",
                    hp="health",
                    dice="available",
                    exhaustion="remaining",
                ),
            )
        )

    q["then"] = []
    follow(
        dict(occurrence="none", total=90, interruptions=2),
        event="takes_damage",
        resume_now=True,
        slept=90,
        light=0,
        segment=30,
    )
    follow(
        dict(occurrence=full, closed=True, total=600, health=22, remaining=1),
        slept=480,
        segment=510,
    )
    rest(121, long, None, breaks=2, prior=90, segment=509, slept=479)
    rest(121, long, None, breaks=1, prior=60, segment=420)
    return rows
