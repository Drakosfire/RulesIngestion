"""Exercise the pinned selector port through the installed JSON-lines worker."""

from collections import Counter
from pathlib import Path
import json
import os
import shutil
import subprocess
import sys
import gate
from semantic_lifting.gold_space import read_gold
from semantic_lifting.reviewed import digest, canonical, require
from semantic_lifting.rank_qualification import compile_qualification
from semantic_lifting.rank_payments import compile_payments
from ..graph_composition.study import check_programs
from ..rank_qualification.study import expected

here = Path(__file__).resolve().parent
prior = here.parent / "rank_qualification"


def freeze():
    d = Path(os.environ["QWD"])
    e = Path(os.environ["E"])
    b = Path(os.environ["QWB"])
    r = Path(os.environ["R"])
    f = r / os.environ["AQR"]
    paths = dict(
        gold=d / "projection.gold",
        program=d / "program.json",
        overlay=f / "overlay.py",
        compiler=r / "semantic_lifting/rank_qualification.py",
        expectations=f / "study.py",
        catalog=os.environ["QWCI"],
        prior=f.parent / "graph_composition/summary.json",
        payment=os.environ["ATCTRL"],
        operators=e / "src/operations.rs",
    )
    for name in "life attacks allocation interactions selectors subscriptions progression".split():
        paths[name] = b / (name + ".json")
    pins = {k: gate.digest(p) for k, p in paths.items()}
    pins["baseline_tree"] = digest(
        subprocess.check_output(
            ["git", "rev-parse", os.environ["QWBASE"] + "^{tree}"], cwd=e
        )
    )
    return pins


def observed(role, values=(), complete=True):
    return dict(role=role, values=list(values), complete=complete)


def request(k, facts):
    return dict(recipient_requirements=dict(actor="actor", source=k, facts=facts))


def replay(binary, bundle, requests):
    p = subprocess.run(
        [binary, bundle, "--stdio"],
        input=b"".join(canonical(q) + b"\n" for q in requests),
        stdout=subprocess.PIPE,
        check=True,
        timeout=60,
    )
    replies = [json.loads(line) for line in p.stdout.splitlines()]
    require(len(replies) == len(requests), "missing replies")
    return replies


def trials(options, classes):
    if not options:
        return
    roles = sorted({r for r, _ in options})
    empty = [observed(r) for r in roles]
    yield [], "unknown", set(), roles
    yield empty, "excluded", set(), []
    for role in roles:
        others = [row for row in empty if row["role"] != role]
        yield others + [observed(role, ["other"], False)], "unknown", set(), [role]
        for value in sorted(
            classes
            if role in ("membership", "scoped_tag")
            else {v for r, v in options if r == role} | {"item"}
        ):
            matched = {(role, value)} & options
            yield (
                others + [observed(role, [value])],
                "applies" if matched else "excluded",
                matched,
                [],
            )
    for role, value in sorted(options):
        yield [observed(role, [value], False)], "applies", {(role, value)}, []
    full = [
        observed(role, sorted(v for r, v in options if r == role)) for role in roles
    ]
    yield full, "applies", options, []
    yield list(reversed(full)), "applies", options, []


def evaluate(keys, routes, oracle, classes, binary, bundle):
    cases = []
    for k in keys:
        choices = oracle.get(k, set())
        route = routes[k]
        if choices:
            require(route["state"] == "restricted", "lost qualifier")
            for obs, decision, matches, missing in trials(choices, classes):
                cases.append((request(k, obs), decision, matches, missing))
        else:
            decision = {
                "no_header_requirement": "unspecified",
                "required": "unrestricted",
            }[route["state"]]
            cases.append((request(k, []), decision, set(), []))
    answers = replay(binary, bundle, [q for q, *_ in cases])
    counts = Counter()
    for (query, decision, matches, missing), answer in zip(cases, answers):
        k = query["recipient_requirements"]["source"]
        policy = routes[k]
        witnesses = [
            dict(
                role=s["kind"],
                value=s["tests"][0][2],
                rule=s["rule"],
                provider=s["provider"],
            )
            for s in policy["selectors"]
            if (s["kind"], s["tests"][0][2]) in matches
        ]
        require(
            len(matches) == len(witnesses)
            and answer
            == dict(
                actor="actor",
                source=k,
                evidence=policy["evidence"],
                decision=decision,
                matches=witnesses,
                missing=missing,
            ),
            f"selector disagreement {query} {answer}",
        )
        counts[decision] += 1
        counts["competing"] += int(len(matches) > 1)
    return counts, digest(canonical(answers))


def run(out):
    pins = freeze()

    def construct():
        out.mkdir()
        d = Path(os.environ["QWD"])
        e = Path(os.environ["E"])
        baseline = gate.load(prior / "summary.json")
        g, u = read_gold((d / "projection.gold").read_bytes(), baseline["graph"])
        program = compile_qualification(g, u)
        require(
            digest(canonical(program)) == pins["program"] == baseline["program"]
            and digest(canonical(compile_payments(g, u))) == pins["payment"],
            "control terms",
        )
        preserved, _ = check_programs(
            g, u, gate.load(here.parent / "graph_composition/summary.json")["programs"]
        )
        routes = program["ports"]["recipient_requirements"]["routes"]
        identities = {
            (w["family"], w["title"]): k
            for k, node in g.nodes.items()
            if (w := node.get("definition_witness"))
        }
        family = dict(
            membership="class",
            scoped_tag="class",
            species="species",
            active_bond="magic item",
        )
        oracle = {
            k: {(r, identities[family[r], v] if r in family else v) for r, v in pairs}
            for k, pairs in expected().items()
        }
        classes = {key for (kind, _), key in identities.items() if kind == "class"}
        require(
            len(classes) == 12
            and len(oracle) == 21
            and oracle.keys()
            == {k for k, r in routes.items() if r["state"] == "restricted"},
            "oracle coverage",
        )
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
        bundle = out / "bundle"
        bundle.mkdir()
        for name in (
            "life",
            "attacks",
            "allocation",
            "interactions",
            "selectors",
            "subscriptions",
            "progression",
        ):
            p = Path(os.environ["QWB"]) / (name + ".json")
            shutil.copyfile(p, bundle / p.name)
        levels = gate.load(bundle / "progression.json")["ports"]["progression"][
            "levels"
        ]
        ranks = [dict(rank_lookup=dict(points=level["threshold"])) for level in levels]
        before = replay(binary, bundle, ranks + [request(baseline["controls"][0], [])])
        require(
            before.pop() == {"status": "invalid"}
            and len(before) == 20
            and before
            == [dict(**level, total=i, tracks={}) for i, level in enumerate(levels, 1)],
            "rank baseline",
        )
        path = bundle / "recipient_requirements.json"
        path.write_bytes(canonical(program) + b" ")
        failure = subprocess.run(
            [binary, bundle, "--stdio"], capture_output=True, input=b"", timeout=20
        )
        require(
            failure.returncode and b"recipient bundle mismatch" in failure.stderr,
            "pin bypass",
        )
        path.write_bytes(canonical(program))
        require(replay(binary, bundle, ranks) == before, "rank drift")
        controls = baseline["controls"]
        transfer = sorted(set(routes) - set(controls))
        counts, first = evaluate(controls, routes, oracle, classes, binary, bundle)
        frozen = gate.digest(binary)
        more, remaining = evaluate(transfer, routes, oracle, classes, binary, bundle)
        counts += more
        k = next(iter(sorted(oracle)))
        test = observed("membership")
        invalid = [
            request("absent", []),
            request(k, [["membership", [], True]]),
            request(k, [test, test]),
            request(k, [observed("absent")]),
            request(k, [observed("membership", ["same", "same"])]),
            request(k, [dict(role="membership", values=[])]),
            request(k, []) | ranks[0],
            request(k, [dict(test, complete=1)]),
        ]
        require(
            replay(binary, bundle, invalid) == [dict(status="invalid")] * len(invalid),
            "invalid request accepted",
        )
        stats = dict(
            headers=len(routes),
            prior=len(preserved),
            transfer=len(transfer),
            positive=counts["applies"],
            unknown=counts["unknown"],
            excluded=counts["excluded"],
            omitted=counts["unspecified"],
            unrestricted=counts["unrestricted"],
            invalid=len(invalid) + 2,
            parity=len(before),
            competing=counts["competing"],
        )
        require(
            (
                stats["headers"],
                stats["prior"],
                stats["transfer"],
                stats["omitted"],
                stats["unrestricted"],
            )
            == (258, 174, 253, 118, 119)
            and pins == freeze()
            and frozen == gate.digest(binary),
            "release drift",
        )
        readers = {
            p: gate.digest(e / p)
            for p in (
                "src/bin/attacks.rs",
                "src/lifecycle/subscriptions/life/applicability.rs",
                "src/lifecycle/subscriptions/life/applicability/recipients.rs",
            )
        }
        report = dict(
            stats=stats,
            readers=readers,
            controls=first,
            transfer=remaining,
            program=pins["program"],
            rank=digest(canonical(before)),
        )
        (out / "summary.json").write_bytes(canonical(report) + b"\n")
        return stats

    with gate.experiment(
        "h4-rank-qualification-worker",
        here / "plan.json",
        prior / "summary.json",
        dict(reader="worker"),
        pins,
        construct=construct,
    ) as receipt:
        print(receipt.stem, gate.load(receipt)["measurements"])


if __name__ == "__main__":
    run(Path(sys.argv[1]).resolve())
