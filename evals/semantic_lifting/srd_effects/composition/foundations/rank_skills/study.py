"""Reconcile source-based training against the independent level-one witnesses."""

import csv
from itertools import combinations
import os
from pathlib import Path
import sys

import gate
from semantic_lifting.gold_space import read_gold, project_gold
from semantic_lifting.rank_skills import facts, compile_skills, sole
from semantic_lifting.reviewed import canonical, digest, require, Review
from semantic_lifting.first_level_actor import SKILLS
from semantic_lifting.first_level import skill_domain, Space
from semantic_lifting.srd_program import Slice, one
from ..graph_composition.study import check_programs

here = Path(__file__).resolve().parent


def freeze():
    return dict(
        gold=gate.digest(os.environ["SKG"]),
        index=gate.digest(os.environ["SKI"]),
        program=gate.digest(os.environ["RCPROGRAM"]),
        book=gate.digest(os.environ["SRD"]),
        option=gate.digest("semantic_lifting/first_level.py"),
        actor=gate.digest("semantic_lifting/first_level_actor.py"),
        allocation=gate.digest(os.environ["SXPROGRAM"]),
    )


def bind_anchors(g, policy):
    # Reuse the already frozen physical source audit for direct PDF references.
    from ..source_locators.recover import verify
    import subprocess

    ref = gate.load(here.parent / "source_locators/plan.json")["freeze"]
    require(
        gate.digest(os.environ["CLAIMS"]) == ref["claims"]
        and gate.digest(os.environ["SRD"]) == ref["source"],
        "physical reference",
    )
    claims = gate.load(os.environ["CLAIMS"])
    member = {
        (c["node"]["id"], e["evidence_id"])
        for c in claims["claims"]
        for e in c["support"]
    }

    def read(page):
        return subprocess.check_output(
            [
                "pdftotext",
                "-f",
                str(page),
                "-l",
                str(page),
                "-raw",
                os.environ["SRD"],
                "-",
            ],
            text=True,
        )

    anchors = {}
    for k in policy.values():
        for key in sorted(g.links(k, "supported_by") - g.evidence.keys()):
            require((k, key) in member, "different subject")
            verify(key, claims["evidence"][key], ref["source"], read)
            anchors.setdefault(k, []).append(key)
    policy["anchors"] = anchors


def attach(g, policy, alloc, tracks):
    # Existing first-level reader is a comparator only. Qualify the reviewed
    # option lists against the exact cited rows before publishing any offers.
    root = policy["root"]
    require("skill_policy" not in g.nodes[root], "repeat")
    g.nodes[root]["skill_policy"] = policy
    for k, items in sorted(gate.load(here / "offers.json").items()):
        table = one(g.links(k, "entry_traits"), "owner")
        row = sole(
            [r for r in g.nodes[table]["rows"] if r[0] == policy["heading"]], "row"
        )
        count, *labels = items
        g.edges.append(
            dict(
                subject=table,
                predicate="skill_offer",
                object=k,
                count=count,
                allowed=labels,
                row=digest(canonical(row)),
            )
        )
    edges, _ = facts(g, policy, tracks, alloc)
    g.edges.extend(edges)


def compare(g, port):
    space = Space(g.nodes)
    labels = {v["label"]: k for k, v in port["skills"].items()}
    require(
        len(labels) == len(space.skills) == 18
        and {v["label"]: v["axis"][:3].upper() for v in port["skills"].values()}
        == {s: k for k, group in SKILLS.items() for s in group.split("|")},
        "skill map",
    )
    require(len(port["choices"]) == 12 and len(port["fixed"]) == 4, "grant coverage")
    fixed = {}
    for k in space.origins.values():
        b = g.nodes[k]
        names = b.get("skills") or b["mechanics"]["skills"]
        fixed[k] = sorted(labels[n] for n in names)
    require(fixed == port["fixed"], "fixed skills")
    totals = {}
    for k, group in port["choices"].items():
        text = dict(g.nodes[group["source"]]["rows"])["Skill Proficiencies"]
        count, names = skill_domain(text, space.skills)
        expected = set(combinations(sorted(labels[s] for s in names), count))
        actual = set(combinations(group["allowed"], group["count"]))
        require(actual == expected and count == group["count"], "choice domain")
        overlap = sum(
            bool(set(p).intersection(v)) for p in actual for v in fixed.values()
        )
        totals[k] = dict(choices=len(actual) * len(fixed), overlaps=overlap)
    return totals


def transfer(g, policy, alloc, port):
    pair = {"fighter", "wizard"}
    others = port["choices"].keys() - pair
    for extra in [None, *sorted(others)]:
        include = pair if extra is None else pair | {extra}
        sub = Slice(
            g.nodes,
            [
                e
                for e in g.edges
                if e["predicate"] != "skill_offer" or e["object"] in include
            ],
            g.evidence,
        )
        _, part = facts(sub, policy, include, alloc)
        require(
            part
            == dict(
                choices={k: port["choices"][k] for k in include},
                **{k: port[k] for k in ("skills", "limit", "fixed")},
            ),
            "transfer",
        )
    return len(others)


def damage(g, policy, alloc, tracks):
    checked = 0
    for e in g.edges:
        if e["predicate"] not in {"skill_offer", "skill_source"}:
            continue
        field = "count" if e["predicate"] == "skill_offer" else "witness"
        old = e[field]
        e[field] = 0 if field == "count" else "missing"
        try:
            edges, _ = facts(g, policy, tracks, alloc)
            require(
                sorted(map(canonical, edges))
                == sorted(
                    canonical(v) for v in g.edges if v["predicate"] == "skill_source"
                ),
                "drift",
            )
        except Review:
            checked += 1
        else:
            raise AssertionError(e)
        finally:
            e[field] = old
    return checked


def run(out):
    pins = freeze()

    def construct():
        policy = gate.load(here / "roles.json")
        raw = Path(os.environ["SKG"]).read_bytes()
        graph, units = read_gold(raw, pins["gold"])
        alloc = gate.load(os.environ["SXPROGRAM"])["ports"]["allocation"]
        tracks = gate.load(os.environ["RCPROGRAM"])["ports"]["progression"]["tracks"]
        bind_anchors(graph, policy)
        attach(graph, policy, alloc, tracks)
        src = gate.load(os.environ["SKG"])["graph"]["sources"]
        revised = project_gold(
            graph,
            units,
            release=src["release"],
            overlays=src["overlays"]
            + [digest(canonical([policy, pins, gate.load(here / "offers.json")]))],
        )
        g, u = read_gold(revised, digest(revised))
        action = compile_skills(g)
        port = action["ports"]["skills"]
        require(
            port["allocation"] == pins["allocation"]
            and port["progression"] == pins["program"],
            "previous programs",
        )
        with open(os.environ["SKI"]) as f:
            index = {r["id"] for r in csv.DictReader(f)}
        keys = (
            set(port["choices"])
            | set(port["fixed"])
            | set(port["skills"])
            | {e["object"] for e in g.edges if e["predicate"] == "skill_source"}
        )
        require(keys <= index, sorted(keys - index))
        rows, _ = check_programs(
            g, u, gate.load(here.parent / "graph_composition/summary.json")["programs"]
        )
        counts = compare(g, port)
        stats = dict(
            prior=len(rows),
            axes=len(port["skills"]),
            owners=len(counts),
            fixed=len(port["fixed"]),
            transfers=transfer(g, policy, alloc, port),
            invalid=damage(g, policy, alloc, tracks),
            **{
                key: sum(row[key] for row in counts.values())
                for key in ("choices", "overlaps")
            },
        )
        require(
            len(rows) == 174 and pins == freeze() and action == compile_skills(g),
            "frozen comparison",
        )
        payload = canonical(action)
        summary = dict(
            stats=stats,
            tracks=counts,
            revision=digest(revised),
            program=digest(payload),
            sources=sorted(keys),
        )
        out.mkdir()
        (out / "projection.gold").write_bytes(revised)
        (out / "program.json").write_bytes(payload)
        (out / "summary.json").write_bytes(canonical(summary) + b"\n")
        return stats

    with gate.experiment(
        "h4-rank-skills",
        here / "plan.json",
        here.parent / "rank_score_worker/summary.json",
        dict(construction="compiled"),
        pins,
        construct=construct,
    ) as r:
        print(r.stem, gate.load(r)["measurements"])


if __name__ == "__main__":
    run(Path(sys.argv[1]).resolve())
