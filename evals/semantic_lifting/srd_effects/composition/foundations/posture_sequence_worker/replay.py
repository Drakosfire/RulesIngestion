"""Replay all legal orders with independent per-recipient posture expectations."""

from collections import Counter
from copy import deepcopy
from itertools import product

from scripts.common_replay import batch
from semantic_lifting.reviewed import canonical, digest, require
from ..choice_worker.replay import use
from ..repeated_worker.replay import verify
from ..strike_worker.replay import request

VALID = ("near", "range", "split", "miss", "critical", "early", "immune", "oversize")
INVALID = ("spent", "stale", "future", "changed", "repeat_event", "prior")


def play(paths, programs, keys, reverse):
    stats = Counter()
    work = {}
    traces = {}

    def profile(child):
        return programs[child]["ports"]["offer"]["profile"]

    def step(child, target, trial, choice):
        part = use(programs, child, target)
        if not choice:
            del part["child"]
        if trial != "range":
            part["observed"]["feet"] = 5
        return part

    for key in sorted(keys, reverse=reverse):
        seq = programs[key]["ports"]["offer"]["sequence"]
        options = (
            sorted(seq["choices"], reverse=reverse)
            if "choices" in seq
            else [seq["child"]]
        )
        for order in product(options, repeat=seq["count"]):
            stats["orders"] += 1
            p = profile(order[0])
            for trial in VALID + INVALID:
                q = request(key, p, next(iter(p["distances"])))
                for name in ("target", "observed", "answers"):
                    del q[name]
                b = q["actors"]["b"]
                b.update(
                    ac=10,
                    properties={
                        "size": "Gargantuan" if trial == "oversize" else "Medium"
                    },
                    immunities={"Prone": trial == "immune"},
                )
                b["state"]["temporary"] = 2
                c = q["actors"]["c"] = deepcopy(b)
                c["state"]["target"] = "c"
                first = step(order[0], "b", trial, len(options) > 1)
                q.update(uses=[first], finish=False)
                if trial == "spent":
                    q["ledger"]["pools"]["a"]["action"] = 0
                elif trial == "stale":
                    q["expected"] = 3
                elif trial == "repeat_event":
                    q["ledger"]["resolved"].append(q["event"])
                elif trial == "future":
                    q["uses"].append(deepcopy(first))
                work[key, order, trial] = q

    def send(keys):
        for start in range(0, len(keys), 96):
            group = keys[start : start + 96]
            yield from zip(
                group,
                batch(paths, programs, cases=[work[k] for k in group]),
                strict=True,
            )

    pending = list(work)
    while pending:
        more = []
        for k, r in send(pending):
            key, order, trial = k
            q = work[k]
            uses = q["uses"]
            i = len(uses) - 1
            part = uses[i]
            status = r["status"]
            if status == "hold":
                require(
                    trial in INVALID and r == {"status": "hold"},
                    "unexpected refusal " + str((k, i)),
                )
                if trial in ("prior", "changed"):
                    require(
                        i == int(trial == "prior") and part["answers"],
                        "wrong refusal stage",
                    )
                stats["refused"] += 1
                continue
            require(i < len(order) and len(part["answers"]) <= 4, "unbounded")
            if status != "settled":
                require("ledger" not in r and "debit" not in r, "early payment")
            if status == "ask":
                d = r["decision"]
                if d["kind"] == "attack":
                    require(
                        not part["answers"]
                        and d["modifier"] == profile(order[i])["bonus"],
                        "attack identity",
                    )
                    face = (
                        1
                        if trial == "miss" and not i
                        else 20
                        if trial == "critical" and not i
                        else 18
                    )
                    value = [face] * d["pools"][0]["dice"]
                else:
                    require(d["kind"] == "damage" and part["answers"], "damage order")
                    value = [2] * d["pools"][0]["dice"] if d["critical"] else "average"
                part["answers"].append(dict(request=r["request"], value=value))
                if trial == "changed" or (trial == "prior" and i == 1):
                    uses[0]["observed"]["advantage"] = True
            elif status == "continue":
                require(
                    len(r["strikes"]) == len(uses)
                    and r["remaining"] == len(order) - len(uses) > 0
                    and not q["finish"],
                    "prefix",
                )
                if trial == "early":
                    q["finish"] = True
                else:
                    target = "c" if trial == "split" and i % 2 == 0 else "b"
                    uses.append(step(order[i + 1], target, trial, "child" in part))
            else:
                require(
                    status == "settled"
                    and trial in VALID
                    and len(uses) == (1 if trial == "early" else len(order)),
                    "unexpected settlement",
                )
                actors = deepcopy(q["actors"])
                down = {}
                for j, (u, s) in enumerate(zip(uses, r["strikes"], strict=True)):
                    child = order[j]
                    target = u["target"]
                    p = profile(child)
                    require(
                        s.get("child") == u.get("child")
                        and s["event"] == digest(canonical([q["event"], j])),
                        "unbound event",
                    )
                    verify(
                        dict(q, actors=actors, uses=[u]),
                        dict(r, strikes=[s]),
                        p,
                        trial if not j else "same",
                    )
                    mode = "normal"
                    if target in down:
                        close = u["observed"]["feet"] <= 5
                        mode = "advantage" if close else "disadvantage"
                        stats["near" if close else "far"] += 1
                    require(
                        s["roll"]["mode"] == mode,
                        "wrong mode " + str((k, j, mode, s["roll"])),
                    )
                    grant = (
                        "on_hit" in p
                        and target not in down
                        and trial not in ("oversize", "immune")
                        and s["roll"]["success"]
                    )
                    require(("grant" in s) == grant, "grant scope " + str((k, j)))
                    if grant:
                        require(s["grant"] == p["on_hit"]["grant"], "wrong grant")
                        stats["grants"] += 1
                        down[target] = child
                    if "after" in s:
                        actors[target] = s["after"]
                        require(
                            actors[target].get("posture") == down.get(target),
                            "lost origin",
                        )
                stats["paid"] += 1
                stats[trial + "_cases"] += 1
                stats["split"] += int(len(down) > 1)
                traces[k] = r
                continue
            more.append(k)
        pending = more
    for k, r in send(list(traces)):
        require(r == traces[k], "replay drift")
        stats["replayed"] += 1
    require(
        stats["paid"] == stats["replayed"] == stats["orders"] * len(VALID)
        and stats["refused"] == len(INVALID) * stats["orders"],
        "case inventory",
    )
    return stats, digest(canonical(sorted(traces.items())))
