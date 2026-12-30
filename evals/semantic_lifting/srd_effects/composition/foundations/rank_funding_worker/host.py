"""Use the frozen Buddy pipe. Requests supply coordinates, never scaled effect values."""

from collections import Counter
from hashlib import sha256
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from apps.live_control_server.services import attack_worker as worker


def canonical(x):
    return json.dumps(
        x, separators=(",", ":"), sort_keys=True, ensure_ascii=False
    ).encode()


def context(rows):
    return dict(ranks=rows, total=sum(v for _, v in rows))


def ask(q):
    return worker.ask({"capability" if "facts" in q else "funding": q})


invalid = {"status": "invalid"}
heal = "fighter_second_wind_uses"
dash = "orc_adrenaline_rush"
mark = "ranger_favored_enemy"
rage = "rage_uses"
speak = "gnome_forest"


def execute(stats, pool, base, choice, level, n):
    q = dict(base, choice=choice)
    if pool == heal:
        q.update(hp=5, maximum=100, face=7)
        for face in range(1, 11):
            assert ask(dict(q, face=face, maximum=8))["gain"] == min(3, level + face)
            stats["bounded"] += 1
    elif pool == dash:
        q["facts"] = dict(movement=dict(speed=30, used=0, extra=0), temporary=0)
        for selection, want in (("keep_old", 9), ("take_new", n)):
            assert (
                ask(dict(q, facts=dict(q["facts"], temporary=9, replace=selection)))[
                    "result"
                ]["temporary"]
                == want
            )
    elif pool == mark:
        q["facts"] = dict(
            caster="a",
            target="b",
            cast="cast",
            visible=True,
            distance=30,
            actors={
                k: dict(
                    actor=dict(scope="character", prone=False),
                    state=dict(
                        target=k,
                        hp=8,
                        maximum=8,
                        temporary=0,
                        defenses=[],
                        adjustments=[],
                    ),
                )
                for k in "ab"
            },
        )
    elif pool == rage:
        q["clear"] = True
    got = ask(q)
    assert got.get("changes") == {pool: n - 1}, (pool, level, got)
    if pool == heal:
        assert got["gain"] == 7 + level
    if pool == dash:
        assert got["result"]["temporary"] == n
    if pool == mark:
        assert got["effective_level"] == 1
    assert ask(dict(q, balances={pool: 0})) == invalid
    assert ask(dict(q, balances={pool: None})) == invalid
    assert ask(dict(q, balances={pool: n + 1})) == invalid
    stats["depleted"] += 1
    for rest in ("finish_long_rest", "finish_short_rest"):
        short = rest == "finish_short_rest"
        result = ask(dict(base, occurrence=rest, balances={pool: 0}))
        if short and pool in (mark, speak):
            assert result == invalid
            continue
        partial = short and pool in (heal, rage)
        assert result["changes"] == {pool: 1 if partial else n}
        missing = ask(dict(base, occurrence=rest, balances={pool: None}))
        assert missing == (invalid if partial else result)
        stats["recovered"] += 1
    stats["controls" if pool in (heal, dash) else "transfer"] += 1


def run(out):
    stats = Counter()
    data = json.loads(Path(os.environ["RFPROFILE"]).read_bytes())
    funding = data["program"]["ports"]["funding"]
    sources = funding["quantities"]["bindings"]
    inputs = []
    for k, v in data["predicates"].items():
        q = dict(sources=[k], balances={a: 1 for a in v["accounts"]})
        inputs.append((q, context([[v.get("job", "Fighter").lower(), 1]]), ask(q)))
    worker.stop()
    worker.BUNDLE = out / "bundle"
    manifest = worker.BUNDLE / "binding.json"
    assert (
        sha256(manifest.read_bytes()).hexdigest()
        == "11588529ca2c037db5d64da8b8a92f0da01ad51856d42bbfb3e5a5d1a81b8f63"
    )
    pins = json.loads(manifest.read_bytes())
    shutil.copyfile(os.environ["RFPROFILE"], worker.BUNDLE / "funding.json")
    pins["pins"]["funding"] = sha256(
        (worker.BUNDLE / "funding.json").read_bytes()
    ).hexdigest()
    manifest.write_bytes(canonical(pins))
    assert (
        sha256(manifest.read_bytes()).hexdigest()
        == "5f5f8517f3a99541a3e0bb1773ab76b4ffecb2a1fafb4f97928a92044b7b2c0f"
    )
    for q, ctx, old in inputs:
        got = ask(dict(q, rank_context=ctx))
        assert (
            "offers" in old and got.pop("quantities", None) is not None and old == got
        )
        stats["prior"] += 1

    trace = sha256()
    for kind, rows in json.loads((out / "ranks.json").read_bytes()):
        rank = context(rows)
        jobs = dict(rows)
        keys = [
            k
            for k, v in sources.items()
            if data["predicates"][v["source"]].get("job", "").lower() in {"", *jobs}
        ]
        q = dict(
            sources=[sources[k]["source"] for k in keys],
            balances={k: None for k in keys},
            rank_context=rank,
        )
        got = ask(q)
        values = {k: [d["capacity"], d["amount"]] for k, d in got["quantities"].items()}
        assert set(values) == set(keys)
        trace.update(canonical([kind, rows, values]))
        stats[kind] += 1
        if kind == "single":
            for pool, (n, _) in values.items():
                if pool in (dash, speak) and "fighter" not in jobs:
                    continue
                (choice,) = [
                    k for k, r in funding["choices"].items() if r["pool"] == pool
                ]
                base = dict(
                    sources=[sources[pool]["source"]],
                    balances={pool: n},
                    rank_context=rank,
                )
                execute(stats, pool, base, choice, rank["total"], n)
    sample = dict(sources=[sources[heal]["source"]], balances={heal: 1})
    rank = context([["fighter", 2], ["wizard", 5]])
    for bad in [
        None,
        False,
        {},
        dict(rank, bonus=3),
        dict(rank, total=4),
        context([["fighter", 0]]),
        context([["fighter", 1], ["fighter", 1]]),
        context([["wizard", 7]]),
    ]:
        assert ask(dict(sample, rank_context=bad)) == invalid, bad
        stats["rejected"] += 1
    for bad in [
        sample,
        dict(sample, rank_context=rank, capacity=7),
        dict(sample, rank_context=rank, sources=["unknown"]),
        dict(sample, rank_context=rank, balances={heal: 1, "slot:1": 1}),
    ]:
        assert ask(bad) == invalid
        stats["rejected"] += 1
    test = dict(sample, rank_context=rank)
    original = ask(test)
    assert original["quantities"][heal]["amount"] == 2
    worker.stop()
    invalid_bundle = out / "previous/bundle"
    shutil.copyfile(os.environ["RFPROFILE"], invalid_bundle / "funding.json")
    bad = subprocess.run(
        [os.environ["BUDDY_ATTACK_WORKER"], str(invalid_bundle), "--stdio"],
        capture_output=True,
        input=b"",
        timeout=20,
    )
    assert bad.returncode and b"binding release mismatch" in bad.stderr
    stats["rejected"] += 1
    shutil.copyfile(manifest, invalid_bundle / "binding.json")
    bad = subprocess.run(
        [os.environ["BUDDY_ATTACK_WORKER"], str(invalid_bundle), "--stdio"],
        capture_output=True,
        input=b"",
        timeout=20,
    )
    assert (
        bad.returncode
        and b"binding release mismatch" not in bad.stderr
        and b"Error" in bad.stderr
    )
    stats["rejected"] += 1
    # The right funding program and rank hash alone do not admit a bundle.
    shutil.copyfile(
        worker.BUNDLE / "progression.json", out / "empty" / "progression.json"
    )
    shutil.copyfile(worker.BUNDLE / "funding.json", out / "empty" / "funding.json")
    (out / "empty" / "binding.json").rename(out / "unused-binding.json")
    bad = subprocess.run(
        [os.environ["BUDDY_ATTACK_WORKER"], str(out / "empty"), "--stdio"],
        capture_output=True,
        input=b"",
        timeout=20,
    )
    assert bad.returncode and b"Error" in bad.stderr
    stats["rejected"] += 1
    assert ask(test) == original
    worker.stop()
    stats["restart"] = 1
    return dict(stats=dict(stats), trace=trace.hexdigest())


if __name__ == "__main__":
    if not __debug__:
        raise ValueError("assertions disabled")
    out = Path(sys.argv[1])
    (out / "observed.json").write_bytes(canonical(run(out)))
