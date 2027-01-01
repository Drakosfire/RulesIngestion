"""Recheck membership, then send source evidence directly to the installed reader."""

from collections import Counter
from hashlib import sha256
import os
from pathlib import Path
import runpy
import shutil
import subprocess
import sys

prior = runpy.run_path(
    str(Path(__file__).resolve().parent.parent / "rank_mixed_casting/host.py")
)
worker, query, read, canonical, cases = (
    prior[k] for k in ("worker", "query", "read", "canonical", "cases")
)


def install(out):
    worker.BUNDLE = out / "exchange"
    shutil.copytree(
        Path(os.environ["MXHOST"]) / "apps/live_control_server/services/attack_bundle",
        worker.BUNDLE,
    )
    request = dict(
        source="bard",
        option="spell_bane",
        scores={"charisma": 14},
        selected=True,
        collected=False,
    )
    sample = [["bard", 1], ["warlock", 1]]
    assert query(sample, payment=request, tiers=[1]) == {"status": "invalid"}
    worker.stop()
    path = worker.BUNDLE / "ranked_payments.json"
    raw = (Path(os.environ["XPWT"]) / "program.json").read_bytes()
    path.write_bytes(raw + b" ")
    errors = 0
    for missing in (False, True):
        accounts = worker.BUNDLE / "ranked_accounts.json"
        if missing:
            path.write_bytes(raw)
            accounts.rename(accounts.with_suffix(".old"))
        bad = subprocess.run(
            [os.environ["BUDDY_ATTACK_WORKER"], str(worker.BUNDLE), "--stdio"],
            input=b"",
            capture_output=True,
            timeout=20,
        )
        assert bad.returncode and b"payment bundle mismatch" in bad.stderr, bad.stderr
        errors += 1
    accounts.with_suffix(".old").rename(accounts)
    assert query(sample, payment=request, tiers=[1])["payments"] == [
        dict(owner="warlock", tier=1, capacity=1),
        dict(owner=None, tier=1, capacity=2),
    ]
    return errors


def run(out):
    counts = Counter(wrong_program=install(out))
    saves = read("saves")
    rows = (
        read("catalog")["rows"]
        + read("roll_grants")["rows"]
        + sum((saves[k] for k in ("rows", "recovery", "temporary", "timed")), [])
    )
    actions = {r["action"]: r.get("slots", []) for r in rows}
    assert len(actions) == len(rows) == 45
    axes = read("ranked_offsets")["ports"]["ranked_offsets"]["inputs"]
    keys = sorted(read("progression")["ports"]["progression"]["tracks"])
    scores = {k: 10 + 4 * i for i, k in enumerate(sorted(set(axes.values())))}
    local = {
        (k, n): query([[k, n]], selection=True)["sources"][k]["options"]
        for k in sorted(axes)
        for n in range(1, 20)
    }
    trace = sha256()
    affected = Counter()
    same = Counter()
    denied = set()
    for kind, ranks in cases(keys):
        if kind != "pairs":
            continue
        caps = query(ranks, pools=True)
        shared = caps["shared"] or {}
        for owner, rank in ranks:
            if owner not in axes:
                continue
            for action, tiers in sorted(actions.items()):
                source = dict(
                    source=owner,
                    option=action,
                    selected=True,
                    collected=True,
                    scores=scores,
                )
                _, minimum, state = local[owner, rank].get(
                    action, (None, None, "outside")
                )
                actual = query(ranks, payment=source, tiers=tiers)
                counts["sources_checked"] += 1
                trace.update(canonical([ranks, source, tiers, actual]))
                if state not in ("ordinary", "cantrip", "collection"):
                    assert actual == dict(status="hold", reason=state), (
                        source,
                        ranks,
                        actual,
                    )
                    counts[
                        "early_refused" if state == "higher" else "other_refused"
                    ] += 1
                    continue
                if (owner, action) not in denied:
                    assert query(
                        ranks, payment=dict(source, selected=False), tiers=tiers
                    ) == dict(status="hold", reason="selection")
                    counts["unprepared_refused"] += 1
                    if state == "collection":
                        assert query(
                            ranks, payment=dict(source, collected=False), tiers=tiers
                        ) == dict(status="hold", reason="collection")
                        counts["uncollected_refused"] += 1
                    denied.add((owner, action))
                alternatives = []
                if minimum:
                    for k, (tier, n) in caps["independent"].items():
                        if tier >= minimum and tier in tiers:
                            alternatives.append(dict(owner=k, tier=tier, capacity=n))
                    for i, n in enumerate(shared.get("counts", []), 1):
                        if n and i >= minimum and i in tiers:
                            alternatives.append(dict(owner=None, tier=i, capacity=n))
                    if not alternatives:
                        assert shared.get("held") and actual == dict(
                            status="hold", reason="schedule"
                        )
                        counts["held_payments"] += 1
                        continue
                    counts["qualified_payments"] += 1
                    if len({row["owner"] for row in alternatives}) > 1:
                        affected[action] += 1
                    if len({row["tier"] for row in alternatives}) < len(alternatives):
                        same[action] += 1
                        counts["same_tier_pairs"] += 1
                else:
                    counts["free_options"] += 1
                assert (
                    actual.get("status") == "qualified"
                    and actual["payments"] == alternatives
                    and actual["source"] == owner
                    and actual["option"] == action
                    and actual["pools"] == caps
                    and actual["tier"] == minimum
                ), (ranks, source, actual, alternatives)
    worker.stop()
    return dict(stats=counts, by_action=affected, same=same, trace=trace.hexdigest())


if __name__ == "__main__":
    out = Path(sys.argv[1])
    result = run(out)
    result["prior"] = prior["run"](out)
    (out / "observed.json").write_bytes(canonical(result))
