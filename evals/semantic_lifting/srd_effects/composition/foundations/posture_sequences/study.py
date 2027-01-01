"""Read position-bound links using the unchanged repeat and choice compilers."""

import csv
import sys
import gate
from semantic_lifting.common_program import compile_all
from semantic_lifting.gold_space import read_gold, project_gold
from semantic_lifting.reviewed import require, canonical, digest
from ..choice_offers import study as choice
from ..repeated_offers import study as repeat
from ..components.components import measure, location
from ..attack_composition.audit import compare
import os
import subprocess
import hashlib
from pathlib import Path


def freeze():
    env = os.environ
    root = Path(env["R"])
    f = root / env["F"]
    installed = Path(env["CIROOT"])
    physical = Path(env["NSA"])
    require(
        not subprocess.check_output(
            [
                "git",
                "status",
                "--porcelain",
                "--untracked-files=all",
                "--",
                "semantic_lifting",
                "semantic_graph",
            ],
            cwd=root,
        ),
        "dirty compiler",
    )
    paths = dict(
        catalog=f.parent.parent / "catalog.csv",
        gold=installed / "projection.gold",
        roster=installed / "owned_attacks.json",
        evidence=f / "conditional_hit_evidence/comparison.json",
        composition=f / "attack_composition/comparison.json",
        decisions=physical / "decisions.json",
        segments=physical / "segments.json",
        repeat=f / "repeated_offers/overlay.py",
        choices=f / "choice_offers/overlay.py",
        repeat_policy=f / "repeated_offers/policy.json",
        choice_policy=f / "choice_offers/policy.json",
        positions=f / "components/components.py",
    )
    pins = {k: hashlib.sha256(p.read_bytes()).hexdigest() for k, p in paths.items()}
    for k, repo, ref in (
        ("compiler", "R", "HEAD:semantic_lifting"),
        ("engine", "E", env["CIENG"] + "^{tree}"),
        ("buddy", "U", env["CIBUD"] + "^{tree}"),
    ):
        pins[k] = hashlib.sha256(
            subprocess.check_output(["git", "rev-parse", ref], cwd=env[repo])
        ).hexdigest()
    return pins


here = Path(__file__).resolve().parent
readers = {"choice": choice, "repeat": repeat}


def run(out):
    pins = freeze()
    ref = here.parent / "roster_target_facts/summary.json"

    def inputs():
        return {
            p: gate.digest(here / p)
            for p in ("control.json", "transfer.json", "study.py", "plan.json")
        }

    def construct():
        locked = inputs()
        base = Path(os.environ["CIROOT"])
        prior = gate.load(ref)
        require(
            prior["graph"] == pins["gold"] and prior["bundle"] == pins["roster"],
            "wrong baseline",
        )
        roster = gate.load(base / "owned_attacks.json")
        source = base / "projection.gold"
        graph, units = read_gold(source.read_bytes(), pins["gold"])
        meta = gate.load(source)["graph"]["sources"]
        before, _ = compile_all(graph, units)
        installed = roster["programs"]
        require(
            len(before) == 523
            and len(installed) == 345
            and all(before[k]["program"] == p for k, p in installed.items()),
            "baseline changed",
        )
        table = gate.load(here.parent / "attack_composition/comparison.json")[
            "sequences"
        ]
        dependent = gate.load(here.parent / "conditional_hit_evidence/comparison.json")[
            "dependent"
        ]
        segments = gate.load(Path(os.environ["NSA"]) / "segments.json")
        with open(here.parents[2] / "catalog.csv") as stream:
            rows = {r["id"]: r for r in csv.DictReader(stream)}
        require(
            len(rows) == 5605 and len(table) == 181 and len(dependent) == 10,
            "population",
        )
        parents = {r["key"] for r in table.values()}
        singles = set(installed) - parents
        require(len(singles) == 283 and parents <= rows.keys(), "catalog joins")
        printed = gate.load(Path(os.environ["NSA"]) / "decisions.json")
        titles = {}
        shared = set()
        for key, group in measure(graph).items():
            for witness in group:
                pos = location(witness)
                require(
                    pos not in titles
                    and printed[pos]["key"] == key
                    and printed[pos]["owner"]
                    == witness["owner"]
                    == rows[key]["component_owner"],
                    "owner",
                )
                titles[pos] = witness["title"]
                if len(group) > 1:
                    shared.add(pos)
        require(
            titles.keys() == segments.keys() == printed.keys() and len(titles) == 1336,
            "occurrences",
        )
        grants = {}
        for owner, card in roster["actors"].items():
            for key, entry in card["actions"].items():
                pos = entry["at"]
                require(
                    printed[pos]["key"] == key
                    and printed[pos]["owner"] == owner
                    and before[key]["sha256"] == entry["sha256"],
                    "action evidence",
                )
                if key in singles:
                    require(
                        printed[pos]["mode"] != "other" and key not in grants,
                        "repeated strike",
                    )
                    grants[key] = owner
        require(grants.keys() == singles, "missing action")
        refs = {k: set(graph.links(k, "uses_concept")) for k in parents}
        now = compare(printed, segments, titles, shared, grants, refs)
        require(
            len(now["held"]) == 146
            and sum(x["mode"] != "other" for x in printed.values()) == 429
            and now["sequences"].keys() == table.keys(),
            "attack partition",
        )
        eligible = set()
        for pos, row in now["sequences"].items():
            old = table[pos]
            require(
                all(
                    row[k] == old[k]
                    for k in ("key", "children", "shape", "owner", "replace")
                ),
                "source drift",
            )
            if pos in dependent:
                record = dependent[pos]
                require(
                    row["key"] == record["key"]
                    and set(row["children"]) - singles == set(record["missing"])
                    and row["key"] not in installed,
                    "dependent",
                )
            if (
                row["state"] == "referenced"
                and row["key"] not in installed
                and row["shape"] in readers
                and not row["replace"]
            ):
                eligible.add(pos)
        require(eligible <= dependent.keys(), "unaccounted parent")
        controls = gate.load(here / "control.json")
        extra = gate.load(here / "transfer.json")
        require(
            not controls.keys() & extra.keys()
            and controls.keys() | extra.keys() == eligible,
            "scope",
        )
        overlays = list(meta["overlays"])
        accepted = set()
        orders = 0
        for group in (controls, extra):
            for shape, reader in readers.items():
                entries = {
                    p: group[p]
                    for p in sorted(
                        group, reverse=os.environ.get("PYTHONHASHSEED") == "93"
                    )
                    if table[p]["shape"] == shape
                }
                policy = gate.load(Path(reader.__file__).with_name("policy.json"))
                graph = reader.enrich(graph, units, roster["source"], policy, entries)
                overlays.extend([digest(canonical(x)) for x in (policy, entries)])
            built, _ = compile_all(graph, units)
            for shape, reader in readers.items():
                subset = [p for p in group if table[p]["shape"] == shape]
                orders += reader.validate_program(
                    built, subset, accepted, table, roster, segments
                ) or len(subset)
            require(
                built.keys() == before.keys() | accepted
                and all(built[k] == v for k, v in before.items()),
                "parity",
            )
            require(freeze() == pins and inputs() == locked, "drift")
        raw = project_gold(graph, units, release=meta["release"], overlays=overlays)
        reopened, u = read_gold(raw, digest(raw))
        require(compile_all(reopened, u) == compile_all(graph, units), "reopen")
        refused = sum(
            reader.negatives(
                reopened,
                u,
                built,
                {table[p]["key"] for p in eligible if table[p]["shape"] == shape},
            )
            for shape, reader in readers.items()
        )
        stats = dict(
            preserved=len(before),
            strikes=429,
            held_strikes=len(now["held"]),
            parents=len(table),
            children=len(singles),
            controls=len(controls),
            transfer=len(extra),
            held=len(dependent) - len(eligible),
            refused=refused,
            orders=orders,
        )
        require(orders == 18 and len(accepted) == 5, "orders")
        out.mkdir()
        (out / "projection.gold").write_bytes(raw)
        (out / "summary.json").write_bytes(
            canonical(
                dict(
                    stats=stats,
                    inputs=locked,
                    graph=digest(raw),
                    programs={k: built[k]["sha256"] for k in accepted},
                )
            )
            + b"\n"
        )
        return stats

    with gate.experiment(
        "h4-posture-sequences",
        here / "plan.json",
        ref,
        dict(composition="linked"),
        pins,
        construct=construct,
    ) as receipt:
        print(receipt.stem, gate.load(receipt)["measurements"])


if __name__ == "__main__":
    run(Path(sys.argv[1]))
