"""Check ordered settlements and counterexamples for every repeated offer."""

from collections import Counter
from copy import deepcopy
from scripts.common_replay import batch
from semantic_lifting.reviewed import require, canonical, digest
from ..strike_worker.replay import request

VALID = ("same", "split", "miss", "early", "critical", "resisted", "terminal")
REJECT = (
    "wrong_owner",
    "spent",
    "stale",
    "self",
    "future",
    "empty",
    "over",
    "changed",
    "dead",
    "answer",
    "duplicate",
    "retarget",
    "prior",
)


def verify(q, result, profile, trial):
    expected = deepcopy(q["ledger"])
    expected.update(cursor=6, revision=5, resolved=["trial"])
    expected["pools"]["a"]["action"] = 0
    require(
        result["ledger"] == expected
        and result["debit"] == {"pool": "action", "amount": 1},
        "single payment",
    )
    states = {k: deepcopy(v["state"]) for k, v in q["actors"].items()}
    dmg = profile["damage"]
    parts = dmg.get("components", [dmg])
    events = set()
    for i, (use, s) in enumerate(zip(q["uses"], result["strikes"], strict=True)):
        target = use["target"]
        require(
            s["event"] not in events and s["actor"] == "a" and s["target"] == target,
            "identity",
        )
        events.add(s["event"])
        if trial == "miss" and i == 0:
            require(not s["roll"]["success"] and "after" not in s, "miss")
            continue
        critical = trial == "critical" and i == 0
        require(
            s["roll"]["success"] and s["critical"] == critical, "independent outcome"
        )
        amounts = Counter()
        for d in parts:
            if "fixed" in d:
                value = d["fixed"]
            elif critical:
                value = max(0, 2 * d["dice"] * 2 + d["modifier"])
            else:
                value = d["average"]
            amounts[d["kind"]] += value
        if trial == "resisted" and target == "b":
            amounts[parts[0]["kind"]] //= 2
        state = states[target]
        total = sum(amounts.values())
        state["hp"] = max(0, state["hp"] - max(0, total - state["temporary"]))
        state["temporary"] = max(0, state["temporary"] - total)
        after = s["after"]["state"]
        require(
            after["hp"] == state["hp"] and after["temporary"] == state["temporary"],
            "sequential allocation",
        )
        if trial == "terminal" and i == 0:
            require(s["after"]["actor"]["dead"] is True, "terminal target")


def play(paths, programs, selected, reverse):
    stats = Counter()
    work = {}
    profiles = {}
    counts = {}
    for key in sorted(selected, reverse=reverse):
        seq = programs[key]["ports"]["offer"]["sequence"]
        p = profiles[key] = programs[seq["child"]]["ports"]["offer"]["profile"]
        n = counts[key] = seq["count"]
        for trial in (*VALID, *REJECT):
            q = request(key, p, sorted(p["distances"])[0])
            b = q["actors"]["b"]
            c = q["actors"]["c"] = deepcopy(b)
            c["state"]["target"] = "c"
            b["state"]["temporary"] = 2
            if trial in ("terminal", "dead"):
                b["state"].update(hp=1, temporary=0)
            if trial == "resisted":
                d = p["damage"]
                b["state"]["defenses"] = [
                    dict(
                        damage_type=d.get("components", [d])[0]["kind"],
                        kind="resistance",
                        source="fixture",
                    )
                ]
            use = {k: q.pop(k) for k in ("answers", "target", "observed")}
            q.update(uses=[use], finish=False)
            if trial == "spent":
                q["ledger"]["pools"]["a"]["action"] = 0
            if trial == "wrong_owner":
                q["actors"]["a"]["definition"] = q["grant"]["definition"] = "x"
            if trial == "stale":
                q["expected"] = 3
            if trial == "self":
                use["target"] = "a"
            if trial == "empty":
                q["uses"] = []
            if trial == "future":
                q["uses"].append(deepcopy(use))
            if trial == "over":
                q["uses"] = [use] * (n + 1)
            if trial == "duplicate":
                q["ledger"]["resolved"].append(q["event"])
            work[key, trial] = q

    def send(keys):
        for start in range(0, len(keys), 96):
            group = keys[start : start + 96]
            answers = batch(paths, programs, cases=[work[k] for k in group])
            yield from zip(group, answers, strict=True)

    pending = list(work)
    settled = []
    traces = {}
    while pending:
        more = []
        for k, r in send(pending):
            key, trial = k
            q = work[k]
            uses = q["uses"]
            i = len(uses) - 1
            status = r["status"]
            if status == "hold":
                require(
                    trial in REJECT and r == {"status": "hold"},
                    "unexpected refusal " + str(k),
                )
                if trial in ("prior", "dead"):
                    require(i == 1, "early refusal")
                if trial in ("changed", "retarget", "answer"):
                    require(uses[0]["answers"], "premature hold")
                stats["refused"] += 1
                continue
            require(
                uses and i < counts[key] and len(uses[i]["answers"]) <= 3,
                "unbounded request",
            )
            use = uses[i]
            if status == "settled":
                require(
                    trial in VALID
                    and len(uses) == (1 if trial == "early" else counts[key]),
                    "wrong completion",
                )
                verify(q, r, profiles[key], trial)
                traces[k] = r
                settled.append(k)
                stats["paid"] += 1
                stats[trial] += 1
                continue
            require("ledger" not in r and "debit" not in r, "premature debit")
            if status == "continue":
                require(
                    len(r["strikes"]) == len(uses)
                    and r["remaining"] == counts[key] - len(uses) > 0,
                    "wrong balance",
                )
                stats["continued"] += 1
                if trial == "early":
                    require(not q["finish"], "repeated early decision")
                    q["finish"] = True
                else:
                    target = (
                        "c"
                        if (trial in ("split", "resisted") and i % 2 == 0)
                        or trial == "terminal"
                        else "b"
                    )
                    uses.append(
                        dict(target=target, observed=use["observed"], answers=[])
                    )
            else:
                require(status == "ask", "unexpected decision")
                d = r["decision"]
                if d["kind"] == "attack":
                    require(
                        not use["answers"] and d["modifier"] == profiles[key]["bonus"],
                        "attack prompt",
                    )
                    value = [
                        1
                        if trial in ("miss", "prior") and not i
                        else 20
                        if trial == "critical" and not i
                        else 10
                    ]
                else:
                    require(d["kind"] == "damage" and use["answers"], "damage prompt")
                    value = [2] * d["pools"][0]["dice"] if d["critical"] else "average"
                use["answers"].append(dict(request=r["request"], value=value))
                if trial == "retarget":
                    use["target"] = "c"
                if trial == "changed":
                    q["actors"]["b"]["state"]["temporary"] = 3
                if trial == "answer":
                    use["answers"][0]["request"] = "bad"
                if trial == "prior" and i == 1:
                    # Alter the previous attack face, invalidating later requests.
                    uses[0]["answers"][0]["value"] = [2]
            more.append(k)
        pending = more
    for k, r in send(settled):
        require(r == traces[k], "non-deterministic replay")
        stats["replayed"] += 1
    require(
        stats["refused"] == len(REJECT) * len(selected)
        and stats["paid"] == stats["replayed"] == len(VALID) * len(selected),
        "trial totals",
    )
    return stats, digest(canonical(sorted(traces.items())))
