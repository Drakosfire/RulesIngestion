"""Drive the Buddy projection and comparison with synthetic, dated observations."""

import json
import sys
from pathlib import Path
from types import SimpleNamespace as Row
from uuid import UUID

from fastapi import HTTPException
from application_state.player_sheets import Scope
from tests.test_player_inventory import assertion
from apps.live_control_server.services import attack_worker, combat_inventory
from apps.live_control_server.services.player_inventory import (
    active_items,
    projection,
    references,
    service,
)


def check(value, message):
    if not value:
        raise ValueError(message)


scope = Scope(world_id="world", native_world_id="native")


def sheet(n, branch=False):
    fields = Row(
        classes="Rogue " + str(n),
        level=n,
        inventory="",
        extraction="manual",
        subclasses={"rogue": "thief"} if branch else {},
    )
    return Row(
        pc_id="actor",
        digest="sheet-" + str(n) + str(branch),
        revision=n,
        operation_id=UUID(int=n * 2 + int(branch)),
        sheet=fields,
    )


def pair(keys, saved):
    rows = [
        assertion("pc", "actor", "classification", "player_character"),
        assertion("next", "next", "classification", "player_character"),
    ]
    sources = {}
    for i, k in enumerate(keys):
        item = "copy" + str(i)
        sources["graph:" + item] = k
        rows.extend(
            [
                assertion(item, item, "classification", "item"),
                assertion("label" + item, item, "name", "Same label"),
                assertion("take" + item, "actor", "carries", item, 5, "a"),
            ]
        )
    rows.append(assertion("give", "next", "carries", "copy0", 9, "a"))
    items = projection.project(rows, "actor", "a", 6, saved, [])
    reviews = []
    for i, row in enumerate(items, 1):
        k = sources[row["key"]]
        c = service.Correction(
            pc_id=saved.pc_id,
            native_world_id=scope.native_world_id,
            binding_version=3,
            revision=saved.revision,
            campaign="a",
            graph_revision="r",
            expected=i - 1,
            operation_id=UUID(int=i),
            key=row["key"],
            reference=dict(source=k, evidence=references.choices()[k]["evidence"]),
            observation=dict(
                quantity=1, state="carried", session=6, note="Synthetic review"
            ),
        )
        reviews.append(
            dict(
                version=i,
                basis=row["basis"],
                sheet_revision=saved.revision,
                name=row["name"],
                key=row["key"],
                observation=c.observation.model_dump(mode="json"),
                **references.record(c, row, saved),
            )
        )

    def read(at, placed):
        if placed:
            p = Row(campaign="a", session=at, relation="end", prior=None)
            result = combat_inventory.items_at(rows, "actor", p, (reviews, []), saved)
        else:
            result = projection.project(rows, "actor", "a", at, saved, reviews)
        references.project(result, scope, 3, saved)
        return sorted(result, key=lambda i: i["key"])

    a, b = read(8, False), read(8, True)
    refs = [item["reference"] for item in a]
    check(
        refs == [item["reference"] for item in b]
        and len({x["instance"] for x in refs}) == len(keys),
        "reader disagreement",
    )
    after = read(9, True)
    check("reference" not in after[0], "transfer")
    return a, b, after


def test(source, required):
    if source not in required:
        base = sheet(1)
        for items in pair([source], base)[:2]:
            check(
                not active_items.compare(
                    scope, 3, None, base, items, campaign="a", session=8, position="r"
                ),
                "unspecified",
            )
        return {"omitted": True}
    a, b, c, d = sorted(set(required) - {source})[:4]
    keys = [source, source, a, a, b, c, d]
    result = {}
    for profile, saved in [
        ("base", sheet(1)),
        ("extra", sheet(13, True)),
        ("pending", sheet(13)),
    ]:
        players, combat, after = pair(keys, saved)
        for idx, items in enumerate((players, combat)):
            args = dict(
                scope=scope,
                version=3,
                principal=None,
                saved=saved,
                items=items,
                campaign="a",
                session=8,
                position=["placed", "fight", 8] if idx else ["through", "r", 7],
            )
            view = active_items.compare(**args)["active_view"]
            ids = [r["reference"]["instance"] for r in items]

            def request(selected, complete=True):
                return active_items.Observation(
                    view=view,
                    instance=ids[0],
                    active=[ids[i] for i in selected],
                    complete=complete,
                )

            def compare(label, expected, selected, complete=True):
                answer = active_items.compare(
                    **args, observation=request(selected, complete)
                )
                check(
                    answer["decision"] == expected
                    and answer["occupied"] == len(selected)
                    and answer["complete"] == complete,
                    (source, label, answer),
                )
                if idx:
                    check(answer == result[label], "placement parity")
                result[label] = answer

            if profile != "base":
                compare(
                    profile, "available" if profile == "extra" else "unknown", [2, 4, 5]
                )
                if profile == "extra":
                    compare("extra_full", "total_limit", [2, 4, 5, 6])
                    compare("extra_copy", "copy_limit", [1])
                continue
            compare("absent", "unknown", [], False)
            compare("explicit_empty", "available", [])
            compare("active", "already_active", [0])
            compare("repeated", "copy_limit", [1])
            compare("full", "total_limit", [2, 4, 5])
            compare("distinct", "available", [2, 4])
            compare("conflict", "unknown", [2, 3])
            compare("unknowns", "unknown", [2], False)
            stale = 0
            for opts, selection in [
                (dict(version=4), []),
                (dict(campaign="b"), []),
                (dict(session=9), []),
                (dict(position="new"), []),
                (dict(items=after), []),
                (dict(saved=sheet(13)), []),
                (dict(saved=Row(**(vars(saved) | dict(pc_id="second")))), []),
                ({}, [1, 1]),
            ]:
                try:
                    active_items.compare(
                        **(args | opts), observation=request(selection)
                    )
                except HTTPException as err:
                    check(err.status_code == 409, "wrong refusal")
                    stale += 1
                else:
                    raise ValueError("accepted stale declaration")
            result["stale"] = stale
    return result


if __name__ == "__main__":
    data = json.loads(Path(sys.argv[1]).read_text())
    attack_worker.BUNDLE = Path(data["bundle"])
    try:
        answers = {key: test(key, data["required"]) for key in data["keys"]}
        Path(sys.argv[2]).write_text(json.dumps(answers, sort_keys=True))
    finally:
        attack_worker.stop()
