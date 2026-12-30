"""Replay the frozen party and existing worker evidence against a reopened Gold release."""

import csv
import json
import os
import sys
import subprocess
from pathlib import Path
import gate
from semantic_lifting.gold_space import read_gold, project_gold
from semantic_lifting.reviewed import canonical, digest, require, Review
from semantic_lifting.actor_binding import compile_bindings, extend

here = Path(__file__).resolve().parent


def run(out):
    e = os.environ
    bundles = Path(e["AB"])
    crew = Path(e["F"])
    names = [
        "catalog",
        "saves",
        "items",
        "roll_grants",
        "permissions",
        "funding",
        "economy",
        "standard",
    ]
    files = {k: bundles / (k + ".json") for k in names}
    files.update(
        gold=Path(e["GOLD"]),
        party=here.parent / "party/builds.py",
        clauses=here.parent / "party/clauses.txt",
        index=Path(e["BASELINE"]),
        trace=crew / "trace.csv",
        actors=crew / "characters.json",
        population=Path(e["ALL"]) / "proof17/combat.json",
        checks=here.parent / "conditional/expected.sha256",
    )
    pins = {k: gate.digest(v) for k, v in files.items()}

    def construct():
        out.mkdir()
        data = {k: gate.load(files[k]) for k in names}
        raw = files["gold"].read_bytes()
        g, u = read_gold(raw, pins["gold"])
        extend(g)
        original = json.loads(raw)["graph"]["sources"]
        overlay = digest(canonical(g.edges))
        release = project_gold(
            g, u, release=original["release"], overlays=original["overlays"] + [overlay]
        )
        graph, _ = read_gold(release, digest(release))
        result = compile_bindings(graph, data)
        for predicate in (
            "casting_ability_rule",
            "may_master",
            "candidate_from",
            "uses_progression",
        ):
            edge = next(e for e in graph.edges if e["predicate"] == predicate)
            edge["predicate"] = "missing"
            try:
                compile_bindings(graph, data)
            except Review:
                pass
            else:
                raise AssertionError(predicate)
            finally:
                edge["predicate"] = predicate
        result.update(gold=digest(release), pins={k: pins[k] for k in names})
        (out / "projection.gold").write_bytes(release)
        (out / "binding.json").write_bytes(canonical(result))
        party = gate.load(files["actors"])
        rows = list(csv.DictReader(files["trace"].open()))
        entries = [x for x in rows if x["Source screen"]]
        holds = [x for x in entries if x["Source screen"] == "worker hold"]
        for x in holds:
            require(
                any(
                    r["source"] == x["Grant"]
                    for r in result["classes"][x["Gold cited"]]
                ),
                x["Gold cited"],
            )
        total = 0
        for actor in party:
            if actor["master"]:
                spec = result["selection"][actor["job"].lower()]
                require(
                    len(actor["master"]) == spec["limit"]
                    and set(actor["master"])
                    <= {v["name"] for v in spec["allowed"].values()},
                    "mastery",
                )
                total += len(actor["master"])
        require(
            (len(party), len(entries), len(holds), total, len(rows))
            == (12, 64, 6, 11, 988),
            "baseline",
        )
        host = Path(e["U"])
        subprocess.run(
            [sys.executable, str(here / "host.py"), str(out)],
            env=dict(e, PYTHONPATH=os.pathsep.join([str(host), str(host / "src")])),
            cwd=host,
            check=True,
        )
        return dict(
            party=len(party),
            entries=len(entries),
            holds=len(holds),
            permissions=sum(map(len, result["classes"].values())),
            masteries=total,
            rows=len(rows),
        )

    with gate.experiment(
        "h4-actor-binding",
        here / "plan.json",
        here.parent / "conditional/README.md",
        dict(binding="joined"),
        pins,
        construct=construct,
    ) as receipt:
        print(receipt.stem, gate.load(receipt)["measurements"])


if __name__ == "__main__":
    run(Path(sys.argv[1]))
