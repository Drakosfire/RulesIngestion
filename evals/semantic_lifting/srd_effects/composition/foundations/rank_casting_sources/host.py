"""Measure class eligibility independently of existing cast permissions."""

from collections import Counter, defaultdict
from hashlib import sha256
import os
import json
import runpy
import sys
from pathlib import Path

prior = runpy.run_path(
    str(Path(__file__).resolve().parent.parent / "rank_casting_worker/host.py")
)
query, canonical, worker = (prior[k] for k in ("query", "canonical", "worker"))


def read(key):
    return json.loads((worker.BUNDLE / (key + ".json")).read_bytes())


def run(out):
    legacy = prior["run"](out)
    worker.stop()
    worker.BUNDLE = (
        Path(os.environ["COHOST"]) / "apps/live_control_server/services/attack_bundle"
    )
    saves = read("saves")
    rows = (
        read("catalog")["rows"]
        + sum((saves[k] for k in ("rows", "recovery", "temporary", "timed")), [])
        + read("roll_grants")["rows"]
    )
    actions = {r["action"]: r for r in rows}
    terms = read("progression")["ports"]["progression"]["selection"]
    axes = read("ranked_offsets")["ports"]["ranked_offsets"]["inputs"]
    labels = terms["labels"]
    assert len(rows) == len(actions) == 45 and axes.keys() == terms["sources"].keys()
    assert all(labels[k] == r["name"] for k, r in actions.items())
    perm = read("permissions")["actions"]
    binding = read("binding")["classes"]
    assert (perm.keys() | binding.keys()) <= actions.keys()
    counts = Counter(actions=len(actions), owners=len(axes))
    direct = {}
    separate = Counter()
    for k, r in actions.items():
        for kind, grants in (
            ("original", r["grants"]),
            ("additional", perm.get(k, [])),
            ("limited", binding.get(k, [])),
        ):
            for grant in grants:
                owner = grant.get("caster")
                if not owner or grant["source"] != owner.title():
                    separate[k] += 1
                    counts["separate"] += 1
                    continue
                assert (k, owner) not in direct and grant["ability"].lower() == axes[
                    owner
                ]
                direct[k, owner] = kind, grant

    by_action = defaultdict(lambda: defaultdict(Counter))
    menu_trace = sha256()
    trace = sha256()
    controls = ["sorcerer", "wizard"]
    for owner in controls + sorted(axes.keys() - set(controls)):
        counts["transfer"] += owner not in controls
        for rank in range(1, 21):
            ranks = [[owner, rank]]
            menu = query(ranks, selection=True)
            group = menu["sources"][owner]
            score = query(ranks, offsets={axes[owner]: 14})[owner]
            assert score["axis"] == axes[owner] and score["values"]
            counts["ranks"] += 1
            for k in sorted(labels):
                status = menu["otherwise"]
                if k in group["options"]:
                    label, _, status = group["options"][k]
                    assert label == labels[k]
                menu_trace.update(
                    canonical(
                        [
                            owner,
                            rank,
                            k,
                            group["cantrips"],
                            group["prepared"],
                            group["ceiling"],
                            status,
                        ]
                    )
                )
                counts["held"] += status in (
                    "missing_row",
                    "conflicting_classification",
                )
                if k not in actions:
                    continue
                counts["pairs"] += 1
                kind, grant = direct.get((k, owner), ("none", {}))
                request = dict(
                    action=k,
                    caster=owner,
                    source=owner.title(),
                    ability=axes[owner][:3],
                    classes={owner: rank},
                    level=rank,
                )
                # The original single-class branch in combat_cast.bind reads its row
                # before asking permission. Only the fallback is a worker call.
                if kind == "original":
                    present = True
                else:
                    answer = worker.ask(dict(permission=request))
                    present = answer["status"] == "qualified"
                    assert present == (
                        bool(grant) and grant.get("rank", rank) == rank
                    ), (k, owner, rank, answer)
                    if present:
                        assert answer["grant"] == grant
                    elif answer["status"] != "hold":
                        raise AssertionError(answer)
                qualified = status in ("ordinary", "collection", "cantrip")
                counts["book"] += status == "collection"
                counts["qualified"] += qualified
                if qualified:
                    key = "existing" if present else "missing"
                    counts[key] += 1
                    by_action[k][owner][key] += 1
                else:
                    counts[status] += 1
                    if present:
                        counts["beyond"] += 1
                        by_action[k][owner]["beyond"] += 1
                trace.update(canonical([k, owner, rank, status, score, kind, present]))
                if present and kind != "original":
                    for field, value in (
                        ("ability", "?"),
                        ("source", "?"),
                        ("level", rank + 1),
                    ):
                        invalid = worker.ask(dict(permission=request | {field: value}))
                        assert invalid["status"] == "hold"
                        counts["refused"] += 1
    worker.stop()
    return dict(
        legacy=legacy,
        stats=counts,
        menu=menu_trace.hexdigest(),
        trace=trace.hexdigest(),
        by_action=by_action,
        separate=separate,
    )


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("enable assertions")
    out = Path(sys.argv[1])
    (out / "observed.json").write_bytes(canonical(run(out)))
