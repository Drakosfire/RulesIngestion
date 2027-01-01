"""Pinned Buddy readers on synthetic assertions. No server or database."""

import json
import sys
from pathlib import Path
from types import SimpleNamespace as Row
from uuid import UUID
from fastapi import HTTPException
from application_state.player_sheets import Scope
from tests.test_player_inventory import assertion
from apps.live_control_server.services import combat_inventory
from apps.live_control_server.services.action_economy import ranks_for
from apps.live_control_server.services.player_inventory import (
    references,
    projection as inv,
    service,
)


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def read(source, label):
    scope = Scope(world_id="world-" + source, native_world_id="native-" + source)
    first = Row(pc_id="actor", digest="first", revision=1, sheet=Row(inventory=label))
    other = Row(pc_id="next", digest="second", revision=1, sheet=Row(inventory=label))
    rows = [
        assertion(a, a, "classification", "player_character") for a in ("actor", "next")
    ]
    for k in ("x", "y"):
        rows.extend(
            [
                assertion(k, k, "classification", "item"),
                assertion("name-" + k, k, "name", label),
                assertion("take-" + k, "actor", "carries", k, 5, "a"),
            ]
        )
    rows.append(assertion("pass", "next", "carries", "x", 9, "a"))

    def readers(at, reviews=(), s=first, evidence=rows):
        items = inv.project(evidence, s.pc_id, "a", at, s, reviews)
        references.project(items, scope, 3, s)
        p = Row(campaign="a", session=at, relation="end", prior=None)
        placed = combat_inventory.items_at(evidence, s.pc_id, p, (reviews, []), s)
        references.project(placed, scope, 3, s)

        def index(items):
            d = {r["key"]: r for r in items}
            check(len(d) == len(items), "collapsed copies")
            return d

        a, b = index(items), index(placed)
        for key, row in a.items():
            check(
                row.get("reference") == b[key].get("reference"), "reader disagreement"
            )
        return a, b

    before = readers(6)[0]
    key = "graph:x"
    twin = "graph:y"
    choice = references.choices()[source]

    def review(item, i=1, s=first, at=6, count=1, evidence=choice["evidence"]):
        c = service.Correction(
            pc_id=s.pc_id,
            native_world_id=scope.native_world_id,
            binding_version=3,
            revision=s.revision,
            campaign="a",
            graph_revision="r",
            expected=i - 1,
            operation_id=UUID(int=i),
            key=item["key"],
            reference=dict(source=source, evidence=evidence),
            observation=dict(
                quantity=count, state="carried", session=at, note="Synthetic review"
            ),
        )
        check(c.observation.binding is None, "action permission")
        return dict(
            version=i,
            basis=item["basis"],
            sheet_revision=s.revision,
            name=item["name"],
            key=item["key"],
            observation=c.observation.model_dump(mode="json"),
            **references.record(c, item, s),
        )

    saved = [review(before[key]), review(before[twin], 2)]
    latest = readers(8, saved)[1]
    ref = latest[key]["reference"]
    check(
        ref == choice | dict(source=source, instance=ref["instance"])
        and ref == readers(8, saved, evidence=rows[::-1])[0][key]["reference"],
        "reference drift",
    )
    check(ref["instance"] != latest[twin]["reference"]["instance"], "twins")
    issues = []

    def reject(why, item, code=422, **kwargs):
        try:
            review(item, **kwargs)
        except HTTPException as e:
            check(e.status_code == code, why)
            issues.append(why)
        else:
            raise ValueError(why)

    reject("bad citation", before[key], 409, evidence="0" * 64)
    reject("stack", before[key], count=2)
    reject(
        "sheet",
        next(
            i
            for i in inv.project(rows, "actor", "a", None, first, [])
            if i["source"] == "sheet"
        ),
    )
    for when, why in [(None, "undated"), (5, "contested")]:
        conflict = rows + [assertion("conflict", "next", "carries", "x", when, "a")]
        reject(why, readers(6, evidence=conflict)[0][key])

    def absent(why, item):
        check("reference" not in item, why)
        issues.append(why)

    absent("unreviewed", before[key])
    absent("before review", readers(5, saved)[0][key])
    absent("handoff", readers(9, saved)[1][key])
    for attr, val in dict(revision=2, digest="changed").items():
        absent(attr, readers(8, saved, Row(**(vars(first) | {attr: val})))[0][key])
    changed = saved[0] | dict(reference=saved[0]["reference"] | dict(evidence="0" * 64))
    absent("stale citation", readers(8, [changed])[1][key])
    p = Row(campaign="a", session=9, relation="session", prior=None)
    crossing = combat_inventory.items_at(rows, "actor", p, (saved, []), first)
    references.project(crossing, scope, 3, first)
    absent("uncertain", next(r for r in crossing if r["key"] == key))
    received = readers(9, s=other)[0][key]
    absent("new holder", received)
    after = readers(10, [review(received, s=other, at=10)], other)[1][key]
    check(after["reference"] == ref, "changed physical identity")
    return dict(ref=ref, twin=latest[twin]["reference"]["instance"], refused=issues)


if __name__ == "__main__":
    data = json.loads(Path(sys.argv[1]).read_text())
    profiles = {
        name: ranks_for(dict(classes=name + " 1", level=1)) for name in data["classes"]
    }
    check(
        not ranks_for(dict(classes=data["classes"][0] + " 1", level=2)),
        "level mismatch",
    )
    result = {k: read(k, v) for k, v in data["names"].items()}
    Path(sys.argv[2]).write_text(
        json.dumps(dict(items=result, profiles=profiles), sort_keys=True)
    )
