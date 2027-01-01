"""Prove new grants and reconstruct the earlier immutable roster on the same graph."""

import csv
from copy import deepcopy
from hashlib import sha256
import os
from pathlib import Path
import subprocess
import sys
import gate
from semantic_lifting import common_program
from semantic_lifting.gold_space import project_gold, read_gold
from semantic_lifting.reviewed import canonical, digest, require, Review
from ..components.study import spans
from ..components.components import location
from ..strike_roster.roster import anchor, project

here = Path(__file__).resolve().parent


def freeze():
    r = Path(os.environ["R"])
    f = r / os.environ["F"]
    root = Path(os.environ["MXPROOF"])
    files = dict(
        catalog=Path(os.environ["MVI"]),
        source=Path(os.environ["SRD"]),
        gold=root / "projection.gold",
        profiles=root / "profiles.json",
        roster=Path(os.environ["NJOUT"]) / "owned_attacks.json",
        controls=f / "strike_components/control.json",
        projector=f / "strike_roster/roster.py",
        physical=f / "components/study.py",
        earlier=f / "strike_roster/summary.json",
        compiler=r / "semantic_lifting/common_program.py",
        reader=r / "semantic_lifting/owned_strikes.py",
        space=r / "semantic_lifting/gold_space.py",
    )
    pins = {k: gate.digest(p) for k, p in files.items()}
    for key, repo, rev in (("engine", "E", "MTENGINE"), ("buddy", "FCR", "MXBUD")):
        pins[key] = sha256(
            subprocess.check_output(
                ["git", "rev-parse", os.environ[rev] + "^{tree}"], cwd=os.environ[repo]
            )
        ).hexdigest()
    return pins


def run(out):
    pins = freeze()
    prior = here.parent / "component_worker/summary.json"

    def construct():
        out.mkdir()
        root = Path(os.environ["MXPROOF"])
        source = root / "projection.gold"
        old = gate.load(Path(os.environ["NJOUT"]) / "owned_attacks.json")
        previous = gate.load(here.parent / "strike_roster/summary.json")
        require(
            previous["bundle"] == pins["roster"]
            and previous["graph"] == old["graph"]
            and gate.load(prior)["profiles"] == pins["profiles"],
            "release",
        )
        g, u = read_gold(source.read_bytes(), pins["gold"])
        with Path(os.environ["MVI"]).open() as stream:
            audit = {
                row["id"]: row
                for row in csv.DictReader(stream)
                if row["related_capability"].startswith("printed attack ")
            }
        typed = gate.load(root / "profiles.json")
        existing = old["programs"]
        require(
            len(audit) == 429
            and len(typed) == 96
            and len(existing) == 169
            and typed.keys()
            == {
                k
                for k, v in audit.items()
                if v["related_capability"].endswith(" | isolated typed replay")
            }
            and existing.keys()
            == {
                k
                for k, v in audit.items()
                if " | Combat service hit," in v["related_capability"]
            },
            "catalog",
        )
        roots = {audit[k]["component_owner"] for k in typed}
        new = roots - old["actors"].keys()
        values = gate.load(here / "values.json")
        updated = anchor(g, pins["source"], spans(os.environ["SRD"]), values, new)
        meta = gate.load(source)["graph"]["sources"]
        raw = project_gold(
            updated,
            u,
            release=meta["release"],
            overlays=meta["overlays"] + [digest(canonical(values))],
        )
        graph, units = read_gold(raw, digest(raw))
        built, stopped = common_program.compile_all(graph, units)
        require(
            (built, stopped) == common_program.compile_all(g, u)
            and all(built[k] == v for k, v in typed.items())
            and all(built[k]["program"] == v for k, v in existing.items()),
            "program drift",
        )
        keys = sorted(
            existing.keys() | typed.keys(),
            reverse=os.environ.get("PYTHONHASHSEED") == "93",
        )
        controls = gate.load(here.parent / "strike_components/control.json")
        first = {
            k: built[k]
            for k in keys
            if audit[k]["printed_components"].split()[0] in controls
        }
        pilot = project(graph, first)
        require(
            len(first) == len(pilot) == 2
            and len(pilot.keys() & old["actors"].keys()) == 1,
            "control scope",
        )
        cards = project(graph, {k: built[k] for k in keys})
        require(
            gate.digest(here.parent / "strike_roster/roster.py") == pins["projector"]
            and len({v["at"] for v in cards.values()}) == len(cards)
            and cards.keys() == roots | old["actors"].keys(),
            "owner projection",
        )
        for owner, card in pilot.items():
            require(
                card["actions"].items() <= cards[owner]["actions"].items(),
                "changed control",
            )
        refused = 0
        for k in keys:
            require(
                audit[k]["printed_components"].split()[0]
                == location(graph.nodes[k]["component_witnesses"][0])
                and k in cards[audit[k]["component_owner"]]["actions"],
                "catalog mismatch",
            )
            changed = deepcopy(built[k])
            changed["program"]["ports"]["offer"]["profile"]["owner"] = next(
                o for o in sorted(cards) if o != audit[k]["component_owner"]
            )
            changed["sha256"] = digest(canonical(changed["program"]))
            try:
                project(graph, {k: changed})
            except Review:
                refused += 1
        require(refused == len(keys), "foreign grants")
        programs = {k: built[k]["program"] for k in keys}
        original = project(graph, {k: built[k] for k in existing})
        subset = dict(
            schema="owned-attacks/1",
            source=pins["source"],
            graph=old["graph"],
            actors=original,
            programs={k: programs[k] for k in existing},
        )
        require(digest(canonical(subset)) == pins["roster"], "previous roster changed")
        history = dict(
            release=pins["roster"], graph=old["graph"], actions=sorted(existing)
        )
        bundle = canonical(
            dict(
                schema="owned-attacks/1",
                source=pins["source"],
                graph=digest(raw),
                actors=cards,
                programs=programs,
                previous=[history],
            )
        )
        stats = dict(
            preserved=len(existing),
            controls=len(first),
            transferred=len(typed) - len(first),
            verified=len(new),
            shared=len(roots) - len(new),
            owners=len(cards),
            profiles=len(keys),
            modes=sum(
                len(v["ports"]["offer"]["profile"]["distances"])
                for v in programs.values()
            ),
            refused=refused,
            held=len(audit) - len(keys),
        )
        summary = dict(
            stats=stats,
            graph=digest(raw),
            bundle=digest(bundle),
            catalog=pins["catalog"],
            inputs={
                k: gate.digest(here / k)
                for k in ("study.py", "plan.json", "values.json")
            },
        )
        (out / "projection.gold").write_bytes(raw)
        (out / "owned_attacks.json").write_bytes(bundle)
        (out / "summary.json").write_bytes(canonical(summary) + b"\n")
        return stats

    with gate.experiment(
        "h5-component-roster",
        here / "plan.json",
        prior,
        dict(binding="extended"),
        pins,
        construct=construct,
    ) as receipt:
        print(receipt.stem, gate.load(receipt)["measurements"])


if __name__ == "__main__":
    run(Path(sys.argv[1]))
