"""Synthetic authorized projections. No stored World, request server or real actors."""

from itertools import combinations
import json
import os
from pathlib import Path
import sys
from fastapi import HTTPException

sys.path.insert(0, str(Path(os.environ["R"]) / os.environ["IVF"]))
from host import active_items, attack_worker, check, pair, scope, sheet


def exercise(keys, terms):
    saved = sheet(1)
    saved.sheet.ac = 12
    a, b, after = pair(keys, saved)
    projections = []
    for position, rows in enumerate((a, b)):
        args = dict(
            scope=scope,
            version=3,
            principal=None,
            saved=saved,
            items=rows,
            campaign="a",
            session=8,
            position=["placed", "fight", 8] if position else ["players", "r", 1],
        )
        view = active_items.compare(**args)
        if not set(keys) <= terms.keys():
            check(
                not active_items.item_benefits.options(
                    [
                        dict(
                            instance=i["reference"]["instance"],
                            source=i["reference"]["source"],
                        )
                        for i in rows
                    ]
                ),
                "unexpected grant",
            )
            if view:
                token = rows[0]["reference"]["instance"]
                request = active_items.Observation(
                    view=view["active_view"],
                    instance=token,
                    active=[token],
                    complete=True,
                )
                answer = active_items.compare(**args, observation=request)
                check("benefit_options" not in answer, "unreviewed offer")
            projections.append(dict(withheld=True))
            continue
        refs = {r["reference"]["instance"]: r["reference"]["source"] for r in rows}
        ids = sorted(refs)
        base = dict(
            view=view["active_view"], instance=ids[0], active=ids, complete=True
        )

        def send(body, **change):
            return active_items.compare(
                **(args | change),
                observation=active_items.Observation.model_validate(body),
            )

        offer = send(base)["benefit_options"]
        obs = {i: terms[k]["requirements"] for i, k in refs.items()}
        props = {
            p: [i for i in ids if p in terms[refs[i]]["add"]]
            for p in {p for k in keys for p in terms[k]["add"]}
        }
        check(
            offer.keys() == refs.keys()
            and all(set(offer[i]["observations"]) == obs[i].keys() for i in ids),
            "questions",
        )
        empty = {p: [] for p in props}

        def test(observed, included, **change):
            return send(
                dict(base, benefits=dict(observed=observed, included=included)),
                **change,
            )["benefits"]

        result = test(obs, empty)
        check(
            test({}, empty)["properties"]
            == {p: dict(decision="held", reason="observation") for p in props},
            "missing use",
        )
        check(
            test(obs, {})["properties"]
            == {p: dict(decision="held", reason="basis") for p in props},
            "missing basis",
        )
        covered = test(obs, props)
        for prop, instances in props.items():
            original = 12 if prop == "armor_class" else 0
            additions = {i: terms[refs[i]]["add"][prop] for i in instances}
            row = result["properties"][prop]
            check(
                row["value"] == original + sum(additions.values())
                and row["sources"] == additions,
                "amount",
            )
            check(covered["properties"][prop]["value"] == original, "included")
        for delta in (dict(items=after), dict(position="changed")):
            try:
                test(obs, empty, **delta)
            except HTTPException as exc:
                check(exc.status_code == 409, "wrong hold")
            else:
                raise ValueError("stale view")
        projections.append(result)
    check(projections[0] == projections[1], "readers diverge")
    return projections[0]


def run(payload):
    terms = payload["modifiers"]
    rows = {k: exercise([k], terms) for k in payload["keys"]}
    if payload.get("overlap"):
        for n in [2, 3]:
            for keys in combinations(sorted(terms), n):
                rows["+".join(keys)] = exercise(list(keys), terms)
    return rows


if __name__ == "__main__":
    try:
        result = run(json.loads(Path(sys.argv[1]).read_text()))
        Path(sys.argv[2]).write_text(json.dumps(result, sort_keys=True))
    finally:
        attack_worker.stop()
