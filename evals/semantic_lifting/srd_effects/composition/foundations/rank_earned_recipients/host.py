"""Compare the real reader packet to that same packet plus an earned witness."""

import json
import sys
from pathlib import Path
from unittest.mock import patch
from fastapi import HTTPException

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "rank_active_items"))
from host import active_items, attack_worker, check, pair, scope, sheet


def grant(snapshot, expected):
    earned = attack_worker.ask(
        dict(
            rank_lookup=dict(
                ranks=snapshot["ranks"],
                total=snapshot["total"],
                fixed_choices=snapshot["branches"],
            )
        )
    )
    links = {
        (entry["source"], entry["choice"], entry["owner"], entry["rank"])
        for group in earned.values()
        for entry in group["entries"]
    }
    if expected:
        check(
            (
                expected["subject"],
                expected["object"],
                expected["owner"],
                expected["rank"],
            )
            in links,
            "grant mismatch",
        )
    return sorted(links)


def project(k, route, required, links):
    classes = sorted(
        {s["tests"][0][2] for s in route["selectors"] if s["kind"] == "membership"}
    )
    belt = [s["provider"] for s in route["selectors"] if s["kind"] == "active_bond"]
    needs = any(s["kind"] == "spell_source" for s in route["selectors"])
    answers = []
    for edge in [None] + links if needs else [None]:
        actor = sheet(edge["rank"] if edge else 1)
        track = edge["track"] if edge else (classes[0] if classes else "rogue")
        actor.sheet.classes = track.title() + " " + str(actor.sheet.level)
        if edge and edge["owner"] != track:
            actor.sheet.subclasses = {track: edge["owner"]}
        actor.digest += ":" + track + ":" + str(actor.sheet.subclasses)
        surface = []
        for idx, items in enumerate(pair([k, *belt], actor)[:2]):
            args = dict(
                scope=scope,
                version=3,
                principal=None,
                saved=actor,
                items=items,
                campaign="a",
                session=8,
                position=["placed", "fight", 8]
                if idx
                else ["players", "r", len(items)],
            )
            view = active_items.compare(**args)
            if k not in required:
                check(not view, "unexpected control")
                surface.append({"omitted": True})
                continue
            key = items[0]["reference"]["instance"]
            ids = [row["reference"]["instance"] for row in items[1:]]
            query = active_items.Observation.model_validate(
                dict(
                    view=view["active_view"],
                    instance=key,
                    active=ids,
                    complete=True,
                    check=dict(
                        intent="begin",
                        dead=False,
                        no_replacement=True,
                        rest=dict(
                            start_points=1,
                            minutes=60,
                            qualifying_activity=True,
                            contact=True,
                            used_for_inspection=False,
                            interruptions=[],
                        ),
                    ),
                )
            )
            with patch.object(attack_worker, "ask", wraps=attack_worker.ask) as trace:
                before = active_items.compare(**args, observation=query)["check"]
            packets = [
                c.args[0]["instance_lifecycle"]
                for c in trace.call_args_list
                if "instance_lifecycle" in c.args[0]
            ]
            check(len(packets) == 1, "expected one interval")
            packet = packets[0]
            snap = packet["snapshot"]
            check(snap["source"] == k and snap["instance"] == key, "focus")
            # Only add facts witnessed by the same actor and active selection.
            extra = []
            earned = grant(snap, edge)
            if earned:
                extra.append(
                    dict(role="spell_source", values=["feature"], complete=False)
                )
            observed = sorted(
                {v["source"] for v in snap["active"] if v["instance"] != key}
            )
            if observed:
                extra.append(dict(role="active_bond", values=observed, complete=False))
            enriched = snap | dict(facts=snap["facts"] + extra)
            result = attack_worker.ask(
                dict(instance_lifecycle=packet | dict(snapshot=enriched))
            )
            person = result["snapshot"]["recipient"]
            check(
                person["actor"] == snap["actor"]
                and result["snapshot"]["instance"] == key
                and result["interval"] == packet["rest"]["id"],
                "identity drift",
            )
            if belt:
                # Remove the active selection, keep the reviewed item in custody.
                none = active_items.compare(
                    **args, observation=query.model_copy(update={"active": []})
                )["check"]
                check(none["outcome"] == "unknown", "possession leaked")
            try:
                active_items.compare(**(args | dict(session=9)), observation=query)
            except HTTPException as err:
                check(err.status_code == 409, "wrong hold")
            else:
                raise ValueError("stale time")
            surface.append(
                dict(
                    before=before["outcome"],
                    after=result["decision"],
                    earned=earned,
                    matched=sorted([m["role"], m["value"]] for m in person["matches"]),
                )
            )
        check(len(surface) == 2 and surface[0] == surface[1], "reader drift")
        answers.append(surface[0])
    return answers


if __name__ == "__main__":
    data = json.loads(Path(sys.argv[1]).read_bytes())
    routes = json.loads(
        (attack_worker.BUNDLE / "recipient_requirements.json").read_bytes()
    )["ports"]["recipient_requirements"]["routes"]
    try:
        answers = {
            k: project(k, routes[k], data["required"], data["links"])
            for k in data["keys"]
        }
        Path(sys.argv[2]).write_text(json.dumps(answers, sort_keys=True))
    finally:
        attack_worker.stop()
