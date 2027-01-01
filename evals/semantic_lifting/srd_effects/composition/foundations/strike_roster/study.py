"""Measure exact roster binding using the already resolved program set."""

import csv
import os
from pathlib import Path
from hashlib import sha256
import subprocess
import sys
from copy import deepcopy
import gate
from semantic_lifting import common_program
from semantic_lifting.reviewed import canonical, digest, require, Review
from semantic_lifting.gold_space import project_gold, read_gold
from ..components.study import spans
from ..components.components import location
from .roster import anchor, project

here = Path(__file__).resolve().parent


def freeze():
    r = Path(os.environ["R"])
    root = Path(os.environ["NWPROOF"])
    f = r / os.environ["F"]
    files = dict(
        catalog=Path(os.environ["NJI"]),
        source=Path(os.environ["SRD"]),
        gold=root / "projection.gold",
        profiles=root / "profiles.json",
        controls=f / "owned_strikes/control.json",
        physical=f / "components/study.py",
        compiler=r / "semantic_lifting/common_program.py",
        reader=r / "semantic_lifting/owned_strikes.py",
        space=r / "semantic_lifting/gold_space.py",
    )
    pins = {k: gate.digest(v) for k, v in files.items()}
    for key, repo, rev in (("engine", "E", "NJENG"), ("buddy", "FCR", "NSBUD")):
        pins[key] = sha256(
            subprocess.check_output(
                ["git", "rev-parse", os.environ[rev] + "^{tree}"], cwd=os.environ[repo]
            )
        ).hexdigest()
    return pins


def run(out):
    pins = freeze()
    prior = here.parent / "strike_worker/summary.json"

    def construct():
        out.mkdir()
        source = Path(os.environ["NWPROOF"]) / "projection.gold"
        g, u = read_gold(source.read_bytes(), pins["gold"])
        catalog = Path(os.environ["NJI"])
        with catalog.open() as stream:
            audited = {
                row["id"]: row
                for row in csv.DictReader(stream)
                if row["related_capability"].startswith("printed attack ")
            }
        rows = gate.load(source.with_name("profiles.json"))
        stats = gate.load(prior)["stats"]
        require(
            len(audited) == 429
            and rows.keys()
            == {
                k
                for k, v in audited.items()
                if v["related_capability"].endswith(" | isolated strike replay")
            },
            "scope",
        )
        controls = gate.load(here.parent / "owned_strikes/control.json")
        roots = {audited[key]["component_owner"] for key in rows}
        require(len(roots) == stats["owners"], "owners")
        values = gate.load(here / "values.json")
        updated = anchor(g, pins["source"], spans(os.environ["SRD"]), values, roots)
        meta = gate.load(source)["graph"]["sources"]
        raw = project_gold(
            updated,
            u,
            release=meta["release"],
            overlays=meta["overlays"] + [digest(canonical(values))],
        )
        graph, units = read_gold(raw, digest(raw))
        before = common_program.compile_all(g, u)
        built, stopped = common_program.compile_all(graph, units)
        require(
            before == (built, stopped) and all(built[k] == v for k, v in rows.items()),
            "prior proof",
        )
        keys = sorted(rows, reverse=os.environ.get("PYTHONHASHSEED") == "93")
        first = {
            k: built[k]
            for k in keys
            if audited[k]["printed_components"].split()[0] in controls
        }
        pilot = project(graph, first)
        require(
            len(first) == 2
            and len(pilot) == 1
            and [(v["ac"], v["hp"]) for v in pilot.values()] == [(14, 13)],
            "skeleton controls",
        )
        frozen = gate.digest(here / "roster.py")
        cards = project(graph, {k: built[k] for k in keys})
        require(
            gate.digest(here / "roster.py") == frozen
            and pilot.items() <= cards.items(),
            "control drift",
        )
        require(
            cards.keys() == roots
            and len({v["at"] for v in cards.values()}) == len(cards),
            "binding",
        )
        refused = 0
        for k in keys:
            require(
                audited[k]["component_owner"]
                == rows[k]["program"]["ports"]["offer"]["profile"]["owner"]
                and audited[k]["printed_components"].split()[0]
                == location(graph.nodes[k]["component_witnesses"][0]),
                "catalog mismatch",
            )
            bad = deepcopy(rows[k])
            bad["program"]["ports"]["offer"]["profile"]["owner"] = next(
                o for o in sorted(roots) if o != audited[k]["component_owner"]
            )
            bad["sha256"] = digest(canonical(bad["program"]))
            try:
                project(graph, {k: bad})
            except Review:
                refused += 1
        require(refused == len(keys), "owner substitution")
        programs = {k: built[k]["program"] for k in keys}
        modes = sum(
            len(p["ports"]["offer"]["profile"]["distances"]) for p in programs.values()
        )
        require(modes == stats["modes"], "mode drift")
        bundle = canonical(
            dict(
                schema="owned-attacks/1",
                source=pins["source"],
                graph=digest(raw),
                actors=cards,
                programs=programs,
            )
        )
        counts = dict(
            compiled=len(keys),
            owners=len(roots),
            verified=len(cards),
            modes=modes,
            held=len(audited) - len(keys),
            transferred=len(keys) - len(first),
            refused=refused,
            preserved=len(built) - len(keys),
            prior_ac=sum(
                bool({"base_ac", "ac"} & g.nodes[k].get("mechanics", {}).keys())
                for k in roots
            ),
            prior_hp=sum("hp" in g.nodes[k].get("mechanics", {}) for k in roots),
        )
        summary = dict(
            stats=counts,
            catalog=pins["catalog"],
            graph=digest(raw),
            bundle=digest(bundle),
            programs=digest(canonical(programs)),
            inputs={
                k: gate.digest(here / k)
                for k in ("roster.py", "study.py", "values.json", "plan.json")
            },
        )
        (out / "projection.gold").write_bytes(raw)
        (out / "owned_attacks.json").write_bytes(bundle)
        (out / "summary.json").write_bytes(canonical(summary) + b"\n")
        return counts

    with gate.experiment(
        "h5-strike-roster",
        here / "plan.json",
        prior,
        dict(binding="roster"),
        pins,
        construct=construct,
    ) as receipt:
        print(receipt.stem, gate.load(receipt)["measurements"])


if __name__ == "__main__":
    run(Path(sys.argv[1]))
