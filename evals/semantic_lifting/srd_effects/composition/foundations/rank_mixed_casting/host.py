"""Compare two frozen decisions on the same observations. No live writes."""

from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
import os
import runpy
import sys

prior = runpy.run_path(
    str(Path(__file__).resolve().parent.parent / "rank_account_worker/host.py")
)
canonical, query, read, worker, cases = (
    prior[k] for k in ("canonical", "query", "read", "worker", "cases")
)
observe = prior["earlier"]["observe"]


def run(out):
    legacy = prior["run"](out)
    worker.stop()
    worker.BUNDLE = (
        Path(os.environ["MXHOST"]) / "apps/live_control_server/services/attack_bundle"
    )
    saves = read("saves")
    rows = (
        read("catalog")["rows"]
        + read("roll_grants")["rows"]
        + sum((saves[k] for k in ("rows", "recovery", "temporary", "timed")), [])
    )
    by_key = {r["action"]: r for r in rows}
    release = read("progression")["ports"]["progression"]
    axes = read("ranked_offsets")["ports"]["ranked_offsets"]["inputs"]
    scores = {k: 10 + 4 * i for i, k in enumerate(sorted(set(axes.values())))}
    assert len(by_key) == len(rows) == 45 and len(axes) == 8
    keys = sorted(by_key)
    local = {}
    for owner in sorted(axes):
        for rank in range(1, 20):
            local[owner, rank] = query([[owner, rank]], selection=True)["sources"][
                owner
            ]["options"]
    count = Counter()
    details = defaultdict(Counter)
    trace = sha256()
    for kind, ranks in cases(sorted(release["tracks"])):
        if kind != "pairs":
            continue
        count["ordered"] += 1
        total = sum(n for _, n in ranks)
        pools = query(ranks, pools=True)
        bonus = query(ranks)["bonus"]
        profiles = query(ranks, offsets=scores)
        assert bonus == 2 + (total - 1) // 4
        shared = pools["shared"] or {}
        slots = {str(i): n for i, n in enumerate(shared.get("counts", []), 1) if n}
        extra = {str(i): n for i, n in pools["independent"].values()}
        # One sheet page can express one number per tier. Reproduce
        # the legacy request with shared counts whenever available.
        printed = slots or extra
        for owner, n in ranks:
            if owner not in axes:
                continue
            menu = local[owner, n]
            for key in keys:
                d = details[key]
                label, tier, state = menu.get(key, (None, None, "outside"))
                good = state in ("ordinary", "cantrip", "collection")
                result = observe(ranks, owner, key, scores)
                count["coordinates"] += 1
                if good:
                    assert result == dict(
                        status="qualified",
                        source=owner,
                        option=key,
                        label=label,
                        tier=tier,
                        basis=state,
                        profile=profiles[owner],
                        bonus=bonus,
                        pools=pools,
                    ), (ranks, owner, key, result)
                    count["owner_checks"] += 1
                    d["qualified"] += 1
                    if tier:
                        supported = by_key[key]["slots"]
                        one = {
                            int(k)
                            for k in slots
                            if int(k) >= tier and int(k) in supported
                        }
                        two = {
                            int(k)
                            for k in extra
                            if int(k) >= tier and int(k) in supported
                        }
                        if one & two:
                            d["same_tier"] += 1
                        if one and two:
                            d["both"] += 1
                        if not one and not two:
                            d["unresolved"] += 1
                            d[
                                "held_schedule"
                                if shared.get("held")
                                else "unsupported_tier"
                            ] += 1
                        if one if owner in pools["independent"] else two:
                            d["alternative"] += 1
                else:
                    assert result == dict(status="hold", reason=state), (
                        ranks,
                        owner,
                        key,
                        state,
                        result,
                    )
                    d["blocked"] += 1
                    if state == "higher":
                        d["higher"] += 1
                if printed:
                    request = dict(
                        action=key,
                        source=owner.title(),
                        caster=owner,
                        ability=axes[owner][:3],
                        level=total,
                        classes=dict(ranks),
                        progression=dict(proficiency=bonus, slots=printed),
                    )
                    answer = worker.ask(dict(permission=request))
                    assert answer["status"] in ("qualified", "hold"), (
                        ranks,
                        key,
                        answer,
                    )
                    allowed = answer["status"] == "qualified"
                    d["legacy_allow" if allowed else "legacy_hold"] += 1
                    if good and not allowed:
                        d["permission_gap"] += 1
                    if allowed and not good:
                        d["early"] += 1
                    if (
                        dict(ranks) == {"bard": 5, "fighter": 1}
                        and owner == "bard"
                        and key == "spell_healing_word"
                    ):
                        assert allowed and good and slots == {"1": 4, "2": 3, "3": 2}
                        count["control"] += 1
                else:
                    assert shared.get("held")
                    answer = None
                    d["no_schedule"] += 1
                trace.update(canonical([ranks, owner, key, result, answer]))
    worker.stop()
    for d in details.values():
        count.update(d)
    assert count["ordered"] == 25080 and count["control"] == 2
    assert count["coordinates"] == 45 * 8 * 11 * 190 * 2
    assert count["coordinates"] == count["qualified"] + count["blocked"]
    assert (
        count["coordinates"]
        == count["legacy_allow"] + count["legacy_hold"] + count["no_schedule"]
    )
    return dict(legacy=legacy, stats=count, by_action=details, trace=trace.hexdigest())


if __name__ == "__main__":
    out = Path(sys.argv[1])
    (out / "observed.json").write_bytes(canonical(run(out)))
