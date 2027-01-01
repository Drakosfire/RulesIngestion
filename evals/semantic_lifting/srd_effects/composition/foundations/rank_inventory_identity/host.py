"""Read synthetic assertions through the pinned Buddy worktree. No database."""

import json
import sys
from pathlib import Path
from types import SimpleNamespace
from pydantic import ValidationError
from tests.test_player_inventory import assertion
from apps.live_control_server.services import combat_inventory
from apps.live_control_server.services.player_inventory import (
    projection as inv,
    capabilities as caps,
)


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def witness(row, pc, source, version, key, world, sheet):
    # Hypothetical external attestation. A quantity is never a declaration.
    return dict(
        world=world,
        key=key,
        actor=pc,
        source=source,
        single=True,
        basis=row["basis"],
        version=version,
        revision=sheet.revision,
        sheet=sheet.digest,
    )


def identify(row, pc, source, world, sheet, declaration=None):
    if (
        not declaration
        or row["source"] != "graph"
        or not row["available"]
        or row["stale"]
        or row.get("uncertain")
        or row["quantity"] != 1
        or row["state"] != "carried"
        or not row["reviews"]
        or not row["history"]
        or any(not e["session"] for e in row["history"])
        or inv.infer(row["history"], pc, row["reviews"][-1]["observation"]["session"])[
            0
        ]
        != "carried"
    ):
        return None
    review = row["reviews"][-1]
    if (
        review["observation"]["quantity"] != 1
        or review["sheet_revision"] != sheet.revision
        or declaration
        != witness(row, pc, source, review["version"], row["key"], world, sheet)
    ):
        return None
    return inv.digest([world, row["key"]])


def read(source, name):
    try:
        caps.Binding(definition=source, ready=False)
    except ValidationError as err:
        check(
            len(err.errors()) == 1 and "Unknown item definition." in str(err), str(err)
        )
    else:
        raise ValueError("unexpected installed definition")
    pc = "actor"
    other = "next"
    world = "scenario/" + source
    key = "graph:x"

    def sheet(actor, rev=1):
        return SimpleNamespace(
            pc_id=actor,
            revision=rev,
            digest=f"{actor}-{rev}",
            sheet=SimpleNamespace(
                inventory="\n".join(
                    [name, "marker", name] if rev == 1 else ["marker", name, name]
                )
            ),
        )

    first = sheet(pc)
    second = sheet(pc, 2)
    given = sheet(other)
    rows = [assertion(a, a, "classification", "player_character") for a in (pc, other)]
    for k in ("x", "y"):
        rows.extend(
            [
                assertion(k, k, "classification", "item"),
                assertion("label-" + k, k, "name", name),
                assertion("get-" + k, pc, "carries", k, 5, "a"),
            ]
        )
    rows.append(assertion("pass", other, "carries", "x", 9, "a"))

    def index(items):
        d = {r["key"]: r for r in items}
        check(len(d) == len(items), "collapsed copies")
        return d

    def players(at, review=(), s=first, evidence=rows):
        return index(inv.project(evidence, s.pc_id, "a", at, s, review))

    def combat(at, review=(), s=first, evidence=rows, relation="end"):
        p = SimpleNamespace(campaign="a", session=at, prior=None, relation=relation)
        return index(combat_inventory.items_at(evidence, s.pc_id, p, (review, []), s))

    def decision(item, session=6, count=1, version=1):
        return dict(
            key=item["key"],
            name=name,
            basis=item["basis"],
            sheet_revision=1,
            version=version,
            observation=inv.Observation(
                session=session, state="carried", quantity=count, note="fixture"
            ).model_dump(mode="json"),
        )

    before = players(6)
    reviews = [decision(before[key]), decision(before["graph:y"], version=2)]
    one = players(8, reviews)
    rr = combat(8, reviews)
    check(
        one[key]
        == rr[key]
        == combat(9, reviews, relation="start")[key]
        == players(8, reviews, evidence=rows[::-1])[key],
        "historical disagreement",
    )
    check(key not in combat(5, relation="start"), "premature custody")

    def token(row, dec=None, s=first):
        return identify(row, s.pc_id, source, world, s, dec)

    dec = witness(one[key], pc, source, 1, key, world, first)
    copy = token(rr[key], dec)
    twin = token(
        rr["graph:y"], witness(one["graph:y"], pc, source, 2, "graph:y", world, first)
    )
    check(copy and twin and copy != twin, "independent copies")
    rejects = {}

    def reject(reason, row, d=dec, s=first):
        check(token(row, d, s) is None, reason)
        rejects[reason] = 1

    reject("no declaration", one[key], None)
    for field, val in dict(
        world="elsewhere",
        actor=other,
        source="unknown",
        version=3,
        key="graph:y",
        single=False,
        basis="stale",
        revision=2,
        sheet="changed",
    ).items():
        reject("different " + field, one[key], dec | {field: val})
    reject("duplicate name", rr["graph:y"])
    reject("missing history", rr[key] | dict(history=[]))
    reject("manual", rr[key] | dict(source="gm", key="gm:x"), dec | dict(key="gm:x"))
    for reader in (players, combat):
        orig = reader(None if reader == players else 8, reviews)
        lines = {
            k for k, v in orig.items() if v["source"] == "sheet" and v["name"] == name
        }
        check(lines == {"sheet:1:1", "sheet:1:3"}, "two sheet lines")
        sr = decision(players(None)["sheet:1:1"], version=3)
        revised = reader(8, [*reviews, sr], second)
        old = revised["sheet:1:1"]
        check(old["stale"] and not old["available"] and key in revised, "retired line")
        reject("revised sheet", revised[key], dec, second)
        reject(
            "line only",
            reader(8, [sr])["sheet:1:1"],
            witness(
                players(None)["sheet:1:1"], pc, source, 3, "sheet:1:1", world, first
            ),
        )
        moved = reader(9, reviews)[key]
        check(moved["stale"] and moved["state"] == "held elsewhere", "stale owner")
        reject("old holder", moved)
        stale = reader(8, [reviews[0] | dict(basis="wrong")])[key]
        check(stale["stale"], "basis")
        reject("stale review", stale)
        stack = decision(before[key], count=2)
        debit = dict(
            key=key,
            version=2,
            basis=stack["basis"],
            observation=dict(session=7),
            stock_event=dict(units=1, origin=1),
        )
        left = reader(8, [stack, debit])[key]
        check(left["quantity"] == 1 and not left["stale"], "last unit")
        reject("stack", reader(8, [stack])[key])
        reject("debited stack", left)
        # A split is observed as a new entity and an updated count on the old one.
        split = rows + [
            assertion("z", "z", "classification", "item"),
            assertion("label-z", "z", "name", name),
            assertion("split", pc, "carries", "z", 7, "a"),
        ]
        child = players(7, evidence=split)["graph:z"]
        changes = [
            stack,
            decision(before[key], 7, version=2),
            decision(child, 7, version=3),
        ]
        separated = reader(8, changes, evidence=split)
        reject("split remainder", separated[key])
        reject("split child", separated["graph:z"])
        check(
            token(
                separated["graph:z"],
                witness(child, pc, source, 3, "graph:z", world, first),
            )
            not in (None, copy, twin),
            "separate declaration",
        )
        for when, label in [(5, "contested"), (None, "undated")]:
            conflict = rows + [assertion("also", other, "carries", "x", when, "a")]
            reviewed = reader(
                8, [decision(players(6, evidence=conflict)[key])], evidence=conflict
            )[key]
            reject(label, reviewed, witness(reviewed, pc, source, 1, key, world, first))
        after = reader(10, [decision(players(9, s=given)[key], 10)], given)[key]
        check(after["basis"] != one[key]["basis"], "recipient proof")
        reject("prior declaration", after, dec, given)
        check(
            token(after, witness(after, other, source, 1, key, world, given), given)
            == copy,
            "changed physical identity",
        )
    unknown = combat(9, reviews, relation="session")[key]
    check(unknown.get("uncertain"), "session order")
    reject("unknown order", unknown)
    return dict(copy=copy, twin=twin, held=sorted(rejects))


if __name__ == "__main__":
    names = json.loads(Path(sys.argv[1]).read_text())
    results = {k: read(k, v) for k, v in names.items()}
    installed = sorted(caps.bundle()["bindings"])
    Path(sys.argv[2]).write_text(
        json.dumps(dict(installed=installed, results=results), sort_keys=True)
    )
