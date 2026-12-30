"""Independent selection and change expectations. Exercise the frozen transport, including invalid transitions."""

from collections import Counter
from hashlib import sha256
from pathlib import Path
import json
import os
import runpy
import sys
import subprocess

prior = runpy.run_path(
    str(Path(__file__).resolve().parent.parent / "rank_equipment_worker/host.py")
)
query, canonical, invalid, worker = (
    prior[k] for k in ("query", "canonical", "invalid", "worker")
)


def run(out):
    legacy = prior["run"](out)
    worker.stop()
    worker.BUNDLE = out / "bundle"
    one = [["fighter", 1]]
    assert (
        query(
            one,
            ranked_selection=dict(training=dict(branches=[], picks=[]), selections=[]),
        )
        == invalid
    )
    worker.stop()
    path = worker.BUNDLE / "ranked_selection.json"
    raw = Path(os.environ["GMPROGRAM"]).read_bytes()
    path.write_bytes(raw + b" ")
    failed = subprocess.run(
        [os.environ["BUDDY_ATTACK_WORKER"], str(worker.BUNDLE), "--stdio"],
        input=b"",
        capture_output=True,
        timeout=20,
    )
    assert failed.returncode and b"ranked selection bundle mismatch" in failed.stderr, (
        failed.stderr
    )
    path.write_bytes(raw)
    sample = json.loads((out / "mastery.json").read_bytes())
    domains = sample["domains"]
    old = sample["legacy"]
    sources = {k: r["source"] for k, r in old.items()}
    defs = old["fighter"]["allowed"]
    training = {
        (k, role): set(items)
        for k, role, items in json.loads((out / "oracle.json").read_bytes())
    }
    tracks = sorted(k for k, role in training if role == "initial")
    stats = Counter(refused=2)
    trace = sha256()

    def check(rows, first=None, selections=(), picks=(), exchange=None, refused=False):
        args = dict(
            training=dict(first=first, branches=[], picks=picks), selections=selections
        )
        if exchange is not None:
            args["exchange"] = exchange
        result = query(rows, ranked_selection=args)
        trace.update(canonical([rows, args, result]))
        if refused:
            assert result == invalid, (args, result)
            stats["refused"] += 1
            return
        first = rows[0][0] if len(rows) == 1 else first
        known = set()
        if first:
            for k, _ in rows:
                known.update(training[k, "initial" if k == first else "joining"])
        for _, item in picks:
            if item == ["cleric_protector"]:
                known.update(training["Protector", "choice"])
        selected = dict(exchange["after"] if exchange else selections)
        changed = sorted(
            k for k, v in selected.items() if set(v) != set(dict(selections)[k])
        )
        groups = {}
        grants = {}
        for k, n in rows:
            if k not in domains:
                continue
            limit, changes, _, full, gate = domains[k]
            eligible = sorted(known.intersection(full)) if gate else full
            key = sources[k]
            active = sorted(selected[key]) if key in selected else None
            groups[key] = dict(
                track=k,
                limit=limit[n - 1],
                maximum=changes[n - 1],
                event="finish_long_rest",
                source="long_rest",
                eligible=eligible,
                selected=active,
            )
            if active:
                assert len(set(active)) == limit[n - 1] and set(active) <= set(eligible)
                for i in active:
                    grants.setdefault(i, dict(sources=[], definition=defs[i]))[
                        "sources"
                    ].append(key)
        for record in grants.values():
            record["sources"].sort()
            stats["overlaps"] += int(len(record["sources"]) > 1)
        want = dict(
            groups=groups,
            grants=grants,
            changed=changed,
            bonus=2 + (sum(n for _, n in rows) - 1) // 4,
        )
        assert result == want, (rows, args, result, want)
        if exchange:
            stats["changes"] += 1

    for k in ("fighter", "rogue", "barbarian", "paladin", "ranger"):
        limits, maximum, items, _, _ = domains[k]
        source = sources[k]
        assert set(old[k]["allowed"]) == set(items)
        for level, n in enumerate(limits, 1):
            rows = [[k, level]]
            stats["ranks"] += 1
            for index in range(len(items)):
                selection = (items + items)[index : index + n]
                check(rows, selections=[[source, selection]])
                stats["members"] += 1
                if level == 1:
                    actual = worker.ask(
                        dict(
                            binding=dict(
                                classes={k: 1}, proficiency=2, selected=selection
                            )
                        )
                    )
                    assert actual == dict(
                        status="qualified",
                        provider=source,
                        choices={i: defs[i] for i in selection},
                    )
                    stats["legacy"] += 1
            base = [[source, items[:n]]]
            shift = maximum[level - 1]
            updated = [[source, items[shift : shift + n]]]
            for event, after, fail in [
                ("finish_long_rest", updated, False),
                ("finish_short_rest", updated, True),
                ("finish_long_rest", base, True),
                ("finish_long_rest", [], True),
                ("finish_long_rest", [[source, items[n : 2 * n]]], shift < n),
            ]:
                check(
                    rows,
                    selections=base,
                    exchange=dict(event=event, after=after),
                    refused=fail,
                )
            for bad in [
                base * 2,
                [[source, items[: n - 1]]],
                [[source, [items[0]] * n]],
                [[source, ["unknown", *items[1:n]]]],
            ]:
                check(rows, selections=bad, refused=True)
    for key in tracks:
        for other in tracks:
            if key == other:
                continue
            for n in range(1, 20):
                for rank in range(1, 21 - n):
                    check([[other, rank], [key, n]], key)
                    stats["mixed"] += 1
    common = domains["rogue"][2][:2]
    more = sorted(set(defs) - set(domains["rogue"][2]))
    a = [sources["rogue"], common]
    b = [sources["fighter"], [*common, more[0]]]
    c = [sources["rogue"], more[:2]]
    rows = [["rogue", 1], ["fighter", 1]]
    check(rows, "rogue", [a, b])
    check(rows, "rogue", [a, b], exchange=dict(event="finish_long_rest", after=[b, c]))
    check(rows, None, [a, b], refused=True)
    check(rows, None, [b])
    for n in range(1, 20):
        rows = [["rogue", n], ["cleric", 1]]
        for first in [None, "rogue", "cleric"]:
            for pick in ["cleric_protector", "cleric_thaumaturge"]:
                picks = [["cleric_divine_order", [pick]]]
                check(rows, first, [c], picks, refused=pick != "cleric_protector")
    check(one, selections=[a], refused=True)
    check(one, first="rogue", refused=True)
    worker.stop()
    check(one)
    worker.stop()
    return dict(legacy=legacy, trace=trace.hexdigest(), stats=dict(stats))


if __name__ == "__main__":
    if not __debug__:
        raise ValueError("enable assertions")
    out = Path(sys.argv[1])
    (out / "observed.json").write_bytes(canonical(run(out)))
