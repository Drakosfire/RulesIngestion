"""Exercise the compiled offers through the common program boundary."""

from collections import Counter
from copy import deepcopy

from scripts.common_replay import batch
from semantic_lifting.reviewed import canonical, digest, require
from ..strike_worker.replay import request


def verify(profile, q, trial, result, stats):
    strike = result["strike"]
    expected = deepcopy(q["ledger"])
    expected.update(cursor=6, revision=5, resolved=["trial"])
    expected["pools"]["a"]["action"] = 0
    require(
        result["ledger"] == expected
        and result["debit"] == {"pool": "action", "amount": 1},
        "payment",
    )
    require(
        strike["actor"] == "a"
        and strike["target"] == "b"
        and strike["event"] == "trial"
        and strike["critical"] == (trial == "critical")
        and strike["roll"]["success"] == (trial != "miss"),
        "outcome",
    )
    stats["paid"] += 1
    stats[trial] += 1
    if trial == "miss":
        require(all(k not in strike for k in ("impact", "damage", "after")), "miss")
        return
    target = q["actors"]["b"]["state"]
    parts = profile["damage"]["components"]
    actual = strike["damage"]["components"]
    amounts = Counter()
    for i, (spec, piece) in enumerate(zip(parts, actual, strict=True)):
        offset = 0
        if "fixed" in spec:
            stats["fixed"] += 1
            base = spec["fixed"]
        elif trial == "average" or (trial == "choice" and i == 0):
            base = spec["average"]
        else:
            base = spec["dice"] * (2 if trial == "critical" else 1) * (2 + i)
            offset = spec["modifier"]
        require(
            piece == dict(kind=spec["kind"], base=base, modifier=offset), "typed amount"
        )
        amounts[spec["kind"]] += max(0, base + offset)
    impact = strike["impact"]
    allocation = impact["allocation"]
    require(
        impact["amount"] == allocation["incoming"] == sum(amounts.values()), "one hit"
    )
    for defense in target["defenses"]:
        kind = defense["damage_type"]
        n = amounts[kind]
        amounts[kind] = {"resistance": n // 2, "vulnerability": n * 2, "immunity": 0}[
            defense["kind"]
        ]
    require(
        {k: p["taken"] for k, p in allocation["components"].items()} == amounts,
        "typed mitigation",
    )
    value = sum(amounts.values())
    after = strike["after"]
    require(
        allocation["taken"] == value
        and after["state"]["hp"]
        == max(0, target["hp"] - max(0, value - target["temporary"]))
        and after["state"]["temporary"] == max(0, target["temporary"] - value),
        "allocation",
    )
    if trial == "zero":
        require(after["actor"]["dead"] is True, "life")


def play(paths, programs, selected, reverse):
    work = {}
    stats = Counter()
    traces = {}
    reject = {
        "wrong_owner",
        "spent",
        "stale",
        "critical_average",
        "bad_roll",
        "changed",
        "extra",
        "ambiguous",
    }
    for key in sorted(selected, reverse=reverse):
        p = programs[key]["ports"]["offer"]["profile"]
        (mode,) = p["distances"]
        parts = p["damage"]["components"]
        require(
            len(parts) == 2 and parts[0]["kind"] != parts[1]["kind"],
            "population changed",
        )
        for trial in (
            "rolled",
            "miss",
            "critical",
            "average",
            "choice",
            "mixed",
            "immune",
            "zero",
            *sorted(reject),
        ):
            q = request(key, p, mode)
            state = q["actors"]["b"]["state"]
            if trial == "zero":
                state["hp"] = 1
            if trial == "wrong_owner":
                q["actors"]["a"]["definition"] = "other"
                q["grant"]["definition"] = "other"
            if trial == "spent":
                q["ledger"]["pools"]["a"]["action"] = 0
            if trial == "stale":
                q["expected"] = 3
            if trial == "ambiguous":
                state["adjustments"] = [{"add": 1}]
            if trial in {"mixed", "immune"}:
                state["temporary"] = 3
                for i, part in enumerate(parts):
                    defense = (
                        ("resistance", "vulnerability")[i]
                        if trial == "mixed"
                        else "immunity"
                    )
                    state["defenses"].append(
                        dict(damage_type=part["kind"], kind=defense, source="fixture")
                    )
            work[key, trial] = q

    def send(keys):
        for start in range(0, len(keys), 128):
            group = keys[start : start + 128]
            results = batch(paths, programs, cases=[work[k] for k in group])
            yield from zip(group, results, strict=True)

    settled = []
    pending = list(work)
    for step in range(4):
        remaining = []
        for k, r in send(pending):
            key, trial = k
            q = work[k]
            p = programs[key]["ports"]["offer"]["profile"]
            rolls = [
                (i, d) for i, d in enumerate(p["damage"]["components"]) if "dice" in d
            ]
            critical = trial in {"critical", "critical_average"}
            if r.get("status") == "hold":
                expected = {
                    "wrong_owner": 0,
                    "spent": 0,
                    "stale": 0,
                    "critical_average": 2,
                    "bad_roll": 1 + len(rolls),
                    "changed": 1,
                    "extra": 1 + len(rolls),
                    "ambiguous": 1 + len(rolls),
                }
                require(
                    expected.get(trial) == step and r == {"status": "hold"},
                    "early or unexpected refusal " + str(k),
                )
                stats["refused"] += 1
                traces[k] = r
                continue
            if r.get("status") == "settled":
                require(
                    trial not in reject
                    and step == (1 if trial == "miss" else 1 + len(rolls)),
                    "premature settlement",
                )
                verify(p, q, trial, r, stats)
                traces[k] = r
                settled.append(k)
                continue
            require(
                r["status"] == "ask" and set(r) == {"status", "request", "decision"},
                "pending mutation",
            )
            if step == 0:
                require(
                    r["decision"]
                    == dict(
                        kind="attack",
                        modifier=p["bonus"],
                        pools=[dict(dice=1, sides=20)],
                    ),
                    "attack",
                )
                value = [20 if critical else 1 if trial == "miss" else 10]
                if trial == "changed":
                    q["actors"]["b"]["state"]["temporary"] = 1
            else:
                i, d = rolls[step - 1]
                count = d["dice"] * (2 if critical else 1)
                expected = dict(
                    kind="damage",
                    critical=critical,
                    pools=[dict(dice=count, sides=d["sides"])],
                    modifier=d["modifier"],
                    component=i,
                    damage_type=d["kind"],
                )
                if not critical:
                    expected["average"] = d["average"]
                require(r["decision"] == expected, "typed question " + str(k))
                value = [2 + i] * count
                if trial in ("average", "critical_average") or (
                    trial == "choice" and i == 0
                ):
                    value = "average"
                if trial == "bad_roll" and step == len(rolls):
                    value.append(1)
            q["answers"].append(dict(request=r["request"], value=value))
            if trial == "extra" and step == len(rolls):
                q["answers"].append(dict(request="extra", value=[1]))
            remaining.append(k)
        pending = remaining
    require(not pending and len(work) == len(traces), "unsettled")
    for k, r in send(settled[::-1]):
        require(traces[k] == r, "retry")
        stats["replayed"] += 1
    return stats, {"/".join(k): digest(canonical(v)) for k, v in traces.items()}
