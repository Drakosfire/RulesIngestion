"""Compare the installed Rust reader with the earlier selection and schedule probes."""

from collections import Counter
from hashlib import sha256
from pathlib import Path
import os
import runpy
import shutil
import subprocess
import sys

root = Path(__file__).resolve().parent.parent
earlier = runpy.run_path(str(root / "rank_membership/host.py"))
worker, canonical, query, read = (
    earlier[k] for k in ("worker", "canonical", "query", "read")
)
cases = runpy.run_path(str(root / "rank_pools/inputs.py"))["cases"]


def run(out):
    live = Path("apps/live_control_server/services/attack_bundle")
    worker.BUNDLE = out / "installed" / live
    shutil.copytree(Path(os.environ["PAHOST"]) / live, worker.BUNDLE)
    sample = [["warlock", 1]]
    invalid = {"status": "invalid"}
    assert query(sample, accounts={}) == invalid
    worker.stop()
    program = Path(os.environ["PAPROGRAM"]).read_bytes()
    path = worker.BUNDLE / "ranked_accounts.json"
    path.write_bytes(program + b" ")
    bad = subprocess.run(
        [os.environ["BUDDY_ATTACK_WORKER"], str(worker.BUNDLE), "--stdio"],
        input=b"",
        capture_output=True,
        timeout=20,
    )
    assert bad.returncode and b"account bundle mismatch" in bad.stderr, bad.stderr
    path.write_bytes(program)
    # Run the earlier comparison on this installed release, in this child only.
    os.environ["COHOST"] = str(out / "installed")
    legacy = earlier["run"](out)
    assert worker.BUNDLE == path.parent
    counts = Counter(refused=2)
    for changes in [
        dict(accounts={"capacity": 3}),
        dict(accounts={"owner": "other"}),
        dict(accounts={"occurrence": ""}),
        dict(accounts=True),
        dict(accounts={}, pools=True),
        dict(accounts={}, total=4),
    ]:
        assert (
            worker.ask({"rank_lookup": {"ranks": sample, "total": 1, **changes}})
            == invalid
        )
        counts["refused"] += 1
    tracks = sorted(read("progression")["ports"]["progression"]["tracks"])
    affected = Counter()
    offsets = read("ranked_offsets")["ports"]["ranked_offsets"]["inputs"]
    saves = read("saves")
    installed = (
        read("catalog")["rows"]
        + read("roll_grants")["rows"]
        + sum((saves[k] for k in ("rows", "recovery", "temporary", "timed")), [])
    )
    assert {r["action"] for r in installed} == legacy["legacy"]["by_action"].keys()
    trace = sha256()
    old = sha256()
    for kind, rows in cases(tracks):
        before = query(rows, pools=True)
        old.update(canonical([rows, before]))
        counts["ranks" if kind == "singles" else kind] += 1
        result = query(rows, accounts={})
        assert result.keys() == before["independent"].keys()
        for owner, terms in result.items():
            assert terms.pop("restored") is None
            assert [terms["tier"], terms["capacity"]] == before["independent"][owner]
            if kind == "singles":
                for row in installed:
                    if "slots" not in row:
                        continue
                    key = row["action"]
                    choice = earlier["observe"](rows, owner, key, {offsets[owner]: 14})
                    if choice["status"] == "qualified":
                        assert choice["option"] == key and choice["source"] == owner
                        assert choice["pools"]["independent"][owner] == [
                            terms["tier"],
                            terms["capacity"],
                        ]
                        assert (
                            0 < choice["tier"] <= terms["tier"]
                            and terms["tier"] in row["slots"]
                        )
                        affected[key] += 1
            counts["independent"] += 1
            counts["coexisting"] += bool(before["shared"])
            for event in ["finish_short_rest", "finish_long_rest", "unrelated"]:
                after = query(rows[::-1], accounts={"occurrence": event})[owner]
                expected = None if event == "unrelated" else terms["capacity"]
                assert after == dict(terms, restored=expected)
                counts["unrelated" if expected is None else "restores"] += 1
        trace.update(canonical([rows, result]))
    worker.stop()
    return dict(
        stats=counts,
        by_action=affected,
        trace=trace.hexdigest(),
        capacity=old.hexdigest(),
        legacy=legacy,
    )


if __name__ == "__main__":
    out = Path(sys.argv[1])
    (out / "observed.json").write_bytes(canonical(run(out)))
