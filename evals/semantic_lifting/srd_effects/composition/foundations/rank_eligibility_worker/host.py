"""Observe eligibility and enforce it again at quote and use."""

from collections import Counter
from hashlib import sha256
import json
import os
from pathlib import Path
import shutil
import sys
from apps.live_control_server.services import attack_worker as w


def canonical(x):
    return json.dumps(x, sort_keys=True, separators=(",", ":")).encode()


def context(rows, origin=""):
    return dict(ranks=rows, total=sum(n for k, n in rows), origin=origin)


def lookup(ctx):
    return w.ask(dict(funding_sources=ctx))


first = "fighter_second_wind"
stock = "fighter_second_wind_uses"
second = "orc_adrenaline_rush"
invalid = dict(status="invalid")


def run(out):
    stats = Counter()
    data = json.loads(Path(os.environ["RFPROFILE"]).read_bytes())
    choices = data["program"]["ports"]["funding"]["choices"]
    base = []
    for k, v in data["predicates"].items():
        ranks = [[v.get("job", "Fighter").lower(), 1]]
        identity = v.get("origin", "")
        q = dict(sources=[k], balances={a: 1 for a in v["accounts"]})
        base.append((q, context(ranks, identity), w.ask(dict(funding=q))))
    w.stop()
    w.BUNDLE = out / "bundle"
    shutil.copyfile(os.environ["RFPROFILE"], w.BUNDLE / "funding.json")
    shutil.copyfile(os.environ["GWP"], w.BUNDLE / "binding.json")
    for q, ctx, old in base:
        got = w.ask(dict(funding=dict(q, rank_context=ctx)))
        assert (
            "offers" in old and got.pop("quantities", None) is not None and got == old
        ), (ctx, got)
        stats["prior"] += 1
    trace = sha256()
    for kind, rows in json.loads((out / "ranks.json").read_bytes()):
        rank = dict(rows).get("fighter", 0)
        for origin in ("Human", "Orc"):
            ctx = context(rows, origin)
            expected = {}
            if 1 <= rank <= 4:
                expected[first] = stock
            if origin == "Orc":
                expected[second] = second
            actual = lookup(ctx)
            assert actual == dict(total=ctx["total"], qualified=expected), (ctx, actual)
            stats["both"] += int(len(expected) == 2)
            stats["control"] += int(first in expected)
            stats["transfer"] += int(second in expected)
            trace.update(canonical([ctx, actual]))
        stats[kind] += 1
    sample = context([["wizard", 6], ["fighter", 4]], "ORC")
    (key,) = [k for k, v in choices.items() if v["pool"] == stock]
    q = dict(
        sources=[first, second], balances={stock: 1, second: 2}, rank_context=sample
    )

    def ask(q):
        return w.ask(dict(funding=q))

    healing = dict(q, choice=key, face=4, hp=1, maximum=30)
    assert ask(healing)["gain"] == 8 and ask(healing)["changes"] == {stock: 0}
    for ctx in (
        None,
        dict(sample, origin=None),
        dict(sample, total=6),
        dict(sample, bonus=8),
        context([["fighter", 5]], "Orc"),
        context([["wizard", 10]], "Orc"),
        context([["fighter", 4]], "Human"),
        dict(sample, origin="Half-Orc"),
    ):
        assert (
            ask(dict(q, rank_context=ctx))
            == ask(dict(healing, rank_context=ctx))
            == invalid
        ), ctx
        stats["refused"] += 1
    for k, v in data["predicates"].items():
        if k in [first, second]:
            continue
        assert (
            ask(dict(q, sources=[k], balances=dict.fromkeys(v["accounts"], 1)))
            == invalid
        )
        stats["refused"] += 1
    (rush,) = [k for k, v in choices.items() if v["pool"] == second]
    move = dict(
        q,
        choice=rush,
        facts=dict(movement=dict(speed=30, used=0, extra=0), temporary=0),
    )
    assert w.ask(dict(capability=move))["result"]["temporary"] == 4
    assert (
        w.ask(dict(capability=dict(move, rank_context=dict(sample, origin=""))))
        == invalid
    )
    stats["refused"] += 1
    known = ask(healing)
    w.stop()
    assert ask(healing) == known
    stats["restart"] = 1
    w.stop()
    return dict(stats=dict(stats), trace=trace.hexdigest())


if __name__ == "__main__":
    if not __debug__:
        raise ValueError("assertions disabled")
    out = Path(sys.argv[1])
    (out / "observed.json").write_bytes(canonical(run(out)))
