"""Seal the dependency-aware grant eligibility in the existing binding manifest."""

from copy import deepcopy
from pathlib import Path
import csv
import os
import sys
import gate
from semantic_lifting.reviewed import canonical, digest, require, Review
from semantic_lifting.rank_eligibility import relationship, windows
from semantic_lifting.rank_funding import compile_funding
from semantic_lifting.progression import compile_ranks
from semantic_lifting.gold_space import read_gold, project_gold
from ..graph_composition.study import check_programs
from ..rank_funding.study import freeze as prior

here = Path(__file__).resolve().parent


def freeze():
    import subprocess

    parent = "063427e41703c9825f2c5dde83f1820336fa4d53"
    cwd = os.environ["E"]
    subprocess.run(
        ["git", "merge-base", "--is-ancestor", parent, "HEAD"], check=True, cwd=cwd
    )
    return dict(
        prior(),
        index=gate.digest(os.environ["GWI"]),
        engine_parent=digest(
            subprocess.check_output(["git", "rev-parse", parent], cwd=cwd)
        ),
        manifest=gate.digest(Path(os.environ["GWBASE"]) / "binding.json"),
        ranked=gate.digest(os.environ["RFPROFILE"]),
    )


def overlay(g, terms, release):
    found = set()
    for edge in list(g.edges):
        if edge["predicate"] != "uses_concept" or edge.get("role") not in terms:
            continue
        key = edge["role"]
        role = terms[key]
        require(
            key not in found
            and g.nodes[edge["subject"]]["mechanics"]["trigger"] == role["trigger"],
            "event mismatch",
        )
        found.add(key)
        (pool,) = release["predicates"][edge["object"]]["accounts"]
        g.edges.append(relationship(g, edge, role["relation"], pool))
    require(found == terms.keys(), "missing review")


def damage(g, p, release):
    dependencies = [e for e in g.edges if e["predicate"] == "activation_dependency"]
    base = dependencies[0]["object"]
    other = next(
        k
        for k, v in release["predicates"].items()
        if "origin" in v
        and "bundle"
        in [
            c["effect"]["kind"]
            for c in release["program"]["ports"]["funding"]["choices"].values()
            if k in c["sources"]
        ]
    )
    count = 0
    for edge in dependencies:
        for obj, key, bad in [
            (edge, "predicate", "unlinked"),
            (edge, "witness", "stale"),
            (edge, "object", "other"),
            (edge, "relation", "unknown"),
            (g.nodes[edge["subject"]], "class_level", 1),
            (g.nodes[edge["subject"]]["mechanics"], "trigger", "unrelated"),
        ]:
            saved = obj[key]
            try:
                obj[key] = bad
                windows(g, p, release)
            except Review:
                count += 1
            else:
                raise AssertionError(key)
            finally:
                obj[key] = saved
    for k, field in ((base, "job"), (other, "origin")):
        copy = deepcopy(release)
        copy["predicates"][k][field] = "Other"
        try:
            windows(g, p, copy)
        except Review:
            count += 1
        else:
            raise AssertionError(field)
    return count


def run(out):
    pins = freeze()

    def construct():
        out.mkdir()
        old = gate.load(os.environ["RFPROFILE"])
        graph, units = read_gold(Path(os.environ["RFG"]).read_bytes(), pins["gold"])
        terms = gate.load(here / "roles.json")
        overlay(graph, terms, old)
        src = gate.load(os.environ["RFG"])["graph"]["sources"]
        raw = project_gold(
            graph,
            units,
            release=src["release"],
            overlays=src["overlays"] + [digest(canonical([terms, pins]))],
        )
        g, u = read_gold(raw, digest(raw))
        rows, _ = check_programs(
            g, u, gate.load(here.parent / "graph_composition/summary.json")["programs"]
        )
        bundle = Path(os.environ["AB"])
        release = compile_funding(
            g,
            rows,
            gate.load(bundle / "economy.json"),
            gate.load(bundle / "standard.json"),
        )
        p = compile_ranks(g)
        require(
            digest(canonical(release)) == pins["ranked"]
            and digest(canonical(p)) == pins["program"],
            "behavior drift",
        )
        selected, holds = windows(g, p, release)
        with open(os.environ["GWI"]) as f:
            catalog = {r["id"]: r for r in csv.DictReader(f)}
        require(
            len(rows) == 174
            and len(holds) == 6
            and old["predicates"].keys() <= catalog.keys()
            and selected
            == {
                "fighter_second_wind": dict(
                    pool="fighter_second_wind_uses", track="fighter", start=1, before=5
                ),
                "orc_adrenaline_rush": dict(pool="orc_adrenaline_rush", origin="Orc"),
            },
            "activation coverage",
        )
        count = damage(g, p, release)
        require(count == 14 and windows(g, p, release) == (selected, holds), "refusals")
        binding = gate.load(Path(os.environ["GWBASE"]) / "binding.json")
        require(
            binding["pins"]["funding"] == pins["ranked"] and "funded" not in binding,
            "stale funding",
        )
        binding.update(funded=selected, funded_gold=digest(raw))
        output = canonical(binding)
        stats = dict(
            sources=len(old["predicates"]),
            held=len(holds),
            control=1,
            transfer=1,
            rejected=count,
            actions=len(rows),
            prior=1,
        )
        require(pins == freeze(), "input drift")
        summary = dict(
            stats=stats,
            revision=digest(raw),
            windows=selected,
            holds=holds,
            binding=digest(output),
            funding=pins["ranked"],
        )
        (out / "binding.json").write_bytes(output)
        (out / "projection.gold").write_bytes(raw)
        (out / "summary.json").write_bytes(canonical(summary) + b"\n")
        return stats

    with gate.experiment(
        "h4-rank-eligibility",
        here / "plan.json",
        here.parent / "rank_funding_worker/summary.json",
        dict(eligibility="window"),
        pins,
        construct=construct,
    ) as r:
        print(r.stem, gate.load(r)["measurements"])


if __name__ == "__main__":
    run(Path(sys.argv[1]).resolve())
