"""Submit only observations, tabletop answers and actor-bound ownership to the worker."""

from copy import deepcopy
from collections import Counter
from semantic_lifting.reviewed import canonical, digest, require
from scripts.common_replay import batch


def body(name):
    return dict(
        actor=dict(scope="monster"),
        state=dict(
            target=name, hp=200, maximum=200, temporary=0, adjustments=[], defenses=[]
        ),
    )


def request(key, profile, mode):
    identity = profile["owner"]
    actor = dict(**body("a"), definition=identity, can_act=True, version=7)
    target = dict(**body("b"), ac=10 + profile["bonus"])
    return dict(
        action=key,
        actors=dict(a=actor, b=target),
        owner="a",
        grant=dict(
            actor="a",
            action=key,
            revision=4,
            definition=identity,
            version=7,
            eligible=True,
        ),
        target="b",
        observed=dict(
            mode=mode,
            feet=profile["distances"][mode][0],
            eligible=True,
            advantage=False,
            disadvantage=False,
        ),
        ledger=dict(
            revision=4,
            turn=2,
            cursor=5,
            owner="a",
            resolved=[],
            pools=dict(a=dict(action=1), b=dict(action=1)),
        ),
        event="trial",
        turn=2,
        cursor=5,
        revision=4,
        expected=4,
        sources=[],
        answers=[],
    )


def play(paths, programs, selected, reverse):
    work = {}
    for key in sorted(selected, reverse=reverse):
        p = programs[key]["ports"]["offer"]["profile"]
        for mode, bounds in p["distances"].items():
            base = request(key, p, mode)
            for trial in (
                "hit",
                "miss",
                "critical",
                "average",
                "resisted",
                "disabled",
                "spent",
                "stale",
                "wrong_owner",
                "wrong_version",
                "out_of_range",
                "another_turn",
                "used",
                "self",
                "unresolved",
                "extra",
                "already_decided",
                "retarget",
                "bad_face",
                "bad_damage",
                "critical_average",
                "opposed",
                "forced_miss",
                "forced_hit",
                "vulnerable",
                "immune",
                "zero",
            ):
                q = deepcopy(base)
                a = q["actors"]["a"]
                b = q["actors"]["b"]
                obs = q["observed"]
                if trial == "disabled":
                    a["can_act"] = False
                if trial == "spent":
                    q["ledger"]["pools"]["a"]["action"] = 0
                if trial == "stale":
                    q["revision"] = 5
                if trial == "wrong_owner":
                    a["definition"] = q["grant"]["definition"] = "other"
                if trial == "wrong_version":
                    a["version"] = 9
                if trial == "out_of_range":
                    obs["feet"] = bounds[-1] + 1
                if trial == "another_turn":
                    q["ledger"]["owner"] = "b"
                if trial == "used":
                    q["ledger"]["resolved"].append("trial")
                if trial == "self":
                    q["target"] = "a"
                if trial == "unresolved":
                    q["sources"] = [{"action": "other"}]
                if trial == "already_decided":
                    q["hit"] = True
                if trial == "opposed":
                    obs.update(advantage=True, disadvantage=True)
                if trial == "forced_miss":
                    b["ac"] = 1
                if trial == "forced_hit":
                    b["ac"] = 100
                if trial in ("resisted", "vulnerable", "immune"):
                    effect = {
                        "resisted": "resistance",
                        "vulnerable": "vulnerability",
                        "immune": "immunity",
                    }[trial]
                    b["state"].update(
                        temporary=2,
                        defenses=[
                            dict(
                                source="guard",
                                kind=effect,
                                damage_type=p["damage"]["kind"],
                            )
                        ],
                    )
                if trial == "zero":
                    b["state"].update(hp=1)
                work[key, mode, trial] = q
            if len(bounds) == 2:
                q = deepcopy(base)
                q["observed"]["feet"] = bounds[1]
                work[key, mode, "long"] = q
    stats = Counter()
    traces = {}

    def send(keys):
        for start in range(0, len(keys), 256):
            group = keys[start : start + 256]
            payload = [work[k] for k in group]
            result = batch(paths, programs, cases=payload)
            for k, r in zip(group, result, strict=True):
                yield k, r

    first = list(work)
    second = []
    third = []
    rejected = {
        "disabled",
        "spent",
        "stale",
        "wrong_owner",
        "wrong_version",
        "out_of_range",
        "another_turn",
        "used",
        "self",
        "unresolved",
        "already_decided",
    }

    def refused(k, r):
        require(r == {"status": "hold"}, "unrefused " + str(k))
        stats["refused"] += 1
        traces[k] = r

    for k, r in send(first):
        trial = k[2]
        if trial in rejected:
            refused(k, r)
            continue
        require(
            r["status"] == "ask"
            and r["decision"]["kind"] == "attack"
            and r["decision"]["pools"]
            == [dict(dice=2 if trial == "long" else 1, sides=20)],
            "roll " + str((k, r)),
        )
        faces = {
            "miss": [9],
            "forced_miss": [1],
            "critical": [20],
            "forced_hit": [20],
            "critical_average": [20],
            "long": [20, 10],
            "bad_face": [21],
        }.get(trial, [10])
        work[k]["answers"].append(dict(request=r["request"], value=faces))
        if trial == "retarget":
            work[k]["actors"]["c"] = body("c") | dict(ac=8)
            work[k]["target"] = "c"
        if trial == "extra":
            work[k]["answers"].append(dict(request=r["request"], value=[]))
        second.append(k)

    def validate(k, r):
        key, mode, trial = k
        require(r.get("status") == "settled", "settle " + str((k, r)))
        ledger = r["ledger"]
        expected = deepcopy(work[k]["ledger"])
        expected.update(cursor=6, revision=5, resolved=["trial"])
        expected["pools"]["a"]["action"] = 0
        require(
            ledger == expected and r["debit"] == dict(pool="action", amount=1),
            "payment " + str(k),
        )
        stats["paid"] += 1
        result = r["strike"]
        p = programs[key]["ports"]["offer"]["profile"]
        d = p["damage"]
        crit = trial in ("critical", "forced_hit")
        miss = trial in ("miss", "forced_miss")
        require(
            result["target"] == "b"
            and result["actor"] == "a"
            and result["roll"]["success"] != miss
            and result["critical"] == crit
            and result["roll"]["mode"]
            == ("disadvantage" if trial == "long" else "normal"),
            "outcome " + str(k),
        )
        if miss:
            stats["miss"] += 1
            require("impact" not in result and "after" not in result, "miss damage")
        else:
            if "fixed" in d:
                value = d["fixed"]
                stats["fixed"] += 1
            elif trial == "average":
                value = d["average"]
                stats["average"] += 1
            else:
                value = d["dice"] * (2 if crit else 1) * 2 + d["modifier"]
                stats["rolled"] += 1
            require(result["impact"]["amount"] == value, "raw " + str(k))
            hp = 200
            temp = 0
            if trial == "zero":
                hp = 1
            if trial in ("resisted", "vulnerable", "immune"):
                temp = 2
                value = {"resisted": value // 2, "vulnerable": value * 2, "immune": 0}[
                    trial
                ]
            after = result["after"]
            require(
                after["state"]["hp"] == max(0, hp - max(0, value - temp))
                and after["state"]["temporary"] == max(0, temp - value),
                "allocation " + str(k),
            )
            if trial == "zero":
                require(after["actor"]["dead"] is True, "monster life")
        stats["critical"] += int(crit)
        stats[trial + "_cases"] += 1
        traces[k] = r

    settled = []
    for k, r in send(second):
        key, _, trial = k
        d = programs[key]["ports"]["offer"]["profile"]["damage"]
        if trial in ("extra", "retarget", "bad_face"):
            refused(k, r)
            continue
        if "fixed" in d or trial in ("miss", "forced_miss"):
            if trial in ("critical_average", "bad_damage"):
                require(r.get("status") == "settled", "unexpected fixed choice")
                work[k]["answers"].append(dict(request="extra", value=[1]))
                third.append(k)
            else:
                validate(k, r)
                settled.append(k)
            continue
        crit = trial in ("critical", "forced_hit", "critical_average")
        n = d["dice"] * (2 if crit else 1)
        require(
            r.get("status") == "ask"
            and r["decision"]
            == dict(
                kind="damage",
                critical=crit,
                pools=[dict(dice=n, sides=d["sides"])],
                modifier=d["modifier"],
                **({} if crit else {"average": d["average"]}),
            ),
            "damage " + str((k, r)),
        )
        value = (
            "average"
            if trial in ("average", "critical_average")
            else [2] * (n + int(trial == "bad_damage"))
        )
        work[k]["answers"].append(dict(request=r["request"], value=value))
        third.append(k)

    for k, r in send(third):
        if k[2] in ("critical_average", "bad_damage"):
            refused(k, r)
        else:
            validate(k, r)
            settled.append(k)
    for k, r in send(settled[::-1]):
        require(traces[k] == r, "retry")
        stats["replayed"] += 1
    stats["resisted"] = stats["resisted_cases"]
    require(
        len(traces) == len(work) and stats["replayed"] == stats["paid"],
        "missing outcome",
    )
    return stats, {"/".join(k): digest(canonical(v)) for k, v in traces.items()}
