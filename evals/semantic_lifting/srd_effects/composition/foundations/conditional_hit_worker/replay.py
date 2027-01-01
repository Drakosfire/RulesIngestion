"""Drive the existing attack protocol with independent printed thresholds."""

from collections import Counter
from copy import deepcopy
from scripts.common_replay import batch
from semantic_lifting.reviewed import require, canonical, digest
from ..strike_worker.replay import request
import gate
from pathlib import Path

HELD = ("unknown", "missing", "unreviewed", "unbound", "changed", "stale")
VARIANTS = ("critical", "miss", "immune", "zero", "resisted", "fatal", "opposed")


def play(paths, programs, selected, reverse, comparison):
    policy = gate.load(Path(__file__).parent.parent / "conditional_hits/policy.json")
    sizes = policy["ordering"]
    expected = {v["key"]: v["ceiling"] for v in comparison.values()}
    work = {}
    stats = Counter()
    traces = {}

    def send(keys):
        keys = list(keys)
        for start in range(0, len(keys), 150):
            group = keys[start : start + 150]
            result = batch(paths, programs, cases=[work[k] for k in group])
            yield from zip(group, result, strict=True)

    def refuse(k, r):
        require(r == {"status": "hold"}, str((k, r)))
        traces[k] = r
        stats["refused"] += 1

    for key in sorted(selected, reverse=reverse):
        p = programs[key]["ports"]["offer"]["profile"]
        (mode,) = p["distances"]
        for trial in (*sizes, *HELD, *VARIANTS):
            q = request(key, p, mode)
            b = q["actors"]["b"]
            b.update(
                properties={"size": trial if trial in sizes else sizes[0]},
                immunities={"Prone": trial == "immune"},
            )
            if trial == "missing":
                del b["properties"]
            if trial == "unknown":
                b["properties"]["size"] = "unobserved"
            if trial == "unbound":
                b["posture"] = "unknown"
            if trial == "unreviewed":
                del b["immunities"]
            if trial in ("zero", "resisted"):
                b["state"]["defenses"] = [
                    dict(
                        source="guard",
                        kind="immunity" if trial == "zero" else "resistance",
                        damage_type=p["damage"]["kind"],
                    )
                ]
            if trial == "fatal":
                b["state"]["hp"] = 1
            if trial == "opposed":
                q["observed"].update(advantage=True, disadvantage=True)
            work[key, trial] = q

    next_cases = []
    for k, r in send(work):
        _, trial = k
        if trial in HELD[:-2]:
            refuse(k, r)
            continue
        require(
            r["status"] == "ask" and r["decision"]["pools"] == [dict(dice=1, sides=20)],
            str((k, r)),
        )
        q = work[k]
        q["answers"].append(
            dict(
                request=r["request"], value=[{"critical": 20, "miss": 1}.get(trial, 10)]
            )
        )
        if trial == "changed":
            q["actors"]["b"]["immunities"]["Prone"] = True
        if trial == "stale":
            q["actors"]["b"]["properties"]["size"] = sizes[1]
        next_cases.append(k)

    def validate(k, r):
        key, trial = k
        require(r["status"] == "settled", str((k, r)))
        expected_ledger = deepcopy(work[k]["ledger"])
        expected_ledger.update(cursor=6, revision=5, resolved=["trial"])
        expected_ledger["pools"]["a"]["action"] = 0
        require(
            r["ledger"] == expected_ledger
            and r["debit"] == dict(pool="action", amount=1),
            "payment",
        )
        strike = r["strike"]
        if trial in sizes:
            grant = sizes.index(trial) <= sizes.index(expected[key])
            stats["accepted" if grant else "excluded"] += 1
        else:
            grant = trial not in ("miss", "immune", "fatal")
            stats[trial] += 1
        require(
            strike["target"] == "b"
            and strike["critical"] == (trial == "critical")
            and strike["roll"]["success"] == (trial != "miss"),
            "roll",
        )
        if trial == "miss":
            require(
                not {"grant", "impact", "after"}.intersection(strike),
                "miss contribution",
            )
        else:
            profile = programs[key]["ports"]["offer"]["profile"]
            after = strike["after"]
            d = profile["damage"]
            raw = d["average"] if trial != "critical" else 2 * d["dice"] + d["modifier"]
            taken = {"zero": 0, "resisted": raw // 2}.get(trial, raw)
            require(
                strike["impact"]["amount"] == raw
                and after["state"]["hp"] == (0 if trial == "fatal" else 200 - taken),
                "damage " + str(k),
            )
            require(after["actor"]["dead"] == (trial == "fatal"), "life")
            require(
                strike.get("grant") == (profile["on_hit"]["grant"] if grant else None)
                and after.get("posture") == (key if grant else None),
                "posture " + str(k),
            )
        traces[k] = r

    damage = []
    for k, r in send(next_cases):
        key, trial = k
        if trial in HELD:
            refuse(k, r)
        elif trial == "miss":
            validate(k, r)
        else:
            require(
                r["status"] == "ask" and r["decision"]["kind"] == "damage", str((k, r))
            )
            d = programs[key]["ports"]["offer"]["profile"]["damage"]
            answer = [1] * (2 * d["dice"]) if trial == "critical" else "average"
            work[k]["answers"].append(dict(request=r["request"], value=answer))
            damage.append(k)
    for k, r in send(damage):
        validate(k, r)

    # Use the resulting body unchanged as input to a new attack.
    follow = {}
    for key in sorted(selected, reverse=reverse):
        first = traces[key, sizes[0]]["strike"]["after"]
        for trial, mode in [
            ("close", "advantage"),
            ("both", "normal"),
            ("source", "disadvantage"),
            ("far", "disadvantage"),
        ]:
            q = deepcopy(work[key, sizes[0]])
            q.update(event="next", answers=[])
            if trial == "far" and q["observed"]["feet"] <= 5:
                continue
            if trial != "far":
                q["observed"]["feet"] = 5
            if trial in ("source", "both"):
                q["actors"]["a"]["posture"] = first["posture"]
            if trial != "source":
                q["actors"]["b"] = deepcopy(first)
            work[key, trial] = q
            follow[key, trial] = mode

    for k, r in send(follow):
        n = 1 if follow[k] == "normal" else 2
        require(
            r["status"] == "ask" and r["decision"]["pools"] == [dict(dice=n, sides=20)],
            "later dice " + str(k),
        )
        work[k]["answers"].append(dict(request=r["request"], value=[11, 9][:n]))
    hits = []
    for k, r in send(follow):
        if follow[k] == "disadvantage":
            traces[k] = r
        else:
            require(
                r["status"] == "ask" and r["decision"]["kind"] == "damage",
                "follow damage",
            )
            work[k]["answers"].append(dict(request=r["request"], value="average"))
            hits.append(k)
    for k, r in send(hits):
        traces[k] = r
    for k, mode in follow.items():
        s = traces[k]["strike"]
        require(
            s["roll"]["mode"] == mode
            and s["roll"]["success"] == (mode != "disadvantage")
            and "grant" not in s,
            "later mode " + str(k),
        )
        stats["later"] += 1
    require(work.keys() == traces.keys(), "receipt inventory")
    for k, r in send(traces):
        require(r == traces[k], "replay " + str(k))
        stats["replayed"] += 1
    return stats, digest(canonical(sorted(traces.items())))
