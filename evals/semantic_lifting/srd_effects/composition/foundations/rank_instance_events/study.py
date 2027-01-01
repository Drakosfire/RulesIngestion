"""Compare observed instance transitions without activating benefits."""

import csv
import os
import sys
import subprocess
import shutil
from collections import Counter
from pathlib import Path
import gate
from semantic_lifting.reviewed import canonical, digest, require
from semantic_lifting.gold_space import read_gold
from semantic_lifting.rank_instance_lifecycle import compile_lifecycle
from semantic_lifting.rank_payments import compile_payments
from ..graph_composition.study import check_programs
from ..rank_qualification_worker.study import replay
from ..rank_instance_worker.study import query, definition_cases

here = Path(__file__).resolve().parent
prior = here.parent / "rank_instance_lifecycle"


def freeze():
    d = Path(os.environ["LXD"])
    e = Path(os.environ["E"])
    b = Path(os.environ["QWB"])
    r = Path(os.environ["R"])
    f = r / os.environ["LTF"]
    paths = dict(
        gold=d / "projection.gold",
        program=d / "program.json",
        capacity=Path(os.environ["LWD"]) / "program.json",
        limits=e / "src/bin/attacks/instance_limits.rs",
        recipients=Path(os.environ["QWD"]) / "program.json",
        compiler=r / "semantic_lifting/rank_instance_lifecycle.py",
        overlay=f / "overlay.py",
        prior=f.parent / "graph_composition/summary.json",
        catalog=os.environ["LTI"],
        payment=os.environ["ATCTRL"],
        reader=e / "src/lifecycle/subscriptions/life/applicability/recipients.rs",
        branches=e / "src/bin/attacks/branches.rs",
    )
    for k in "life attacks allocation interactions selectors subscriptions progression".split():
        paths[k] = b / (k + ".json")
    pins = {k: gate.digest(p) for k, p in paths.items()}
    pins["baseline_tree"] = digest(
        subprocess.check_output(
            ["git", "rev-parse", os.environ["LXBASE"] + "^{tree}"], cwd=e
        )
    )
    return pins


def event(k, routes, intent="begin", interval=None, snapshot=None, **updates):
    selectors = routes[k]["selectors"]
    facts = []
    track = "fighter"
    if selectors:
        pick = next(
            s for s in selectors if s["kind"] not in ("active_bond", "scoped_tag")
        )
        value = pick["tests"][0][2]
        facts = [dict(role=pick["kind"], values=[value], complete=True)]
        if pick["kind"] == "membership":
            track = value
    begin = intent == "begin"
    src = query(
        k,
        [] if begin else [k],
        ranks=[(track, 1)],
        facts=facts,
        instance="new" if begin else "0",
    )["instance_limits"]
    rest = dict(
        id="rest",
        clock="short_rest",
        actor="actor",
        focus=[src["instance"]],
        start_points=1,
        minutes=60,
        contact=True,
        qualifying_activity=True,
        interruptions=[],
        used_for_inspection=False,
    )
    data = dict(
        snapshot=src | (snapshot or {}),
        intent=intent,
        rest=None if intent == "observe" else rest | (interval or {}),
        dead=False,
        blocked=False,
        replacements=[],
        separation=dict(min_feet=100, continuous_minutes=1440),
    )
    return dict(instance_lifecycle=data | updates)


def cases(keys, required, routes):
    for k in keys:

        def request(*args, **kwargs):
            return event(k, routes, *args, **kwargs)

        if k not in required:
            yield request(), "unspecified", "heading"
            continue
        yield request(), "begin", "begin"
        yield request(snapshot=dict(complete=False)), "unknown", "capacity"
        yield (
            request(snapshot=dict(active=[dict(instance="other", source=k)])),
            "blocked",
            "capacity",
        )
        for update in (dict(contact=False), dict(used_for_inspection=True)):
            yield request(interval=update), "blocked", "begin"
        for update in (
            dict(minutes=59),
            dict(start_points=0),
            dict(focus=["other"]),
            dict(focus=["new", "two"]),
            dict(qualifying_activity=False),
        ):
            yield request(interval=update), "blocked", "interval"
        for trigger in ("rolls_initiative", "casts_non_cantrip", "takes_damage"):
            yield (
                request(interval=dict(interruptions=[trigger])),
                "blocked",
                "interrupt",
            )
        for field in ("contact", "used_for_inspection"):
            yield request(interval={field: None}), "unknown", "begin"
        yield request(interval=dict(interruptions=None)), "unknown", "interval"
        yield request("observe"), "retain", "terminate"
        yield request("observe", separation=None), "unknown", "terminate"
        yield (
            request("observe", separation=dict(min_feet=101, continuous_minutes=1439)),
            "retain",
            "terminate",
        )
        yield (
            request("observe", separation=dict(min_feet=101, continuous_minutes=1440)),
            "end",
            "separation",
        )
        yield request("release", dead=True, blocked=True), "end", "death"
        yield (
            request(
                "observe",
                replacements=[
                    dict(instance="0", actor="other", event="another_creature_attunes")
                ],
            ),
            "end",
            "replace",
        )
        yield request("release"), "end", "release"
        yield request("release", blocked=True), "blocked", "block"
        yield request("release", blocked=None), "unknown", "block"
        yield (
            request("release", interval=dict(interruptions=["takes_damage"])),
            "blocked",
            "interrupt",
        )
        if routes[k]["state"] == "restricted":
            empty = [
                dict(role=role, complete=True, values=[])
                for role in sorted({s["kind"] for s in routes[k]["selectors"]})
            ]
            yield request("observe", snapshot=dict(facts=empty)), "end", "prerequisite"
            yield request("observe", snapshot=dict(facts=[])), "unknown", "terminate"
            yield request(snapshot=dict(facts=empty)), "blocked", "recipient"
            yield request(snapshot=dict(facts=[])), "unknown", "recipient"


def verify(binary, bundle, keys, required, routes):
    group = list(cases(keys, required, routes))
    replies = replay(binary, bundle, [q for q, _, _ in group])
    counts = Counter()
    for (q, result, why), answer in zip(group, replies):
        obs = q["instance_lifecycle"]
        require(
            answer.get("decision") == result
            and answer.get("reason") == why
            and answer["snapshot"]["instance"] == obs["snapshot"]["instance"]
            and answer["snapshot"]["recipient"]["source"] == obs["snapshot"]["source"]
            and answer["interval"] == (obs["rest"] or {}).get("id"),
            f"response {answer} for {q}, expected {result} {why}",
        )
        counts[result] += 1
        if result == "end":
            counts["exit_" + why] += 1
    return counts, digest(canonical(replies))


def run(out):
    pins = freeze()

    def construct():
        out.mkdir()
        d = Path(os.environ["LXD"])
        e = Path(os.environ["E"])
        report = gate.load(prior / "summary.json")
        g, u = read_gold((d / "projection.gold").read_bytes(), pins["gold"])
        program = compile_lifecycle(g, u)
        require(
            digest(canonical(program)) == pins["program"] == report["program"]
            and digest(canonical(compile_payments(g, u))) == pins["payment"],
            "program drift",
        )
        preserved, _ = check_programs(
            g, u, gate.load(here.parent / "graph_composition/summary.json")["programs"]
        )
        recipients = Path(os.environ["QWD"]) / "program.json"
        routes = gate.load(recipients)["ports"]["recipient_requirements"]["routes"]
        required = {
            e["subject"]
            for e in g.edges
            if e["predicate"] == "item_requirement_evidence"
            and e["state"] != "no_header_requirement"
        }
        with open(os.environ["LTI"]) as f:
            ids = [
                r["id"] for r in csv.DictReader(f) if r["source_family"] == "magic item"
            ]
        require(
            set(ids) == routes.keys()
            and len(ids) == 258
            and required == program["ports"]["instance_lifecycle"]["bindings"].keys(),
            "catalog mismatch",
        )
        bundle = out / "bundle"
        bundle.mkdir()
        for k in "life attacks allocation interactions selectors subscriptions progression".split():
            shutil.copyfile(
                Path(os.environ["QWB"]) / (k + ".json"), bundle / (k + ".json")
            )
        shutil.copyfile(recipients, bundle / "recipient_requirements.json")
        target = out.parent / "mixed-history-engine"
        subprocess.run(
            [
                "cargo",
                "build",
                "--locked",
                "--offline",
                "--features",
                "controls",
                "--bin",
                "attacks",
                "--target-dir",
                target,
            ],
            cwd=e,
            check=True,
        )
        binary = target / "debug/attacks"
        profile = gate.load(bundle / "progression.json")["ports"]["progression"]
        prior_cases = [
            dict(rank_lookup=dict(points=level["threshold"]))
            for level in profile["levels"]
        ]
        ctrl = report["controls"]
        key = ctrl[0]
        shutil.copyfile(
            Path(os.environ["LWD"]) / "program.json", bundle / "instance_limits.json"
        )
        before = replay(binary, bundle, prior_cases + [event(key, routes)])
        require(before.pop() == {"status": "invalid"}, "implicit activation")
        path = bundle / "instance_lifecycle.json"
        path.write_bytes(canonical(program) + b" ")
        failure = subprocess.run(
            [binary, bundle, "--stdio"], capture_output=True, input=b"", timeout=20
        )
        require(
            failure.returncode and b"lifecycle bundle mismatch" in failure.stderr,
            "artifact changed",
        )
        path.write_bytes(canonical(program))
        counts, first = verify(binary, bundle, ctrl, required, routes)
        frozen = gate.digest(binary)
        rest = sorted(set(ids) - set(ctrl))
        additional, second = verify(binary, bundle, rest, required, routes)
        counts += additional
        prior_answers = gate.load(here.parent / "rank_instance_worker/summary.json")
        for label, keys in [("controls", ctrl), ("transfer", rest)]:
            _, prior_digest = definition_cases(keys, required, routes, binary, bundle)
            require(prior_digest == prior_answers[label], "capacity regression")
        require(replay(binary, bundle, prior_cases) == before, "threshold regression")
        invalid = [
            event(key, routes, interval={field: value})
            for field, value in [
                ("id", ""),
                ("actor", "other"),
                ("clock", "unknown"),
                ("interruptions", ["other"]),
                ("minutes", -1),
                ("contact", 1),
            ]
        ]
        invalid += [
            event(
                key,
                routes,
                "observe",
                replacements=[
                    dict(instance=x, actor=y, event="another_creature_attunes")
                ],
            )
            for x, y in [("0", "actor"), ("wrong", "other")]
        ]
        invalid.extend(
            [
                event(key, routes, "observe", snapshot=dict(active=[])),
                event(key, routes, wrong=True),
                event(key, routes) | {"other": {}},
                event(key, routes, "observe", rest=[]),
            ]
        )
        require(
            replay(binary, bundle, invalid) == [{"status": "invalid"}] * len(invalid),
            "malformed observation",
        )
        stats = dict(
            headers=len(ids),
            prior=len(preserved),
            bindings=len(required),
            omitted=counts["unspecified"],
            transfer=len(rest),
            begins=counts["begin"],
            releases=counts["exit_release"],
            exits=counts["end"],
            unknown=counts["unknown"],
            negative=len(invalid) + 2,
            parity=len(before),
        )
        require(
            tuple(stats.values())
            == (258, 174, 140, 118, 255, 140, 140, 581, 882, 14, 20),
            str(stats),
        )
        require(freeze() == pins and gate.digest(binary) == frozen, "reader changed")
        result = dict(
            stats=stats,
            controls=first,
            transfer=second,
            counts=counts,
            program=pins["program"],
            readers={
                k: gate.digest(e / "src/bin" / k)
                for k in ["attacks.rs", "attacks/instance_lifecycle.rs"]
            },
        )
        (out / "summary.json").write_bytes(canonical(result) + b"\n")
        return stats

    with gate.experiment(
        "h4-rank-instance-events",
        here / "plan.json",
        prior / "summary.json",
        dict(events="worker"),
        pins,
        construct=construct,
    ) as receipt:
        print(receipt.stem, gate.load(receipt)["measurements"])


if __name__ == "__main__":
    run(Path(sys.argv[1]).resolve())
