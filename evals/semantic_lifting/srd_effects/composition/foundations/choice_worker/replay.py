"""Replay each ordered choice through the existing attack and settlement contract."""

from collections import Counter
from copy import deepcopy
from itertools import product
from scripts.common_replay import batch
from semantic_lifting.reviewed import require, canonical, digest
from ..strike_worker.replay import request
from ..repeated_worker.replay import verify

VALID = ("same", "split", "early", "critical", "miss")
REJECT = (
    "missing",
    "foreign",
    "swap",
    "prior",
    "stale",
    "spent",
    "excess",
    "future",
    "duplicate",
)


def use(programs, child, target):
    profile = programs[child]["ports"]["offer"]["profile"]
    mode = sorted(profile["distances"])[0]
    return dict(
        child=child,
        target=target,
        observed=request(child, profile, mode)["observed"],
        answers=[],
    )


def check_result(q, r, programs, trial):
    actors = deepcopy(q["actors"])
    for i, (item, strike) in enumerate(zip(q["uses"], r["strikes"], strict=True)):
        require(
            strike["child"] == item["child"]
            and strike["event"] == digest(canonical([q["event"], i])),
            "unbound result",
        )
        target = item["target"]
        profile = programs[item["child"]]["ports"]["offer"]["profile"]
        verify(
            dict(q, actors=actors, uses=[item]),
            dict(r, strikes=[strike]),
            profile,
            trial if not i else "same",
        )
        if "after" in strike:
            actors[target] = strike["after"]


def play(paths, programs, selected, reverse):
    stats = Counter()
    work = {}
    for key in sorted(selected, reverse=reverse):
        seq = programs[key]["ports"]["offer"]["sequence"]
        options = sorted(seq["choices"], reverse=reverse)
        for order in product(options, repeat=seq["count"]):
            stats["orders"] += 1
            p = programs[order[0]]["ports"]["offer"]["profile"]
            for trial in (*VALID, *REJECT):
                q = request(key, p, sorted(p["distances"])[0])
                for name in ("observed", "target", "answers"):
                    q.pop(name)
                b = q["actors"]["b"]
                b["ac"] = 10
                b["state"]["temporary"] = 2
                c = q["actors"]["c"] = deepcopy(b)
                c["state"]["target"] = "c"
                first = use(programs, order[0], "b")
                q.update(uses=[first], finish=False)
                if trial == "missing":
                    del first["child"]
                if trial == "foreign":
                    first["child"] = key
                if trial == "stale":
                    q["expected"] = 3
                if trial == "spent":
                    q["ledger"]["pools"]["a"]["action"] = 0
                if trial == "duplicate":
                    q["ledger"]["resolved"].append(q["event"])
                if trial == "excess":
                    q["uses"] = [first] * (len(order) + 1)
                if trial == "future":
                    q["uses"].append(use(programs, order[1], "c"))
                work[key, order, trial] = q

    def send(keys):
        for start in range(0, len(keys), 96):
            group = keys[start : start + 96]
            yield from zip(
                group,
                batch(paths, programs, cases=[work[k] for k in group]),
                strict=True,
            )

    traces = {}
    pending = list(work)
    while pending:
        more = []
        for k, r in send(pending):
            key, order, trial = k
            q = work[k]
            uses = q["uses"]
            i = len(uses) - 1
            status = r["status"]
            if status == "hold":
                require(
                    trial in REJECT and r == {"status": "hold"},
                    "unexpected refusal " + str(k),
                )
                if trial in ("swap", "prior"):
                    require(
                        i == int(trial == "prior") and uses[i]["answers"],
                        "premature rejection",
                    )
                stats["refused"] += 1
                continue
            require(
                i < len(order) and len(uses[i]["answers"]) <= 3,
                "unexpected continuation",
            )
            if status == "settled":
                require(
                    trial in VALID
                    and len(uses) == (1 if trial == "early" else len(order)),
                    "settled too early",
                )
                check_result(q, r, programs, trial)
                traces[k] = r
                stats["paid"] += 1
                stats[trial] += 1
                continue
            require("debit" not in r and "ledger" not in r, "premature debit")
            if status == "continue":
                require(
                    len(r["strikes"]) == len(uses)
                    and r["remaining"] == len(order) - len(uses) > 0,
                    "prefix",
                )
                if trial == "early":
                    require(not q["finish"], "repeated finish")
                    q["finish"] = True
                else:
                    uses.append(
                        use(
                            programs,
                            order[i + 1],
                            "c" if trial == "split" and i % 2 == 0 else "b",
                        )
                    )
            else:
                require(status == "ask", "unexpected decision")
                d = r["decision"]
                if d["kind"] == "attack":
                    profile = programs[order[i]]["ports"]["offer"]["profile"]
                    require(
                        not uses[i]["answers"] and d["modifier"] == profile["bonus"],
                        "attack identity",
                    )
                    value = [
                        1
                        if trial == "miss" and not i
                        else 20
                        if trial == "critical" and not i
                        else 18
                    ]
                else:
                    require(
                        d["kind"] == "damage" and uses[i]["answers"], "damage decision"
                    )
                    value = [2] * d["pools"][0]["dice"] if d["critical"] else "average"
                uses[i]["answers"].append(dict(request=r["request"], value=value))
                if trial == "swap" or (trial == "prior" and i == 1):
                    choices = programs[key]["ports"]["offer"]["sequence"]["choices"]
                    uses[0]["child"] = next(v for v in sorted(choices) if v != order[0])
            more.append(k)
        pending = more
    for k, r in send(list(traces)):
        require(r == traces[k], "replay drift")
        stats["replayed"] += 1
    require(
        stats["paid"] == stats["replayed"] == stats["orders"] * len(VALID)
        and stats["refused"] == len(REJECT) * stats["orders"],
        "order totals",
    )
    return stats, digest(canonical(sorted(traces.items())))
