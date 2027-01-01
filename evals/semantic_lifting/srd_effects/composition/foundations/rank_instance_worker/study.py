"""Observe capacity separately from qualification or permission to grant."""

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
from semantic_lifting.rank_instance_limits import compile_limits
from semantic_lifting.rank_payments import compile_payments
from ..graph_composition.study import check_programs
from ..rank_qualification_worker.study import replay, evaluate, expected

here = Path(__file__).resolve().parent
prior = here.parent / "rank_instance_limits"


def freeze():
    d = Path(os.environ["LWD"])
    e = Path(os.environ["E"])
    b = Path(os.environ["QWB"])
    r = Path(os.environ["R"])
    f = r / os.environ["LCF"]
    paths = dict(
        gold=d / "projection.gold",
        program=d / "program.json",
        recipients=Path(os.environ["QWD"]) / "program.json",
        compiler=r / "semantic_lifting/rank_instance_limits.py",
        overlay=f / "overlay.py",
        prior=f.parent / "graph_composition/summary.json",
        catalog=os.environ["LCI"],
        payment=os.environ["ATCTRL"],
        reader=e / "src/lifecycle/subscriptions/life/applicability/recipients.rs",
        branches=e / "src/bin/attacks/branches.rs",
    )
    for k in "life attacks allocation interactions selectors subscriptions progression".split():
        paths[k] = b / (k + ".json")
    pins = {k: gate.digest(p) for k, p in paths.items()}
    pins["baseline_tree"] = digest(
        subprocess.check_output(
            ["git", "rev-parse", os.environ["LWBASE"] + "^{tree}"], cwd=e
        )
    )
    return pins


def query(k, occupied=(), ranks=(("fighter", 1),), branches=(), **kwargs):
    return dict(
        instance_limits=dict(
            actor="actor",
            source=k,
            instance="new",
            active=[dict(instance=str(i), source=s) for i, s in enumerate(occupied)],
            complete=True,
            ranks=ranks,
            total=sum(v for _, v in ranks),
            branches=branches,
            facts=[],
        )
        | kwargs
    )


def definition_cases(keys, required, routes, binary, bundle):
    checks = []
    for k in keys:
        if k not in required:
            checks.append((query(k), "unspecified"))
            continue
        fillers = sorted(required - {k})[:4]
        for n in range(5):
            checks.append(
                (query(k, fillers[:n]), "available" if n < 3 else "total_limit")
            )
        checks.extend(
            [
                (query(k, [k]), "copy_limit"),
                (query(k, [k], instance="0"), "already_active"),
                (query(k, complete=False), "unknown"),
                (query(k, [k], complete=False), "copy_limit"),
            ]
        )
    answers = replay(binary, bundle, [q for q, _ in checks])
    counts = Counter()
    for (q, decision), answer in zip(checks, answers):
        request = q["instance_limits"]
        k = request["source"]
        cap = answer["capacity"]
        require(
            answer["instance"] == request["instance"] and cap["decision"] == decision,
            "capacity mismatch",
        )
        pol = routes[k]
        require(
            answer["recipient"]["decision"]
            == {
                "restricted": "unknown",
                "required": "unrestricted",
                "no_header_requirement": "unspecified",
            }[pol["state"]]
            and answer["recipient"]["evidence"] == pol["evidence"],
            "eligibility changed",
        )
        if k in required:
            require(
                cap["total"] == 3
                and cap["per_definition"] == 1
                and cap["via"] is None
                and cap["occupied"] == len(request["active"])
                and cap["copies"] == sum(x["source"] == k for x in request["active"]),
                "wrong accounting",
            )
        counts[decision] += 1
    return counts, digest(canonical(answers))


def rank_cases(tracks, key, others, binary, bundle):
    cases = []
    for t in sorted(tracks):
        for u in sorted(set(tracks) - {t}):
            for a in range(1, 20):
                for b in range(1, 21 - a):
                    ranks = [(t, a), (u, b)]
                    local = dict(ranks).get("rogue", 0)
                    selected = [("rogue", "thief")] if local >= 3 else []
                    cases.append((query(key, others[:3], ranks, selected), local >= 13))
    require(len(cases) == 25080, "mixed population")
    hashes = []
    for start in range(0, len(cases), 500):
        batch = cases[start : start + 500]
        answers = replay(binary, bundle, [q for q, _ in batch])
        hashes.append(digest(canonical(answers)))
        for (_, earned), answer in zip(batch, answers):
            cap = answer["capacity"]
            require(
                cap["via"] == ("thief_attunement" if earned else None)
                and cap["total"] == (4 if earned else 3)
                and cap["decision"] == ("available" if earned else "total_limit"),
                "local rank substitution",
            )
    unresolved = [query(key, others[:3], [("rogue", rank)]) for rank in range(13, 21)]
    for r in replay(binary, bundle, unresolved):
        require(
            r["capacity"]["decision"] == "unknown" and r["capacity"]["total"] is None,
            "pending selection",
        )
    full = query(key, others[:4], [("rogue", 13)], [("rogue", "thief")])
    duplicate = query(key, [key], [("rogue", 13)], [("rogue", "thief")])
    require(
        [r["capacity"]["decision"] for r in replay(binary, bundle, [full, duplicate])]
        == ["total_limit", "copy_limit"],
        "override displaced independent limits",
    )
    extra = []
    for q, raised in cases:
        if raised:
            facts = q["instance_limits"]
            extra.append(query(key, [key], facts["ranks"], facts["branches"]))
    copies = replay(binary, bundle, extra)
    require(
        len(copies) == 616
        and all(
            r["capacity"]["decision"] == "copy_limit" and r["capacity"]["total"] == 4
            for r in copies
        ),
        "copy exception leaked",
    )
    singles = [
        (
            query(
                key,
                others[:3],
                [(t, n)],
                [("rogue", "thief")] if t == "rogue" and n >= 3 else [],
            ),
            t == "rogue" and n >= 13,
        )
        for t in sorted(tracks)
        for n in range(1, 21)
    ]
    answers = replay(binary, bundle, [q for q, _ in singles])
    require(
        len(answers) == 240
        and all(
            r["capacity"]["total"] == (4 if earned else 3)
            and r["capacity"]["decision"] == ("available" if earned else "total_limit")
            for r, (_, earned) in zip(answers, singles)
        ),
        "single track",
    )
    return (
        len(cases),
        len(copies),
        len(unresolved),
        digest(canonical([hashes, copies, answers])),
    )


def run(out):
    pins = freeze()

    def construct():
        out.mkdir()
        d = Path(os.environ["LWD"])
        e = Path(os.environ["E"])
        report = gate.load(prior / "summary.json")
        g, u = read_gold((d / "projection.gold").read_bytes(), pins["gold"])
        program = compile_limits(g, u)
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
        with open(os.environ["LCI"]) as f:
            ids = [
                r["id"] for r in csv.DictReader(f) if r["source_family"] == "magic item"
            ]
        require(
            set(ids) == routes.keys()
            and len(ids) == 258
            and required == program["ports"]["instance_limits"]["bindings"].keys(),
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
        others = sorted(required - {key})
        before = replay(binary, bundle, prior_cases + [query(key)])
        require(before.pop() == {"status": "invalid"}, "implicit port")
        path = bundle / "instance_limits.json"
        path.write_bytes(canonical(program) + b" ")
        failure = subprocess.run(
            [binary, bundle, "--stdio"], capture_output=True, input=b"", timeout=20
        )
        require(
            failure.returncode and b"capacity bundle mismatch" in failure.stderr,
            "accepted drift",
        )
        path.write_bytes(canonical(program))
        counts, first = definition_cases(ctrl, required, routes, binary, bundle)
        frozen = gate.digest(binary)
        rest = sorted(set(ids) - set(ctrl))
        additional, second = definition_cases(rest, required, routes, binary, bundle)
        counts += additional
        mixed, raised, pending, splits = rank_cases(
            profile["tracks"], key, others, binary, bundle
        )

        approval = gate.load(here.parent / "rank_qualification_worker/summary.json")
        original = gate.load(here.parent / "rank_qualification/summary.json")[
            "controls"
        ]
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
        for label, keys in [
            ("controls", original),
            ("transfer", sorted(set(ids) - set(original))),
        ]:
            _, verified = evaluate(
                keys, routes, oracle, set(profile["tracks"]), binary, bundle
            )
            require(verified == approval[label], "recipient regression")
        require(
            replay(binary, bundle, prior_cases) == before
            and digest(canonical(before)) == approval["rank"],
            "rank drift",
        )
        invalid = [
            query("missing"),
            query(key, ["missing"]),
            query(key, others[:1], instance="0"),
            query(key, instance=""),
            query(key, complete=1),
            query(key, total=9),
            query(key, branches=[("fighter", "thief")]),
            query(key, active=[dict(instance="x", source=key)] * 2),
            query(key, active=[["one", key]]),
            query(key, slots=5),
            query(key) | {"rank_lookup": {}},
            query(key, ranks=[("rogue", 9), ("rogue", 4)]),
        ]
        require(
            replay(binary, bundle, invalid) == [{"status": "invalid"}] * len(invalid),
            "invalid observation accepted",
        )
        stats = dict(
            headers=len(ids),
            prior=len(preserved),
            bindings=len(required),
            omitted=counts["unspecified"],
            transfer=len(rest),
            occupied=counts["total_limit"],
            copies=counts["copy_limit"],
            mixed=mixed,
            pending=pending,
            negative=len(invalid) + 2,
            parity=len(before),
        )
        require(
            tuple(stats.values())
            == (258, 174, 140, 118, 255, 280, 280, 25080, 8, 14, 20)
            and raised == 616,
            "unexpected counts",
        )
        require(freeze() == pins and gate.digest(binary) == frozen, "drift")
        result = dict(
            stats=stats,
            controls=first,
            transfer=second,
            splits=splits,
            raised=raised,
            duplicate_probes=raised,
            single_tracks=240,
            decisions=counts,
            program=pins["program"],
            readers={
                k: gate.digest(e / "src/bin" / k)
                for k in ["attacks.rs", "attacks/instance_limits.rs"]
            },
        )
        (out / "summary.json").write_bytes(canonical(result) + b"\n")
        return stats

    with gate.experiment(
        "h4-rank-instance-worker",
        here / "plan.json",
        prior / "summary.json",
        dict(capacity="worker"),
        pins,
        construct=construct,
    ) as receipt:
        print(receipt.stem, gate.load(receipt)["measurements"])


if __name__ == "__main__":
    run(Path(sys.argv[1]).resolve())
