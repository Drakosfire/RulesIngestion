"""Graph-only transfers after the two control offers. No runtime credit."""

import csv
from copy import deepcopy
from hashlib import sha256
import os
from pathlib import Path
import subprocess
import sys
import gate
from semantic_lifting import common_program
from semantic_lifting.reviewed import digest, canonical, require, Review
from semantic_lifting.gold_space import read_gold, project_gold
from semantic_lifting.repeated_offers import Reader
from .overlay import enrich

here = Path(__file__).resolve().parent


def freeze():
    root = Path(os.environ["R"])
    f = root / os.environ["F"]
    installed = Path(os.environ["MVOUT"])
    physical = Path(os.environ["NSA"])
    files = dict(
        catalog=Path(os.environ["MQI"]),
        gold=installed / "projection.gold",
        roster=installed / "owned_attacks.json",
        composition=f / "attack_composition/comparison.json",
        earlier=f / "component_roster/summary.json",
        permissions=f / "owned_strikes/roles.json",
        physical=f / "printed_attacks/summary.json",
        decisions=physical / "decisions.json",
        segments=physical / "segments.json",
        reader=root / "semantic_lifting/owned_strikes.py",
        compiler=Path(os.environ["ZZ"]) / "before-repeat-compiler.py",
        space=root / "semantic_lifting/gold_space.py",
    )
    pins = {k: gate.digest(p) for k, p in files.items()}
    for key, repo, rev in (("engine", "E", "MTENGINE"), ("buddy", "FCR", "MVMERGE")):
        pins[key] = sha256(
            subprocess.check_output(
                ["git", "rev-parse", os.environ[rev] + "^{tree}"], cwd=os.environ[repo]
            )
        ).hexdigest()
    return pins


def frozen():
    return {
        k: gate.digest(here / k)
        for k in (
            "policy.json",
            "control.json",
            "overlay.py",
            "study.py",
            "plan.json",
            "../../../../../../semantic_lifting/common_program.py",
            "../../../../../../semantic_lifting/repeated_offers.py",
        )
    }


def validate_program(outcome, entries, subjects, expected, roster, segments):
    for loc in entries:
        rule = expected[loc]
        key = rule["key"]
        require(key in outcome, "missing parent " + loc)
        pay = outcome[key]["program"]["ports"]["offer"]
        seq = pay["sequence"]
        (child,) = rule["children"]
        action = roster["actors"][rule["owner"]]["actions"][child]
        label = action["title"]
        count = seq["count"]
        require(
            seq
            == dict(
                owner=rule["owner"], child=child, sha256=action["sha256"], count=count
            )
            and pay["cost"] == roster["programs"][child]["ports"]["offer"]["cost"]
            and segments[loc].endswith(
                " makes "
                + ("zero", "one", "two", "three", "four", "five", "six")[count]
                + " "
                + label
                + " attacks."
            )
            and count > 1
            and key not in subjects,
            "program disagreement " + loc,
        )
        subjects.add(key)


def negatives(g, u, programs, keys):
    refused = 0
    reader = Reader(g, u)
    for k in sorted(keys):
        for role in (
            "child",
            "payment",
            "permission",
            "activation",
            "component_of",
            "quantity",
        ):
            local = deepcopy(reader.edges[k])
            edge = next(
                e
                for e in local
                if e.get("sequence_role", e["predicate"])
                == ("child" if role == "quantity" else role)
            )
            if role == "quantity":
                edge["terms"]["count"] += 1
            else:
                local.remove(edge)
            original = reader.edges[k]
            reader.edges[k] = local
            try:
                reader.compile(k, common_program.SCHEMA, programs)
            except Review:
                refused += 1
            finally:
                reader.edges[k] = original
    require(refused == len(keys) * 6, "accepted changed offer")
    return refused


def run(out):
    pins = freeze()
    prior = here.parent / "attack_composition/summary.json"

    def construct():
        old = gate.load(prior)
        earlier = gate.load(here.parent / "component_roster/summary.json")
        require(
            old["decisions"] == pins["composition"]
            and pins["gold"] == earlier["graph"]
            and pins["roster"] == earlier["bundle"],
            "earlier artifacts",
        )
        require(
            gate.load(here.parent / "printed_attacks/summary.json")["segments"]
            == pins["segments"],
            "changed source",
        )
        source = Path(os.environ["MVOUT"]) / "projection.gold"
        g, u = read_gold(source.read_bytes(), pins["gold"])
        meta = gate.load(source)["graph"]["sources"]
        roster = gate.load(source.parent / "owned_attacks.json")
        rule = gate.load(here / "policy.json")
        seed = gate.load(here.parent / "owned_strikes/roles.json")
        require(
            rule["payment"] == seed["roles"]["payment"]
            and rule["permission"] == seed["roles"]["permission"]
            and rule["cost"] == seed["terms"]["payment"],
            "price drift",
        )
        before, _ = common_program.compile_all(g, u)
        require(
            all(before[k]["program"] == v for k, v in roster["programs"].items()),
            "child changed",
        )
        table = gate.load(here.parent / "attack_composition/comparison.json")[
            "sequences"
        ]
        expected = {
            loc: r
            for loc, r in table.items()
            if r["shape"] == "repeat" and r["state"] == "referenced"
        }
        with open(os.environ["MQI"]) as stream:
            catalog = {r["id"]: r for r in csv.DictReader(stream)}
        require(
            {
                k
                for k, v in catalog.items()
                if " / repeat / referenced / " in v["related_capability"]
            }
            == {r["key"] for r in expected.values()},
            "catalog",
        )
        segments = gate.load(Path(os.environ["NSA"]) / "segments.json")
        controls = gate.load(here / "control.json")
        first = enrich(g, u, roster["source"], rule, controls)
        pilot, _ = common_program.compile_all(first, u)
        subjects = set()
        validate_program(pilot, controls, subjects, expected, roster, segments)
        require(
            len(controls) == 2
            and pilot.keys() == subjects | before.keys()
            and all(pilot[k] == before[k] for k in before),
            "control boundary",
        )
        lock = frozen()
        require(lock == gate.load(here / "freeze.json"), "freeze")
        extra = gate.load(here / "transfer.json")
        require(
            not controls.keys() & extra.keys()
            and controls.keys() | extra.keys() == expected.keys(),
            "transfer scope",
        )
        order = sorted(extra, reverse=os.environ.get("PYTHONHASHSEED") == "93")
        graph = enrich(first, u, roster["source"], rule, {k: extra[k] for k in order})
        raw = project_gold(
            graph,
            u,
            release=meta["release"],
            overlays=meta["overlays"]
            + [digest(canonical(v)) for v in (rule, controls, extra)],
        )
        reopened, units = read_gold(raw, digest(raw))
        built, holds = common_program.compile_all(reopened, units)
        require((built, holds) == common_program.compile_all(graph, u), "reopen drift")
        validate_program(built, extra, subjects, expected, roster, segments)
        require(
            built.keys() == before.keys() | subjects
            and all(built[k] == v for k, v in pilot.items())
            and frozen() == lock,
            "changed control",
        )
        refused = negatives(reopened, units, built, subjects)
        stats = dict(
            preserved=len(before),
            controls=len(controls),
            transfer=len(extra),
            native=sum(not v for v in (controls | extra).values()),
            supplemented=sum(bool(v) for v in extra.values()),
            refused=refused,
            held=len(table) - len(subjects),
        )
        paid = canonical({k: built[k] for k in subjects})
        summary = dict(
            graph=digest(raw),
            parents=digest(paid),
            stats=stats,
            catalog=pins["catalog"],
            inputs={
                k: gate.digest(here / k)
                for k in (
                    "control.json",
                    "transfer.json",
                    "policy.json",
                    "study.py",
                    "overlay.py",
                    "plan.json",
                    "freeze.json",
                )
            },
        )
        out.mkdir()
        (out / "projection.gold").write_bytes(raw)
        (out / "parents.json").write_bytes(paid)
        (out / "summary.json").write_bytes(canonical(summary) + b"\n")
        return stats

    with gate.experiment(
        "h4-repeated-offers",
        here / "plan.json",
        prior,
        dict(projection="bounded"),
        pins,
        construct=construct,
    ) as receipt:
        print(receipt.stem, gate.load(receipt)["measurements"])


if __name__ == "__main__":
    run(Path(sys.argv[1]))
