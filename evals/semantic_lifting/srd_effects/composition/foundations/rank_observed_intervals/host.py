"""Exercise the actual worker requests built for reviewed synthetic inventory."""

import json
import sys
from pathlib import Path
from unittest.mock import patch

from fastapi import HTTPException

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "rank_active_items"))
from host import active_items, attack_worker, check, pair, scope, sheet


def decision_cases(snapshot, other):
    actor = snapshot["actor"]
    instance = snapshot["instance"]
    active = bool(snapshot["active"])
    rest = dict(
        id="session-8-focus",
        clock="short_rest",
        actor=actor,
        focus=[instance],
        start_points=1,
        minutes=60,
        contact=True,
        qualifying_activity=True,
        interruptions=[],
        used_for_inspection=False,
    )

    def case(intent, **change):
        return (
            dict(
                snapshot=snapshot,
                intent=intent,
                dead=False,
                blocked=False,
                replacements=[],
                separation=dict(min_feet=100, continuous_minutes=1440),
                rest=None if intent == "observe" else rest,
            )
            | change
        )

    if not active:
        yield "start", case("begin")
        for k, v in dict(
            used_for_inspection=True,
            minutes=59,
            contact=None,
            focus=[other],
            interruptions=["takes_damage"],
        ).items():
            yield k, case("begin", rest=rest | {k: v})
        yield "unknown_rest", case("begin", rest=None)
    else:
        yield "observe", case("observe")
        yield "release", case("release")
        yield "cursed", case("release", blocked=True)
        yield "unknown_curse", case("release", blocked=None)
        yield "unobserved", case("observe", separation=None)
        yield (
            "separation",
            case("observe", separation=dict(min_feet=101, continuous_minutes=1440)),
        )
        yield "death", case("release", dead=True, blocked=True, rest=None)
        yield (
            "replaced",
            case(
                "observe",
                replacements=[
                    dict(
                        event="another_creature_attunes",
                        actor="next",
                        instance=instance,
                    )
                ],
            ),
        )


def exercise(k, route, required):
    # Use only a class which the printed membership check can establish.
    classes = sorted(
        {s["tests"][0][2] for s in route["selectors"] if s["kind"] == "membership"}
    )
    saved = sheet(1)
    if classes:
        saved.sheet.classes = classes[0].title() + " 1"
        saved.digest += ":" + classes[0]
    readers = pair([k, k], saved)
    results = []
    for idx, items in enumerate(readers[:2]):
        args = dict(
            scope=scope,
            version=3,
            principal=None,
            saved=saved,
            items=items,
            campaign="a",
            session=8,
            position=["placed", "fight", 8] if idx else ["players", "r", 2],
        )
        view = active_items.compare(**args)
        if k not in required:
            check(not view, "unexpected activation")
            continue
        first, second = (r["reference"]["instance"] for r in items)
        answers = {}
        for ids in ([], [first]):
            observation = active_items.Observation(
                view=view["active_view"], instance=first, active=ids, complete=True
            )
            with patch.object(attack_worker, "ask", wraps=attack_worker.ask) as trace:
                cap = active_items.compare(**args, observation=observation)
            requests = [
                c.args[0]["instance_limits"]
                for c in trace.call_args_list
                if "instance_limits" in c.args[0]
            ]
            check(len(requests) == 1, "expected one capacity check")
            snapshot = requests[0]
            check(
                snapshot["source"] == k and snapshot["instance"] == first, "wrong copy"
            )
            for name, q in decision_cases(snapshot, second):
                answer = attack_worker.ask(dict(instance_lifecycle=q))
                check(
                    answer["snapshot"]["instance"] == first
                    and answer["snapshot"]["capacity"]["decision"] == cap["decision"],
                    "snapshot drift",
                )
                check(
                    answer["interval"] == (q["rest"] and q["rest"]["id"]),
                    "interval drift",
                )
                answers[name] = [answer["decision"], answer["reason"]]
            for change in (
                dict(items=readers[2], session=9),
                dict(position=["earlier"]),
            ):
                try:
                    active_items.compare(**(args | change), observation=observation)
                except HTTPException as exc:
                    check(exc.status_code == 409, "stale input")
                else:
                    raise AssertionError("reused a stale interval")
        results.append(answers)
    if not results:
        return dict(omitted=True)
    check(len(results) == 2 and results[0] == results[1], "projection drift")
    return results[0]


if __name__ == "__main__":
    data = json.loads(Path(sys.argv[1]).read_text())
    attack_worker.BUNDLE = Path(data["bundle"])
    routes = json.loads(
        (attack_worker.BUNDLE / "recipient_requirements.json").read_text()
    )["ports"]["recipient_requirements"]["routes"]
    try:
        answers = {k: exercise(k, routes[k], data["required"]) for k in data["keys"]}
        Path(sys.argv[2]).write_text(json.dumps(answers, sort_keys=True))
    finally:
        attack_worker.stop()
