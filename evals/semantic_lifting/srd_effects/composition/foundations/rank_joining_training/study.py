"""Check later-track training against the twelve printed entry paragraphs."""

import csv
import os
from pathlib import Path
import re
import subprocess
import sys

import gate
from semantic_lifting.first_level import Space, skill_domain
from semantic_lifting.gold_space import project_gold, read_gold
from semantic_lifting.rank_advances import compile_advances
from semantic_lifting.rank_joining import bind, verify, compile_joining
from semantic_lifting.reviewed import canonical, digest, require, Review
from ..graph_composition.study import check_programs
from ..rank_mixed_history.study import freeze as previous

here = Path(__file__).resolve().parent


def freeze():
    return dict(
        previous(),
        history_index=gate.digest(os.environ["JTI"]),
        grant_compiler=gate.digest("semantic_lifting/rank_grant_choices.py"),
    )


def reference(g, core):
    raw = subprocess.check_output(
        ["pdftotext", "-f", "26", "-l", "81", "-raw", os.environ["SRD"], "-"], text=True
    )
    entries = re.findall(
        r"As a Multiclass Character • (.*?) •", " ".join(raw.replace("-\n", "").split())
    )
    space = Space(g.nodes)
    expected = {}
    for paragraph in entries:
        owner = re.search(r"Core (\w+) Traits table", paragraph)[1].lower()
        require(owner not in expected and owner in core["choices"], "unexpected class")
        groups = []
        if "skill" in paragraph:
            require("one skill of your choice" in paragraph, "skill count")
            names = space.skills
            if "skill list" in paragraph:
                require(owner.title() + "’s skill list" in paragraph, "skill owner")
                table = core["choices"][owner]["source"]
                _, names = skill_domain(
                    dict(g.nodes[table]["rows"])["Skill Proficiencies"], space.skills
                )
            groups.append((False, sorted(names)))
        if "Musical Instrument" in paragraph:
            require(
                "one Musical Instrument of your choice" in paragraph, "instrument count"
            )
            groups.append(
                (
                    False,
                    sorted(
                        "Bagpipes Drum Dulcimer Flute Horn Lute Lyre Shawm Viol".split()
                        + ["Pan Flute"]
                    ),
                )
            )
        if "Thieves’ Tools" in paragraph:
            groups.append((True, ["Thieves' Tools"]))
        require(
            paragraph.count("proficiency")
            == len(groups) + int("Martial weapons" in paragraph),
            "unreviewed training",
        )
        expected[owner] = sorted(groups)
    require(
        len(expected) == 12 and set(expected) == core["choices"].keys(),
        "entry population",
    )
    return expected


def compare(g, core, grants, port):
    names = {k: v["label"] for k, v in core["skills"].items()} | grants["tools"]
    actual = {k: [] for k in port["sources"]}
    for row in port["offers"].values():
        require(
            row["awards"] == [dict(rank=1, count=1)]
            and row["owner"] == port["sources"][row["track"]],
            "award",
        )
        actual[row["track"]].append(
            (row["fixed"], sorted(names[k] for k in row["allowed"]))
        )
    require(
        {k: sorted(v) for k, v in actual.items()} == reference(g, core),
        "print mismatch",
    )


def transfer(g, core, grants, roles, port):
    controls = {"bard", "rogue"}
    others = port["sources"].keys() - controls
    for key in [None, *sorted(others)]:
        owners = controls if key is None else controls | {key}
        subset = dict(core, choices={k: core["choices"][k] for k in owners})
        sources = {k: port["sources"][k] for k in owners}
        _, probe = bind(g, subset, grants, {k: roles[k] for k in sources.values()})
        require(
            probe
            == dict(
                sources=sources,
                offers={
                    k: v for k, v in port["offers"].items() if v["track"] in owners
                },
            ),
            "transfer",
        )
    return len(others)


def damage(g, core, grants):
    n = 0
    for i, e in enumerate(g.edges):
        if e["predicate"] not in ("joining_scope", "joining_domain"):
            continue
        for mutation in (None, dict(e, object="drift")):
            g.edges[i : i + 1] = [] if mutation is None else [mutation]
            try:
                verify(g, core, grants)
            except Review:
                n += 1
            else:
                raise AssertionError(e)
            finally:
                g.edges[i : i + int(mutation is not None)] = [e]
    return n


def run(out):
    pins = freeze()

    def construct():
        roles = gate.load(here / "roles.json")
        graph, units = read_gold(Path(os.environ["HDG"]).read_bytes(), pins["history"])
        core = gate.load(os.environ["SKPROGRAM"])["ports"]["skills"]
        grants = gate.load(os.environ["GKPROGRAM"])["ports"]["grants"]
        edges, _ = bind(graph, core, grants, roles)
        graph.edges.extend(edges)
        src = gate.load(os.environ["HDG"])["graph"]["sources"]
        revised = project_gold(
            graph,
            units,
            release=src["release"],
            overlays=src["overlays"] + [digest(canonical([roles, pins]))],
        )
        g, u = read_gold(revised, digest(revised))
        action = compile_joining(g)
        port = action["ports"]["joining"]
        require(
            port["grants"] == pins["grants"]
            and digest(canonical(compile_advances(g))) == pins["compiled"],
            "prior programs",
        )
        with open(os.environ["JTI"]) as stream:
            keys = {r["id"] for r in csv.DictReader(stream)}
        links = {e[k] for e in edges for k in ("subject", "object")}
        require(links <= keys, sorted(links - keys))
        compare(g, core, grants, port)
        rows, _ = check_programs(
            g, u, gate.load(here.parent / "graph_composition/summary.json")["programs"]
        )
        stats = dict(
            prior=len(rows),
            tracks=len(port["sources"]),
            offers=len(port["offers"]),
            choices=sum(len(o["allowed"]) for o in port["offers"].values()),
            controls=2,
            transfer=transfer(g, core, grants, roles, port),
            refused=damage(g, core, grants),
        )
        require(
            len(rows) == 174 and pins == freeze() and action == compile_joining(g),
            "frozen comparison",
        )
        payload = canonical(action)
        out.mkdir()
        (out / "projection.gold").write_bytes(revised)
        (out / "program.json").write_bytes(payload)
        summary = dict(
            stats=stats,
            revision=digest(revised),
            program=digest(payload),
            sources=sorted(links),
        )
        (out / "summary.json").write_bytes(canonical(summary) + b"\n")
        return stats

    with gate.experiment(
        "h4-rank-joining-training",
        here / "plan.json",
        here.parent / "rank_mixed_history/summary.json",
        dict(construction="joining_training"),
        pins,
        construct=construct,
    ) as r:
        print(r.stem, gate.load(r)["measurements"])


if __name__ == "__main__":
    run(Path(sys.argv[1]).resolve())
