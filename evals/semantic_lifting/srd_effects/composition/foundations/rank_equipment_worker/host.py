"""Independent equipment grants. Exercise the frozen transport, including invalid transitions."""

from collections import Counter
from hashlib import sha256
from itertools import product
from pathlib import Path
import json
import os
import runpy
import sys
import subprocess

prior = runpy.run_path(
    str(
        Path(__file__).resolve().parent.parent
        / "rank_alternative_change_worker/host.py"
    )
)
query, canonical, invalid, worker = (
    prior[k] for k in ("query", "canonical", "invalid", "worker")
)
menus = [
    (
        "cleric",
        "cleric_divine_order",
        "cleric_protector",
        "cleric_thaumaturge",
        "Protector",
    ),
    ("druid", "druid_primal_order", "druid_warden", "druid_magician", "Warden"),
]


def run(out):
    legacy = prior["run"](out)
    worker.stop()
    worker.BUNDLE = out / "bundle"

    def ask(rows, **kw):
        return query(rows, equipment_training={"picks": [], "branches": [], **kw})

    one = [["fighter", 1]]
    assert ask(one) == invalid
    worker.stop()
    path = worker.BUNDLE / "equipment_training.json"
    raw = Path(os.environ["GTPROGRAM"]).read_bytes()
    path.write_bytes(raw + b" ")
    failed = subprocess.run(
        [os.environ["BUDDY_ATTACK_WORKER"], str(worker.BUNDLE), "--stdio"],
        input=b"",
        capture_output=True,
        timeout=20,
    )
    assert (
        failed.returncode and b"equipment training bundle mismatch" in failed.stderr
    ), failed.stderr
    path.write_bytes(raw)
    stats = Counter(refused=2)
    trace = sha256()
    printed = {
        (k, role): items
        for k, role, items in json.loads((out / "oracle.json").read_bytes())
    }
    tracks = sorted(k for k, role in printed if role == "initial")

    def check(rows, first=None, selected=None):
        selected = selected or {}
        picks = [[k, [v]] for k, v in selected.items() if v]
        result = ask(rows, **({"first": first} if first else {}), picks=picks)
        initial = rows[0][0] if len(rows) == 1 else first
        grants = {}
        pending = []
        for key, _ in rows:
            if initial:
                role = "initial" if key == initial else "joining"
                source = key + (
                    "_multiclass"
                    if role == "joining"
                    else "_traits"
                    if key == "wizard"
                    else "_core"
                )
                grants[source] = printed[key, role]
            for track, group, positive, _, label in menus:
                if key != track:
                    continue
                if not selected.get(group):
                    pending.append(group)
                elif selected[group] == positive:
                    grants[positive] = printed[label, "choice"]
        contributors = {}
        for source in sorted(grants):
            for item in grants[source]:
                contributors.setdefault(item, []).append(source)
        want = dict(
            first=initial,
            active=sorted(grants),
            pending=sorted(pending),
            contributors=contributors,
        )
        assert result == want, (rows, first, picks, result, want)
        stats["overlaps"] += sum(len(v) > 1 for v in contributors.values())
        trace.update(canonical([rows, first, picks, result]))

    check(one)
    check(
        [["cleric", 1], ["fighter", 1]],
        "fighter",
        {"cleric_divine_order": "cleric_protector"},
    )
    for key in tracks:
        for rank in range(1, 21):
            check([[key, rank]])
            stats["single"] += 1
            for other in tracks:
                if other == key:
                    continue
                for n in range(1, 21 - rank):
                    check([[other, n], [key, rank]], key)
                    stats["pairs"] += 1
    for a in range(1, 20):
        for b in range(1, 21 - a):
            rows = [["cleric", a], ["druid", b]]
            for values in product(*[[None, pos, alt] for _, _, pos, alt, _ in menus]):
                selected = {m[1]: v for m, v in zip(menus, values, strict=True)}
                for first in ["cleric", "druid", None]:
                    check(rows, first, selected)
                    stats["options" if first else "unresolved"] += 1
    pick = ["cleric_divine_order", ["cleric_protector"]]
    for rows, kwargs in [
        (one, dict(first="rogue")),
        (one, dict(first="")),
        (one, dict(picks=[pick])),
        (one * 2, {}),
        ([["fighter", 21]], {}),
        ([["fighter", 0]], {}),
        (one, dict(branches=[["fighter", "hunter"]])),
        (one, dict(extra=True)),
        (rows, dict(first="fighter")),
        (rows, dict(picks=[pick, pick])),
        (rows, dict(picks=[["cleric_divine_order", ["druid_warden"]]])),
        (rows, dict(picks=[["druid_primal_order", []]])),
    ]:
        assert ask(rows, **kwargs) == invalid, (rows, kwargs)
        stats["refused"] += 1
    worker.stop()
    check(one)
    worker.stop()
    return dict(legacy=legacy, trace=trace.hexdigest(), stats=dict(stats))


if __name__ == "__main__":
    if not __debug__:
        raise ValueError("enable assertions")
    out = Path(sys.argv[1])
    (out / "observed.json").write_bytes(canonical(run(out)))
