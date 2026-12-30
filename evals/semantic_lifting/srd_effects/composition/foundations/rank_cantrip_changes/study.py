"""Reconcile the existing tier-zero replacement clauses before worker replay."""

from pathlib import Path
import csv
import os
import re
import subprocess
import sys
import gate
from semantic_lifting.gold_space import project_gold, read_gold
from semantic_lifting.progression import compile_ranks
from semantic_lifting.rank_free_changes import (
    relationship,
    policies,
    compile_free_changes,
)
from semantic_lifting.reviewed import canonical, digest, require, Review
from ..rank_roster.study import freeze as previous
from ..graph_composition.study import check_programs

here = Path(__file__).resolve().parent


def freeze():
    return dict(
        previous(),
        roster_index=gate.digest(os.environ["LCI"]),
        change_compiler=gate.digest("semantic_lifting/rank_changes.py"),
    )


def printed():
    raw = subprocess.check_output(
        ["pdftotext", "-f", "26", "-l", "81", "-raw", os.environ["SRD"], "-"], text=True
    )
    text = " ".join(raw.replace("-\n", "").split())
    pairs = re.findall(
        r"Whenever you (gain a \w+ level|finish a Long Rest), you can replace one of your cantrips (?:from this feature )?with another (?:cantrip of your choice from the (\w+) spell list|(\w+) cantrip of your choice)\.",
        text,
    )
    rules = {}
    for event, left, right in pairs:
        owner = left or right
        require(
            event in ("gain a " + owner + " level", "finish a Long Rest")
            and owner.lower() not in rules,
            "printed disagreement",
        )
        rules[owner.lower()] = dict(
            event="advance" if event.startswith("gain") else "refresh", limit="one"
        )
    require(len(rules) == 6, "printed coverage")
    return rules


def attach(g, port, owners):
    for owner in sorted(owners):
        candidates = []
        for edge in g.edges:
            if edge["predicate"] != "feature_evidence_for" or edge["object"] != owner:
                continue
            key = edge["subject"]
            m = g.nodes[key].get("mechanics", {})
            if {
                "max_replacements",
                "maximum_changes",
                "maximum_replacements",
            } & m.keys() and any(
                g.nodes[t].get("list_tier") == 0
                for t in g.links(key, "uses_concept") | {m.get("source")}
                if isinstance(t, str) and t in g.nodes
            ):
                candidates.append(key)
        require(len(candidates) == 1, (owner, candidates))
        g.edges.append(relationship(g, port, owner, candidates[0]))


def damage(g, port, owners):
    rejected = 0
    for i, e in enumerate(g.edges):
        if e["predicate"] != "selection_free_change":
            continue
        for change in (
            [],
            [dict(e, witness="stale")],
            [dict(e, pool="wrong")],
            [dict(e, event="unknown")],
            [e, e],
        ):
            g.edges[i : i + 1] = change
            try:
                policies(g, port, owners)
            except Review:
                rejected += 1
            else:
                raise AssertionError(e)
            finally:
                g.edges[i : i + len(change)] = [e]
    return rejected


def run(out):
    pins = freeze()

    def construct():
        g, u = read_gold(Path(os.environ["JTG"]).read_bytes(), pins["joining_graph"])
        ranks = compile_ranks(g)
        port = ranks["ports"]["progression"]
        require(digest(canonical(ranks)) == pins["program"], "stale ranking")
        expected = printed()
        owners = expected.keys()
        controls = {"wizard", "cleric"}
        attach(g, port, controls)
        require(
            policies(g, port, controls) == {k: expected[k] for k in controls},
            "controls",
        )
        attach(g, port, owners - controls)
        src = gate.load(os.environ["JTG"])["graph"]["sources"]
        links = [e for e in g.edges if e["predicate"] == "selection_free_change"]
        revision = project_gold(
            g,
            u,
            release=src["release"],
            overlays=src["overlays"] + [digest(canonical(links))],
        )
        g, u = read_gold(revision, digest(revision))
        program = compile_free_changes(g)
        body = program["ports"]["free_changes"]
        require(
            body["progression"] == pins["program"] and body["rules"] == expected,
            "change policies",
        )
        with open(os.environ["LCI"]) as f:
            ids = {row["id"] for row in csv.DictReader(f)}
        affected = sorted({e[k] for e in links for k in ("subject", "object", "pool")})
        require(set(affected) <= ids, "missing catalog source")
        rows, _ = check_programs(
            g, u, gate.load(here.parent / "graph_composition/summary.json")["programs"]
        )
        windows = {}
        growth = 0
        for owner in sorted(owners):
            col = port["selection"]["sources"][owner]["cantrips"]
            counts = [int(row[col]) for row in port["tracks"][owner]["rows"]]
            require(
                len(counts) == 20
                and min(counts) > 0
                and all(y - x in (0, 1) for x, y in zip(counts, counts[1:])),
                "capacity",
            )
            growth += counts[-1] - counts[0]
            windows[owner] = counts
        stats = dict(
            prior=len(rows),
            controls=len(controls),
            transfer=len(owners - controls),
            limits=sum(map(len, windows.values())),
            refresh=sum(
                len(windows[k]) for k, v in expected.items() if v["event"] == "refresh"
            ),
            advance=sum(
                len(windows[k]) - 1
                for k, v in expected.items()
                if v["event"] == "advance"
            ),
            growth=growth,
            refused=damage(g, port, owners),
        )
        require(
            stats
            == dict(
                prior=174,
                controls=2,
                transfer=4,
                limits=120,
                refresh=20,
                advance=95,
                growth=12,
                refused=30,
            )
            and pins == freeze()
            and program == compile_free_changes(g),
            "frozen comparison",
        )
        payload = canonical(program)
        out.mkdir()
        (out / "projection.gold").write_bytes(revision)
        (out / "program.json").write_bytes(payload)
        summary = dict(
            stats=stats,
            revision=digest(revision),
            program=digest(payload),
            sources=affected,
            rules=expected,
        )
        (out / "summary.json").write_bytes(canonical(summary) + b"\n")
        return stats

    with gate.experiment(
        "h4-rank-cantrip-changes",
        here / "plan.json",
        here.parent / "rank_roster/summary.json",
        dict(construction="cantrip_changes"),
        pins,
        construct=construct,
    ) as r:
        print(r.stem, gate.load(r)["measurements"])


if __name__ == "__main__":
    run(Path(sys.argv[1]).resolve())
