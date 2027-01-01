"""Exercise installed conditional item terms through the standard worker."""

import csv
import os
import subprocess
import sys
from itertools import combinations
from pathlib import Path

import gate
from semantic_lifting import common_program, items
from semantic_lifting.gold_space import read_gold
from semantic_lifting.reviewed import canonical, digest, require
from ..rank_qualification_worker.study import replay

here = Path(__file__).resolve().parent
prior = here.parent / "rank_item_modifiers"


def freeze():
    r = Path(os.environ["R"])
    e = Path(os.environ["E"])
    b = Path(os.environ["FCR"]) / "apps/live_control_server/services/attack_bundle"
    d = Path(os.environ["PWDATA"])
    inputs = dict(
        catalog=os.environ["PWI"],
        gold=d / "projection.gold",
        program=d / "items.json",
        compiler=r / "semantic_lifting/items.py",
        terms=r / "semantic_lifting/item_modifiers.py",
        prior=r / os.environ["PNF"] / "study.py",
        limits=e / "src/bin/attacks/instance_limits.rs",
        lifecycle=e / "src/bin/attacks/instance_lifecycle.rs",
        recipient=e / "src/lifecycle/subscriptions/life/applicability/recipients.rs",
    )
    for k in "life attacks allocation interactions selectors subscriptions progression fixed_choices recipient_requirements instance_limits instance_lifecycle items".split():
        inputs[k] = b / (k + ".json")
    pins = {k: gate.digest(p) for k, p in inputs.items()}
    pins["baseline_tree"] = digest(
        subprocess.check_output(
            ["git", "rev-parse", os.environ["PWEB"] + "^{tree}"], cwd=e
        )
    )
    return pins


def install(bundle, reviewed, keys):
    current = gate.load(
        Path(os.environ["FCR"])
        / "apps/live_control_server/services/attack_bundle/items.json"
    )
    for group in ("bindings", "programs"):
        require(
            all(reviewed[group][k] == v for k, v in current[group].items()),
            "old release mismatch",
        )
    for k in sorted(keys):
        for group in ("bindings", "programs", "proof"):
            require(k not in current[group], "overlapping source")
            current[group][k] = (
                reviewed[group][k].copy() if group == "bindings" else reviewed[group][k]
            )
        current["bindings"][k]["modifier_review"] = digest(
            canonical([k, current["programs"][k], current["proof"][k]])
        )
    path = bundle / "items.json"
    path.write_bytes(canonical(current) + b"\n")
    return gate.digest(path)


def query(active, **changes):
    return dict(
        item_modifiers=dict(
            actor="actor",
            complete=True,
            ranks=[["fighter", 1]],
            total=1,
            branches=[],
            active=active,
            basis={k: dict(value=v, included=[]) for k, v in bases.items()},
        )
        | changes
    )


bases = dict(armor_class=12, saving_throw=4, ability_check=2)


def trial(binary, bundle, headers, grants):
    def copy(k, i):
        return dict(
            instance=str(i),
            source=k,
            observed=grants.get(k, {}).get("requirements", {}),
        )

    queries = {}
    for key in headers:
        row = copy(key, 1)
        queries[key] = query([row])
        if key not in grants:
            continue
        queries[key + "/empty"] = query([])
        queries[key + "/complete"] = query([row], complete=False)
        queries[key + "/conflict"] = query([row, copy(key, 2)])
        queries[key + "/missing"] = query([row], basis={})
        adjusted = {
            k: dict(value=bases[k] + v, included=["1"])
            for k, v in grants[key]["add"].items()
        }
        queries[key + "/included"] = query([row], basis=adjusted)
        queries[key + "/stale"] = query([], basis=adjusted)
        for name, value in row["observed"].items():
            observed = row["observed"].copy()
            del observed[name]
            queries[key + "/unknown/" + name] = query([dict(row, observed=observed)])
            queries[key + "/inactive/" + name] = query(
                [dict(row, observed={**observed, name: not value})]
            )
    replies = replay(binary, bundle, queries.values())
    require(replies == replay(binary, bundle, queries.values()), "replay")
    answers = dict(zip(queries, replies))
    for case, answer in answers.items():
        key, *tail = case.split("/")
        mode = tail[0] if tail else "active"
        require(answer.get("actor") == "actor", case)
        if key not in grants:
            require(
                answer["hold"] == "unsupported"
                and answer["copies"]["1"]["decision"] == "unsupported"
                and all("value" not in r for r in answer["properties"].values()),
                "unreviewed heading",
            )
            continue
        if mode in ("complete", "conflict"):
            require(
                answer["hold"] == ("capacity" if mode == "conflict" else "incomplete")
                and all("value" not in r for r in answer["properties"].values()),
                "membership",
            )
            continue
        require(answer["hold"] is None, "unexpected global hold")
        for prop, amount in grants[key]["add"].items():
            result = answer["properties"][prop]
            if mode in ("missing", "stale", "unknown"):
                require(
                    result
                    == dict(
                        decision="held",
                        reason="observation" if mode == "unknown" else "basis",
                    ),
                    case,
                )
            elif mode in ("inactive", "empty"):
                require(
                    result["value"] == bases[prop] and result["sources"] == {}, case
                )
            else:
                require(
                    result["value"] == bases[prop] + amount
                    and result["sources"] == {"1": amount}
                    and result["included"] == (["1"] if mode == "included" else []),
                    case,
                )
    return answers


def combined(binary, bundle, grants):
    queries = []
    expected = []
    for n in [2, 3, 4]:
        for group in combinations(sorted(grants), n):
            copies = [
                dict(source=k, instance=str(i), observed=grants[k]["requirements"])
                for i, k in enumerate(group)
            ]
            queries.extend([query(copies), query(copies[::-1])])
            expected.append(group)
    results = replay(binary, bundle, queries)
    require(results[::2] == results[1::2], "order dependence")
    for group, result in zip(expected, results[::2]):
        if len(group) == 4:
            require(result["hold"] == "capacity", "over limit")
            continue
        for k, base in bases.items():
            amounts = {
                str(i): grants[key]["add"][k]
                for i, key in enumerate(group)
                if k in grants[key]["add"]
            }
            row = result["properties"][k]
            require(
                row["value"] == base + sum(amounts.values())
                and row["sources"] == amounts,
                "overlap",
            )
    return results


def run(out):
    pins = freeze()
    engine = Path(os.environ["E"])
    binary = Path(os.environ["IRBIN"])

    def construct():
        out.mkdir()
        bundle = out / "bundle"
        bundle.mkdir()
        for name in "life attacks allocation interactions selectors subscriptions progression fixed_choices recipient_requirements instance_limits instance_lifecycle".split():
            (bundle / (name + ".json")).symlink_to(
                Path(os.environ["FCR"])
                / "apps/live_control_server/services/attack_bundle"
                / (name + ".json")
            )
        d = Path(os.environ["PWDATA"])
        parent = gate.load(prior / "summary.json")
        require(
            parent["gold"] == pins["gold"] and parent["items"] == pins["program"],
            "wrong release",
        )
        g, u = read_gold((d / "projection.gold").read_bytes(), pins["gold"])
        rows, _ = common_program.compile_all(g, u)
        old = gate.load(here.parent / "graph_composition/summary.json")["programs"]
        grants = parent["modifiers"]
        require(
            rows.keys() == old.keys() | grants.keys()
            and all(digest(canonical(rows[k]["program"])) == v for k, v in old.items()),
            "earlier programs",
        )
        reviewed = items.release(g, rows)
        require(reviewed == gate.load(d / "items.json"), "reconstruction")
        with open(os.environ["PWI"]) as f:
            keys = [
                r["id"] for r in csv.DictReader(f) if r["source_family"] == "magic item"
            ]
        require(
            len(keys) == len(set(keys)) == 258 and grants.keys() <= set(keys),
            "population",
        )
        control = gate.load(prior / "control.json")
        install(bundle, reviewed, control)
        first = trial(binary, bundle, control, grants)
        frozen = gate.digest(binary)
        release = install(bundle, reviewed, grants)
        require(first == trial(binary, bundle, control, grants), "control drift")
        others = sorted(
            set(keys) - control.keys(), reverse=os.environ.get("PYTHONHASHSEED") == "93"
        )
        answers = first | trial(binary, bundle, others, grants)
        groups = combined(binary, bundle, grants)
        require(frozen == gate.digest(binary) and pins == freeze(), "drift")
        stats = dict(
            headers=len(keys),
            controls=len(control),
            transfer=len(others),
            compiled=len(grants),
            terms=sum(len(g["add"]) for g in grants.values()),
            overlap=sum(r["hold"] is None for r in groups) // 2,
            incomplete=sum("/unknown/" in k for k in answers),
            omissions=len(set(keys) - grants.keys()),
            restored=sum(k.endswith("/empty") for k in answers),
            prior=len(old),
            replayed=len(answers),
        )
        readers = {
            p: gate.digest(engine / "src" / p)
            for p in [
                "bin/attacks.rs",
                "bin/attacks/item_modifiers.rs",
                "lifecycle/subscriptions/life/composition/items.rs",
                "lifecycle/subscriptions/life/composition/items/modifiers.rs",
            ]
        }
        report = dict(
            catalog=pins["catalog"],
            gold=pins["gold"],
            stats=stats,
            worker=readers,
            release=release,
            decisions=digest(canonical([answers, groups])),
            study=gate.digest(__file__),
        )
        (out / "summary.json").write_bytes(canonical(report) + b"\n")
        return stats

    with gate.experiment(
        "h4-rank-item-worker",
        here / "plan.json",
        prior / "summary.json",
        dict(resolution="observed"),
        pins,
        construct=construct,
    ) as receipt:
        print(receipt.stem, gate.load(receipt)["measurements"])


if __name__ == "__main__":
    run(Path(sys.argv[1]).resolve())
