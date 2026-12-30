"""Join ordered native life histories to the consequence port by prefix digest."""

import subprocess
from semantic_lifting.reviewed import canonical, digest, require
import json

PINS = {
    "life": "e761ba62fed0fe6c4c55a2401961c09f5e2504bc14f504de61e70a3d28e184fe",
    "subscriptions": "3ccb73767b18ce3e4db4f6af70acc15fb08f23d201f36342c6d30dbc7060746d",
    "allocation": "86747d3afdfb08ea03eca6a9c473544d73ef3b9ddcd6573db328e0fb2fd13a13",
}


def life(bundle, out):
    cmd = ["life-replay"]
    for k, pin in PINS.items():
        path = bundle / (k + ".json")
        require(digest(path.read_bytes()) == pin, k)
        cmd.append(str(path))
    fixtures = []
    traces = []
    path = out / "prefix.json"

    def run(line, *events, hp=12, temp=0, defenses=(), changes=(), **actor):
        history = dict(
            actor=dict(scope="character", **actor),
            state=dict(
                target="b",
                hp=hp,
                maximum=22,
                temporary=temp,
                defenses=[
                    dict(source=str(i), kind=k, damage_type=t)
                    for i, (k, t) in enumerate(defenses)
                ],
                adjustments=changes,
            ),
            events=[],
        )
        previous = digest(canonical(history))
        steps = []
        prompt = None
        for i, (event, want) in enumerate(events, 1):
            if "save" in event:
                event["save"]["id"] = prompt["id"]
            history["events"].append(dict(tick=i, event=event))
            raw = canonical(history)
            path.write_bytes(raw)
            answer = json.loads(subprocess.check_output([*cmd, "--history", str(path)]))
            require(answer["hold"] is None, "unresolved ambiguity")
            prompt = answer["prompt"]
            current = digest(raw)
            a = answer["actor"]
            facts = dict(
                policy=answer["policy"],
                actor=history["state"]["target"],
                subject="b",
                previous=previous,
                required=previous,
                current=current,
                pending=bool(prompt),
                dropped=answer["trace"][-1]["drop_held"],
                **{
                    k: a[k]
                    for k in (
                        "hp",
                        "maximum",
                        "temporary",
                        "dead",
                        "stable",
                        "successes",
                        "failures",
                        "incapacitated",
                        "prone",
                    )
                },
            )
            steps.append(
                dict(
                    key="vitals",
                    facts=facts,
                    expected=dict(
                        actor="b",
                        policy="fc6134bb68518b64c4748c817650c0c0d8cdf6045deb33fc75037de8bf949678",
                        current=current,
                        maximum=22,
                        **want,
                    ),
                    patch=dict(
                        hp="hp", max_hp="maximum", temp_hp="temporary", defeated="dead"
                    ),
                    effects=dict(Unconscious="out", Prone="prone"),
                )
            )
            if i > 1:
                steps[-1]["resume"] = dict(previous="current", subject="actor")
            previous = current
        fixtures.append(dict(clauses=[line], **steps[0], then=steps[1:]))
        traces.append(dict(history=history, answer=answer))

    def hit(n, critical=False, **want):
        return dict(
            damage=dict(kind="fire", incoming=n, choices=dict(critical=critical))
        ), want

    def start(owner="b", pending=True):
        return dict(start=dict(owner=owner)), dict(pending=pending)

    def test(face, **want):
        return dict(save=dict(natural=face, total=face)), dict(pending=False, **want)

    def aid(n, **want):
        return dict(
            medicine=dict(action="Help", ability="Wisdom", skill="Medicine", total=n)
        ), want

    run(19, hit(10, hp=7, temporary=0), temp=5)
    run(
        19,
        hit(10, hp=8, temporary=0),
        temp=4,
        defenses=[("resistance", "fire"), ("vulnerability", "fire")],
        changes=[dict(add=-1)],
    )
    run(19, hit(10, hp=12, temporary=4), temp=4, defenses=[("immunity", "fire")])
    run(
        19,
        hit(7, hp=9),
        defenses=[("resistance", "fire"), ("resistance", "fire"), ("immunity", "cold")],
    )
    run(
        19,
        (dict(temporary=dict(offer=2, take=False)), dict(temporary=5)),
        (dict(temporary=dict(offer=3, take=True)), dict(temporary=3)),
        hit(2, hp=12, temporary=1),
        temp=5,
    )
    run(20, hit(34, hp=0, dead=True))
    run(
        20,
        hit(33, hp=0, out=True, prone=True, dropped=True, dead=False),
        start("a", False),
        start(),
        test(1, failures=2),
        start(),
        test(9, failures=3, dead=True),
    )
    run(
        20,
        hit(12, hp=0, out=True),
        start(),
        test(20, hp=1, out=False, prone=True, successes=0, failures=0),
    )
    run(
        20,
        start(),
        test(10, successes=1),
        start(),
        test(14, successes=2),
        start(),
        test(19, stable=True, successes=0),
        start(pending=False),
        hp=0,
    )
    run(20, hit(1, failures=1), hit(2, critical=True, failures=3, dead=True), hp=0)
    run(
        21,
        aid(9, stable=False),
        aid(10, stable=True, failures=0),
        (dict(recovery=dict(hours=4)), dict(stable=True)),
        (dict(elapse=dict(hours=3)), dict(hp=0)),
        (dict(elapse=dict(hours=1)), dict(hp=1, out=False)),
        hp=0,
        failures=2,
    )
    run(
        21,
        hit(1, stable=False, failures=1),
        start(),
        test(11, successes=1),
        (
            dict(healing=dict(amount=30)),
            dict(hp=22, successes=0, failures=0, out=False),
        ),
        hp=0,
        stable=True,
    )
    run(
        21,
        (dict(healing=dict(amount=1)), dict(hp=1, failures=0, out=True, prone=True)),
        hp=0,
        other_unconscious=["sleep"],
        failures=1,
    )
    for change in (dict(previous="wrong"), dict(policy="stale"), dict(actor="other")):
        fixtures.append(
            dict(
                clauses=[19],
                key="vitals",
                facts={**fixtures[0]["facts"], **change},
                expected=None,
            )
        )
    path.unlink()
    (out / "life.json").write_bytes(canonical(traces))
    return fixtures
