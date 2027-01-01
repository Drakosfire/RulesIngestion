"""Rebuild each dated reader from the frozen handoff fixture before replay."""

import json
import sys
from pathlib import Path

from fastapi import HTTPException
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "rank_active_items"))
from host import (
    active_items,
    attack_worker,
    check,
    pair,
    scope,
    sheet,
    projection,
    references,
)


def reader(actor, items, idx):
    return dict(
        scope=scope,
        version=3,
        principal=None,
        saved=actor,
        items=items,
        campaign="a",
        session=8,
        position=["placed", "fight", 8] if idx else ["players", "r", len(items)],
    )


def submit(args, encoded):
    observed = active_items.Observation.model_validate_json(encoded)
    return active_items.compare(**args, observation=observed)


def rejected(args, encoded):
    try:
        submit(args, encoded)
    except HTTPException as exc:
        check(exc.status_code == 409, "wrong hold")
    else:
        raise ValueError("reused stale decision")


def project(k, route, data):
    selectors = route["selectors"]
    classes = sorted({s["tests"][0][2] for s in selectors if s["kind"] == "membership"})
    others = [s["provider"] for s in selectors if s["kind"] == "active_bond"]
    owner = classes[0] if classes else "rogue"
    level = 1
    if any(s["kind"] == "spell_source" for s in selectors):
        owner, level = data["grant"]

    def rebuild():
        saved = sheet(level)
        saved.sheet.classes = owner.title() + " " + str(level)
        saved.digest += ":" + owner
        with patch.object(projection, "project", wraps=projection.project) as reads:
            a, b, after = pair([k, *others], saved)
        (obs,) = [c.args for c in reads.call_args_list if c.args[3] == 8]
        rows, pc, campaign, _, actor, reviews = obs
        later = projection.project(rows, pc, campaign, 9, actor, reviews)
        references.project(later, scope, 3, actor)
        later.sort(key=lambda i: i["key"])
        check("reference" not in later[0], "players handoff")
        return saved, (a, b, later, after)

    saved, views = rebuild()
    results = []
    for idx, items in enumerate(views[:2]):
        args = reader(saved, items, idx)
        view = active_items.compare(**args)
        if k not in data["required"]:
            check(not view, "unexpected comparison")
            results.append({"omitted": True})
            continue
        key = items[0]["reference"]["instance"]
        ids = [i["reference"]["instance"] for i in items[1:]]
        envelope = dict(
            view=view["active_view"], instance=key, active=ids, complete=True
        )
        rest = dict(
            start_points=1,
            minutes=60,
            qualifying_activity=True,
            contact=True,
            used_for_inspection=False,
            interruptions=[],
        )
        begin = dict(intent="begin", dead=False, no_replacement=True, rest=rest)
        release = dict(
            intent="release",
            dead=False,
            no_replacement=True,
            blocked=False,
            separation=dict(min_feet=100, continuous_minutes=1440),
            rest=rest,
        )
        opened = envelope | dict(check=begin)
        closed = envelope | dict(check=release, active=ids + [key])
        sample = {}
        for label, body, want in [
            ("start", opened, "begin"),
            ("release", closed, "end"),
            ("incomplete", opened | dict(complete=False), "unknown"),
            (
                "corrected",
                opened | dict(check=begin | dict(rest=rest | dict(minutes=59))),
                "blocked",
            ),
            ("blocked", closed | dict(check=release | dict(blocked=True)), "blocked"),
        ]:
            encoded = json.dumps(body, sort_keys=True)
            result = submit(args, encoded)
            check(result["check"]["outcome"] == want, (k, label, result))
            check(result == submit(args, encoded), "repeat drift")
            actor, again = rebuild()
            fresh = reader(actor, again[idx], idx)
            check(result == submit(fresh, encoded), "reload drift")
            sample[label] = result["check"]
            if label == "start":
                check(
                    bool(result.get("witness")) == (k in data["witnesses"]),
                    "earned source",
                )
                rejected(fresh | dict(session=9), encoded)
                rejected(fresh | dict(position=["other"]), encoded)
                rejected(fresh | dict(version=4), encoded)
                rejected(
                    fresh
                    | dict(
                        items=again[1 - idx],
                        position=reader(actor, again[1 - idx], 1 - idx)["position"],
                    ),
                    encoded,
                )
                actor.revision += 1
                rejected(fresh, encoded)
                actor.revision -= 1
                rejected(fresh | dict(items=again[2 + idx], session=9), encoded)
                check(
                    not any(
                        r.get("reference", {}).get("instance") == key
                        for r in again[2 + idx]
                    ),
                    "old custody",
                )
        results.append(sample)
    check(results[0] == results[1], "reader disagreement")
    return results[0]


if __name__ == "__main__":
    data = json.loads(Path(sys.argv[1]).read_bytes())
    routes = json.loads(
        (attack_worker.BUNDLE / "recipient_requirements.json").read_bytes()
    )["ports"]["recipient_requirements"]["routes"]
    try:
        results = {k: project(k, routes[k], data) for k in data["keys"]}
        Path(sys.argv[2]).write_text(json.dumps(results, sort_keys=True))
    finally:
        attack_worker.stop()
