"""Replay collection membership through the unmodified host and the actual worker."""

from collections import Counter
from hashlib import sha256
import json
import os
from pathlib import Path
import runpy
import subprocess
import sys
from apps.live_control_server.services import attack_worker as worker

root = Path(__file__).resolve().parent.parent
prior = runpy.run_path(str(root / "rank_fixed_worker/host.py"))
query, canonical, invalid = (prior[k] for k in ("query", "canonical", "invalid"))


def run(out):
    worker.BUNDLE = out / "bundle"
    domain = json.loads((worker.BUNDLE / "progression.json").read_bytes())["ports"][
        "progression"
    ]
    first = [["wizard", 1]]
    assert query(first, collection=dict(source="wizard", branches=[])) == invalid
    worker.stop()
    policy = worker.BUNDLE / "collections.json"
    raw = Path(os.environ["BKPROGRAM"]).read_bytes()
    policy.write_bytes(raw + b" ")
    result = subprocess.run(
        [os.environ["BUDDY_ATTACK_WORKER"], str(worker.BUNDLE), "--stdio"],
        input=b"",
        capture_output=True,
        timeout=20,
    )
    assert result.returncode and b"collection bundle mismatch" in result.stderr
    policy.write_bytes(raw)
    legacy = prior["run"](out)
    stats = Counter()
    trace = sha256()

    printed = json.loads((out / "book.json").read_bytes())

    def request(rows, selected=False, picks=()):
        branches = [["wizard", "evoker"]] if selected else []
        return query(
            rows, collection=dict(source="wizard", branches=branches, picks=picks)
        )

    def compare(rows, n, selected, picks=()):
        wanted = []
        taken = {(at, source): ids for at, source, ids in picks}
        for level, w in enumerate(printed[:n], 1):

            def put(source, ids, count, optional=False, unresolved=False):
                extra = source == "evoker_savant"
                wanted.append(
                    dict(
                        rank=level,
                        source=source,
                        owner="evoker" if extra else "wizard",
                        collection="spellbook",
                        title="Evocation Savant" if extra else "Spellcasting",
                        optional=optional,
                        unresolved=unresolved,
                        count=count,
                        eligible=ids,
                        chosen=None if unresolved else taken.get((level, source)),
                        ceiling=w["ceiling"],
                    )
                )

            put(
                "starting_book" if level == 1 else "wizard_book_growth",
                w["domain"],
                w["count"],
            )
            if selected and w["extra"]:
                put("evoker_savant", w["specialty"], w["extra"], level != 3)
                if w["unresolved"]:
                    put("evoker_savant", [], 1, True, True)
        actual = request(rows, selected, picks)
        assert actual == dict(pending=n >= 3 and not selected, windows=wanted), (
            rows,
            selected,
            str(actual)[:260],
        )
        trace.update(canonical([rows, actual]))
        return wanted

    used = set()
    observed = []
    for n in range(1, 21):
        rows = [["wizard", n]]
        compare(rows, n, False)
        if n >= 3:
            compare(rows, n, True)
            stats["selected"] += 1
        for w in compare(rows, n, n >= 3):
            if w["rank"] != n or w["unresolved"]:
                continue
            # Preserve later specialization alternatives by preferring
            # options outside that subset for the ordinary gains.
            restricted = set(printed[-4]["specialty"])
            choice = sorted(
                set(w["eligible"]) - used, key=lambda k: (k in restricted, k)
            )[: w["count"]]
            assert len(choice) == w["count"]
            used.update(choice)
            observed.append([n, w["source"], choice])
            if w["optional"]:
                compare(rows, n, True, observed[:-1] + [[n, w["source"], []]])
                stats["valid"] += 1
        compare(rows, n, n >= 3, observed)
        stats["valid"] += 1
    assert len(used) == 53
    for k in sorted(domain["tracks"].keys() - {"wizard"}):
        for total in range(2, 21):
            for n in range(1, total):
                rows = [["wizard", n], [k, total - n]]
                for order in (rows, rows[::-1]):
                    compare(order, n, n >= 3)
                    stats["mixed"] += 1
    acquire = observed[0]
    ids = acquire[-1]
    forbidden = next(
        x for x in printed[0]["domain"] if x not in printed[2]["specialty"]
    )
    later = next(x for x in printed[2]["domain"] if x not in printed[0]["domain"])

    def reject(rows, selected, picks):
        assert request(rows, selected, picks) == invalid, (rows, selected, picks)
        stats["invalid"] += 1

    for wrong in (
        "spell_flaming_sphere",
        "spell_phantasmal_force",
        "missing",
        later,
        ids[1],
        "spell_light",
    ):
        reject(first, False, [[1, "starting_book", [wrong, *ids[1:]]]])
    for bad in (
        [acquire, acquire],
        [[1, "starting_book", ids[:-1]]],
        [[1, "starting_book", ids + [printed[0]["domain"][-1]]]],
        [[2, "wizard_book_growth", ids[:2]], acquire],
        [[4, "evoker_savant", ids[:1]]],
        [[3, "evoker_savant", [forbidden, printed[2]["specialty"][0]]]],
        [[3, "evoker_savant", []]],
        [[3, "evoker_savant", printed[2]["specialty"][:3]]],
        [[5, "evoker_savant", [forbidden]]],
        [[6, "wizard_book_growth", ids[:2]]],
        [[1, "missing", ids]],
    ):
        reject([["wizard", 5]], True, bad)
    reject(first, True, [])
    reject([["wizard", 3]], False, [[3, "evoker_savant", printed[2]["specialty"][:2]]])
    reject([["cleric", 3]], False, [])
    worker.stop()
    compare(first, 1, False)
    worker.stop()
    return dict(stats=dict(stats), trace=trace.hexdigest(), legacy=legacy)


if __name__ == "__main__":
    if not __debug__:
        raise ValueError("assertions disabled")
    out = Path(sys.argv[1])
    (out / "observed.json").write_bytes(canonical(run(out)))
