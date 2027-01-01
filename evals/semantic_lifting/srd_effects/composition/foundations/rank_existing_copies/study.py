"""Exercise the compiled limit on unrelated instances and preserve mandatory exits."""

import csv
import os
import subprocess
import sys
from collections import Counter
from pathlib import Path

import gate
from semantic_lifting.reviewed import canonical, digest, require
from semantic_lifting.gold_space import read_gold
from semantic_lifting.rank_instance_lifecycle import compile_lifecycle
from ..graph_composition.study import check_programs
from ..rank_instance_worker.study import definition_cases, rank_cases
from ..rank_instance_events.study import event, verify
from ..rank_qualification_worker.study import replay

here = Path(__file__).resolve().parent
prior = here.parent / "rank_reviewed_copies"
family = "h4-rank-existing-copies"


def freeze():
    root = Path(os.environ["R"])
    engine = Path(os.environ["E"])
    bundle = Path(os.environ["IHD"]) / "bundle"
    paths = dict(
        catalog=os.environ["IAI"],
        gold=Path(os.environ["LXD"]) / "projection.gold",
        previous_cases=root / os.environ["LXF"] / "study.py",
        capacity_cases=root / os.environ["LWF"] / "study.py",
        probe=root / os.environ["ICF"] / "host.py",
        compiler=root / "semantic_lifting/rank_instance_limits.py",
    )
    for k in "life attacks allocation interactions selectors subscriptions progression recipient_requirements instance_limits instance_lifecycle".split():
        paths[k] = bundle / (k + ".json")
    pins = {k: gate.digest(p) for k, p in paths.items()}
    pins["baseline_tree"] = digest(
        subprocess.check_output(
            ["git", "rev-parse", os.environ["IHE"] + "^{tree}"], cwd=engine
        )
    )
    return pins


def active(*sources):
    return [dict(instance=str(i), source=k) for i, k in enumerate(sources)]


def scenarios(k, required, routes):
    others = sorted(required - {k})
    a, b = others[:2]
    yield "distinct", event(k, routes, snapshot=dict(active=active(a, b)))
    yield (
        "incomplete",
        event(k, routes, snapshot=dict(active=active(a, b), complete=False)),
    )
    yield (
        "exits",
        event(k, routes, "observe", snapshot=dict(active=active(k, k)), dead=True),
    )
    for source in others:
        yield source, event(k, routes, snapshot=dict(active=active(source, source)))


def check(k, required, routes, binary, bundle):
    labels, requests = zip(*scenarios(k, required, routes))
    answers = replay(binary, bundle, requests)
    counts = Counter()
    for label, answer in zip(labels, answers, strict=True):
        snap = answer["snapshot"]
        cap = snap["capacity"]
        require(
            snap["recipient"]["source"] == k
            and cap["occupied"] == 2
            and cap["per_definition"] == 1
            and cap["total"] == 3,
            "request mismatch",
        )
        observed = (answer["decision"], answer["reason"], cap["decision"])
        legal = ("begin", "begin", "available")
        unknown = ("unknown", "capacity", "unknown")
        expected = {
            "distinct": legal,
            "incomplete": unknown,
            "exits": ("end", "death", "already_active"),
        }
        if label in expected:
            require(observed == expected[label], f"control {label} {k} {observed}")
            counts[label] += 1
        else:
            require(
                label in required - {k}
                and observed in (legal, unknown)
                and cap["copies"] == 0,
                f"unexpected {label} {k} {observed}",
            )
            counts["conflicts"] += 1
            counts["prevented" if observed == unknown else "admitted"] += 1
    return counts, digest(canonical([labels, answers]))


def regression(binary, bundle, keys, required, routes):
    groups = gate.load(here.parent / "rank_instance_lifecycle/summary.json")["controls"]
    old = gate.load(here.parent / "rank_instance_events/summary.json")
    limits = gate.load(here.parent / "rank_instance_worker/summary.json")
    for label, subset in [
        ("controls", groups),
        ("transfer", sorted(keys - set(groups))),
    ]:
        require(
            verify(binary, bundle, subset, required, routes)[1] == old[label],
            "lifecycle regression",
        )
        require(
            definition_cases(subset, required, routes, binary, bundle)[1]
            == limits[label],
            "capacity regression",
        )
    tracks = gate.load(bundle / "progression.json")["ports"]["progression"]["tracks"]
    key = groups[0]
    mixed, raised, pending, splits = rank_cases(
        tracks, key, sorted(required - {key}), binary, bundle
    )
    require(
        splits == limits["splits"]
        and mixed == 25080
        and raised == 616
        and pending == 8,
        "rank regression",
    )
    return mixed


def engine_tree():
    e = Path(os.environ["E"])

    def git(*args):
        return subprocess.check_output(["git", *args], cwd=e)

    require(not git("status", "--porcelain"), "uncommitted worker")
    base = os.environ["IHE"]
    changes = git("diff", "--name-only", base, "HEAD").splitlines()
    require(
        changes in ([], [b"src/bin/attacks/instance_limits.rs"]), "unrelated changes"
    )
    return git(
        "rev-parse", "HEAD^{tree}"
    ).decode().strip(), "observed" if changes else "candidate"


def run(out):
    pins = freeze()
    tree, variant = engine_tree()
    bundle = Path(os.environ["IHD"]) / "bundle"

    def construct():
        out.mkdir()
        g, u = read_gold(
            (Path(os.environ["LXD"]) / "projection.gold").read_bytes(), pins["gold"]
        )
        program = compile_lifecycle(g, u)
        require(
            digest(canonical(program)) == pins["instance_lifecycle"], "lifecycle drift"
        )
        preserved, _ = check_programs(
            g, u, gate.load(here.parent / "graph_composition/summary.json")["programs"]
        )
        required = set(program["ports"]["instance_lifecycle"]["bindings"])
        routes = gate.load(bundle / "recipient_requirements.json")["ports"][
            "recipient_requirements"
        ]["routes"]
        with open(os.environ["IAI"]) as f:
            rows = [r for r in csv.DictReader(f) if r["source_family"] == "magic item"]
        keys = {r["id"] for r in rows}
        require(
            keys == routes.keys()
            and len(keys) == len(rows) == 258
            and len(required) == 140
            and required
            == {
                r["id"]
                for r in rows
                if "magic_item_attunement" in r["concept_refs"].split("|")
            }
            and len(preserved) == 174,
            "population",
        )
        target = out.parent / "mixed-history-engine"
        subprocess.run(
            [
                "cargo",
                "build",
                "--offline",
                "--locked",
                "--features",
                "controls",
                "--bin",
                "attacks",
                "--target-dir",
                target,
            ],
            cwd=os.environ["E"],
            check=True,
        )
        binary = target / "debug/attacks"
        ctrl = [
            k for k in gate.load(prior / "summary.json")["controls"] if k in required
        ]
        require(len(ctrl) == 2, "controls")
        results = {}
        stats = Counter()

        def batch(items):
            for k in items:
                count, results[k] = check(k, required, routes, binary, bundle)
                stats.update(count)

        batch(ctrl)
        frozen = gate.digest(binary), gate.digest(__file__)
        batch(
            sorted(required - set(ctrl), reverse=os.environ["PYTHONHASHSEED"] == "93")
        )
        mixed = regression(binary, bundle, keys, required, routes)
        require(
            frozen == (gate.digest(binary), gate.digest(__file__))
            and pins == freeze()
            and (tree, variant) == engine_tree(),
            "drift",
        )
        require(
            stats["conflicts"] == 140 * 139
            and stats["prevented" if variant == "observed" else "admitted"]
            == stats["conflicts"],
            "unexpected conflict decisions",
        )
        stats.update(
            headers=len(keys),
            requirements=len(required),
            controls=len(ctrl),
            transfer=len(required) - len(ctrl),
            prior=len(preserved),
            mixed=mixed,
        )
        report = dict(
            stats=stats,
            tree=tree,
            runner=frozen[1],
            catalog=pins["catalog"],
            controls=ctrl,
            answers=digest(canonical(results)),
        )
        (out / "summary.json").write_bytes(canonical(report) + b"\n")
        return dict(stats)

    with gate.experiment(
        family,
        here / (variant + ".json"),
        prior / "summary.json",
        dict(capacity=variant),
        pins,
        construct=construct,
    ) as receipt:
        print(receipt.stem, gate.load(receipt)["measurements"])


if __name__ == "__main__":
    run(Path(sys.argv[1]).resolve())
