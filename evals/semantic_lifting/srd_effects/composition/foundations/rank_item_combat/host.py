"""Replay the placed observations with in-memory storage and synthetic inventory."""

from itertools import combinations
import json
import os
from pathlib import Path
import sys
from fastapi import HTTPException

sys.path.insert(0, str(Path(os.environ["R"]) / os.environ["IVF"]))
from host import active_items, attack_worker, check, pair, scope, sheet


from contextlib import nullcontext
from uuid import UUID
from types import SimpleNamespace as NS
from unittest.mock import patch
from application_state.combat_encounters.types import PlayerSheetPin
from application_state.combat_encounters.placement import Placement
from apps.live_control_server.services import (
    combat_equipment as eq,
    combat_cast,
    roll_cast,
)
from tests.test_item_actions import setup
from tests.test_standard_actions import act, die


def exercise(keys, terms):
    pc = sheet(1)
    pc.sheet.ac = 14
    _, rows, after = pair(keys, pc)
    pos = ["encounter", "stock", "end"]
    view = active_items.compare(
        scope, 3, None, pc, rows, campaign="a", session=8, position=pos
    )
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
                view=view["active_view"], instance=token, active=[token], complete=True
            )
            answer = active_items.compare(
                scope,
                3,
                None,
                pc,
                rows,
                campaign="a",
                session=8,
                position=pos,
                observation=request,
            )
            check("benefit_options" not in answer, "unreviewed offer")
        return dict(withheld=True)
    refs = {r["reference"]["instance"]: r["reference"]["source"] for r in rows}
    ids = sorted(refs)
    obs = {i: terms[k]["requirements"] for i, k in refs.items()}
    props = {
        p: [i for i in ids if p in terms[refs[i]]["add"]]
        for p in {p for k in keys for p in terms[k]["add"]}
    }
    delta = {
        p: sum(terms[refs[i]]["add"][p] for i in copies) for p, copies in props.items()
    }
    empty = {p: [] for p in props}
    saved = setup()[0]
    saved = saved.model_copy(
        update=dict(
            placement=Placement(
                native_world_id=scope.native_world_id,
                binding_version=3,
                graph_revision="r",
                campaign="a",
                session=8,
                relation="end",
                timeline="timeline",
            )
        )
    )
    saved.draft.entities[0].player_sheet = PlayerSheetPin(
        pc_id=pc.pc_id,
        native_world_id=scope.native_world_id,
        revision=1,
        operation_id=pc.operation_id,
        initiative_bonus=1,
    )

    def load(*a, **kw):
        return type(saved).model_validate_json(saved.model_dump_json(by_alias=True))

    def cas(conn, *, draft, expected_revision, **kw):
        nonlocal saved
        check(expected_revision == saved.revision, "revision")
        saved = type(saved).model_validate(
            saved.model_dump(mode="json", by_alias=True)
            | dict(draft=draft, revision=expected_revision + 1)
        )
        return load()

    def read(*a, inspect_equipment):
        return inspect_equipment(pc, rows, ([], []), pos)

    conn = NS(execute=lambda *_: NS(fetchone=lambda: (1,)))

    def apply(kind, n, included=None):
        req = eq.Change(
            revision=saved.revision,
            actor="a",
            equipment=kind,
            operation=UUID(int=n),
            observation=None
            if included is None
            else dict(
                view=view["active_view"],
                instance=ids[0],
                active=ids,
                complete=True,
                benefits=dict(observed=obs, included=included),
            ),
        )

        def send():
            return eq.handle(scope, 3, None, saved.encounter_id, req, lambda: None)

        result = send()
        check(
            result == send()
            and result["record"] == load().model_dump(mode="json", by_alias=True),
            "retry",
        )

    def quote():
        return eq.Contributions(scope, 3, "synthetic", load(), conn)

    def consume(values):
        gear = quote()
        s = load()
        ac = roll_cast.target_armor(s, s.draft.entities[0], gear)
        check(
            s.draft.entities[0].ac == 14 and ac == 14 + values.get("armor_class", 0),
            "armor",
        )
        hidden = act(
            s, "conceal", equipment=gear, roll=die(13), cover="total", unseen=True
        )
        check(
            hidden.draft.effects.active[0].standard.value
            == 15 + values.get("ability_check", 0),
            "check",
        )
        s.draft.active_turn_entity_id = "b"
        for passed in (False, True):
            rolled = 13 - values.get("saving_throw", 0) - int(not passed)
            result = act(
                s,
                "seize",
                "b",
                "a",
                equipment=gear,
                free_hand=True,
                ability="strength",
                size_delta=0,
                distance=5,
                roll=die(rolled),
            )
            check(
                bool(result.draft.effects and result.draft.effects.active) != passed,
                "save",
            )
        gear.before_save(conn)

    with (
        patch.object(eq, "checked_unit_of_work", lambda: nullcontext(conn)),
        patch.object(combat_cast, "_standard", load),
        patch.object(eq.inventory, "read", read),
        patch.object(eq.ledger.repo, "get_encounter", load),
        patch.object(eq.ledger.repo, "cas_replace_draft", cas),
        patch.multiple(
            eq.db,
            lock_players=lambda *_: None,
            require_uncontested=lambda *_: None,
            history=lambda *a, **kw: [],
        ),
    ):
        apply("apply", 1, empty)
        consume(delta)
        apply("apply", 2, props)
        consume({})
        apply("undo", 2)
        consume(delta)
        apply("clear", 3)
        consume({})
        apply("undo", 3)
        consume(delta)
        rows = after
        try:
            quote()("a", "saving_throw")
        except (HTTPException, eq.Conflict) as exc:
            if isinstance(exc, HTTPException):
                check(exc.status_code == 409, "wrong hold")
        else:
            raise ValueError("stale accepted")
        apply("clear", 4)
        consume({})
    return dict(
        saved=True,
        retried=True,
        reopened=True,
        cleared=True,
        undone=True,
        stale=True,
        included=True,
        armor="armor_class" in props,
        saves="saving_throw" in props,
        checks="ability_check" in props,
        delta=delta,
    )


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
