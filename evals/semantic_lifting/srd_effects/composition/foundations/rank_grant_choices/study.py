"""Compare additive award terms to the prior builder and every rank owner."""

from pathlib import Path
import csv
import os
import sys

import gate
from semantic_lifting.first_level import Space
from semantic_lifting.gold_space import project_gold, read_gold
from semantic_lifting.rank_grant_choices import grants, compile_grants, verify_edges
from semantic_lifting.reviewed import canonical, digest, require, Review
from ..graph_composition.study import check_programs

here = Path(__file__).resolve().parent


def freeze():
    return dict(
        gold=gate.digest(os.environ["GKG"]),
        index=gate.digest(os.environ["GKI"]),
        program=gate.digest(os.environ["RCPROGRAM"]),
        book=gate.digest(os.environ["SRD"]),
        option=gate.digest("semantic_lifting/first_level.py"),
        actor=gate.digest("semantic_lifting/first_level_actor.py"),
        allocation=gate.digest(os.environ["SXPROGRAM"]),
        skills=gate.digest(os.environ["SKPROGRAM"]),
        compiler=gate.digest("semantic_lifting/rank_skills.py"),
    )


def compare(g, core, port):
    space = Space(g.nodes)
    require(port["tools"] == space.tools and len(space.tools) == 37, "tool parity")
    names = {s["label"]: k for k, s in core["skills"].items()}
    require(set(space.skills) == names.keys(), "skill parity")
    skills = sorted(names.values())

    def selected(text):
        return sorted(names[label] for label in text.split("|"))

    # Independent reference, including the repeat entries from the progression tables.
    expected = {
        "human_skillful": ("human", "lineage", [(0, 1)], skills),
        "elf_keen_senses": (
            "elf",
            "lineage",
            [(0, 1)],
            selected("Insight|Perception|Survival"),
        ),
        "feat_skilled": (
            "feat_skilled",
            "elective",
            [(0, 3)],
            sorted([*skills, *space.tools]),
        ),
        "barb_primal_skill": (
            "barbarian",
            "award",
            [(3, 1)],
            core["choices"]["barbarian"]["allowed"],
        ),
        "lore_bonus_proficiencies": ("college_of_lore", "award", [(3, 3)], skills),
        "rogue_expertise": ("rogue", "upgrade", [(1, 2), (6, 2)], skills),
        "bard_expertise": ("bard", "upgrade", [(2, 2), (9, 2)], skills),
        "ranger_deft_expertise": ("ranger", "upgrade", [(2, 1)], skills),
        "ranger_expertise": ("ranger", "upgrade", [(9, 2)], skills),
        "wizard_scholar": (
            "wizard",
            "upgrade",
            [(2, 1)],
            selected("Arcana|History|Investigation|Medicine|Nature|Religion"),
        ),
    }
    found = {
        k: (
            v["owner"],
            v["kind"],
            [(a["rank"], a["count"]) for a in v["awards"]],
            v["allowed"],
        )
        for k, v in port["offers"].items()
    }
    require(
        found == expected
        and port["factor"] == 2
        and port["offers"]["feat_skilled"]["repeatable"],
        "grant parity",
    )


def transfer(g, policy, core, branches, port):
    controls = {"human_skillful", "rogue_expertise"}
    others = policy["grants"].keys() - controls
    for key in [None, *sorted(others)]:
        include = controls if key is None else controls | {key}
        subset = dict(policy, grants={k: policy["grants"][k] for k in include})
        _, test = grants(g, subset, core, branches)
        require(
            test["offers"] == {k: port["offers"][k] for k in include}
            and test["tools"] == port["tools"],
            "grant transfer",
        )
    return len(others)


def damage(g, policy, core, branches):
    expected, _ = grants(g, policy, core, branches)
    tested = 0
    for e in g.edges:
        if e["predicate"] not in ("grant_selection", "grant_dimension"):
            continue
        field = "awards" if e["predicate"] == "grant_selection" else "values"
        old = e[field]
        e[field] = None
        try:
            verify_edges(g, expected)
        except Review:
            tested += 1
        else:
            raise AssertionError(e)
        finally:
            e[field] = old
    return tested


def run(out):
    pins = freeze()

    def construct():
        policy = gate.load(here / "roles.json")
        raw = Path(os.environ["GKG"]).read_bytes()
        graph, units = read_gold(raw, pins["gold"])
        core = gate.load(os.environ["SKPROGRAM"])["ports"]["skills"]
        branches = gate.load(os.environ["RCPROGRAM"])["ports"]["progression"][
            "branches"
        ]
        root = graph.nodes[policy["root"]]
        require("grant_policy" not in root, "repeat")
        root["grant_policy"] = policy
        edges, _ = grants(graph, policy, core, branches)
        graph.edges.extend(edges)
        src = gate.load(os.environ["GKG"])["graph"]["sources"]
        revised = project_gold(
            graph,
            units,
            release=src["release"],
            overlays=src["overlays"] + [digest(canonical([policy, pins]))],
        )
        g, u = read_gold(revised, digest(revised))
        action = compile_grants(g)
        port = action["ports"]["grants"]
        require(
            port["skills"] == pins["skills"]
            and core["allocation"] == pins["allocation"]
            and core["progression"] == pins["program"],
            "prior programs",
        )
        with open(os.environ["GKI"]) as f:
            index = {row["id"] for row in csv.DictReader(f)}
        keys = (
            {policy["root"]}
            | {e["object"] for e in edges}
            | {v["owner"] for v in port["offers"].values()}
        )
        require(keys <= index, sorted(keys - index))
        compare(g, core, port)
        rows, _ = check_programs(
            g, u, gate.load(here.parent / "graph_composition/summary.json")["programs"]
        )
        stats = dict(
            prior=len(rows),
            sources=len(port["offers"]),
            occurrences=sum(len(o["awards"]) for o in port["offers"].values()),
            skills=len(core["skills"]),
            tools=len(port["tools"]),
            transfers=transfer(g, policy, core, branches, port),
            invalid=damage(g, policy, core, branches),
        )
        require(
            len(rows) == 174 and pins == freeze() and action == compile_grants(g),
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
            sources=sorted(keys),
        )
        (out / "summary.json").write_bytes(canonical(summary) + b"\n")
        return stats

    with gate.experiment(
        "h4-rank-grant-choices",
        here / "plan.json",
        here.parent / "rank_skill_worker/summary.json",
        dict(construction="compiled"),
        pins,
        construct=construct,
    ) as r:
        print(r.stem, gate.load(r)["measurements"])


if __name__ == "__main__":
    run(Path(sys.argv[1]).resolve())
