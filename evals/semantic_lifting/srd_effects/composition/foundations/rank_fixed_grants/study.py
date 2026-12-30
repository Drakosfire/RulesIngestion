"""Bind fixed additions to earned milestones without consuming list capacity."""

from pathlib import Path
import csv
import os
import re
import subprocess
import sys
import gate
from semantic_lifting.gold_space import project_gold, read_gold
from semantic_lifting.progression import compile_ranks
from semantic_lifting.rank_free_changes import compile_free_changes
from semantic_lifting.reviewed import canonical, digest, require, Review
from semantic_lifting.rank_fixed import compile_fixed, fixed_links, verify, normalized
from ..rank_cantrip_worker.study import freeze as previous
from ..graph_composition.study import check_programs

here = Path(__file__).resolve().parent


def freeze():
    return dict(
        previous(),
        change_index=gate.digest(os.environ["LFI"]),
        domains=gate.digest("semantic_lifting/rank_selections.py"),
        schedule=gate.digest("semantic_lifting/rank_branches.py"),
    )


def enrich(g, u, book):
    # Authored Gold repair. Retain both original page citations and prove
    # that the one existing joined witness covers them exactly.
    key = "warlock_always_prepared"
    proof = "dd283e0f6126fea0e92b3f2c7199855c4fae3a2bb309828a780df6714abcc950"
    a, b = u[proof].replace("'", "’").split(" against the number", 1)
    locators = {
        f"pdf:{book}:{p}:{digest(s.encode())}"
        for p, s in [(71, a), (72, "against the number" + b)]
    }
    require(
        g.links(key, "supported_by") == locators and proof in g.evidence,
        "split witness",
    )
    for edge in g.edges:
        if edge["subject"] == key and edge["predicate"] == "supported_by":
            edge["predicate"] = "located_by"
    g.edges.append(dict(subject=key, predicate="supported_by", object=proof))
    table = g.nodes["devotion_spells"]
    require(
        "mechanics" not in table
        and table["claim"]
        == "At the indicated Paladin levels you always have the listed Oath spells prepared.",
        "unreviewed table",
    )
    table["mechanics"] = dict(
        grant="always_prepared",
        level_basis="paladin_level",
        ordinary_preparation_rule="paladin_always_prepared",
    )


def printed(port, edges):
    raw = subprocess.check_output(
        ["pdftotext", "-f", "26", "-l", "81", "-raw", os.environ["SRD"], "-"], text=True
    )
    text = normalized(" ".join(raw.replace("-\n", "").split()))
    labels = port["selection"]["labels"]
    tables = 0
    for key in sorted({e["subject"] for e in edges}):
        group = [e for e in edges if e["subject"] == key]
        track = group[0]["track"]
        feature = port["branches"][track]["definitions"][group[0]["anchor"]]
        title = normalized(feature["title"])
        start = feature["rank"]
        heading = f"Level {start}: {title} "
        require(text.count(heading) == 1, "printed heading")
        section = re.split(r" Level \d+: ", text.split(heading)[1], maxsplit=1)[0]
        actual = sorted((e["rank"], normalized(labels[e["object"]])) for e in group)
        if "always have the listed spells prepared." in section:
            tables += 1
            header = (
                re.escape(title + " " + track.title()) + r" Level (?:Prepared )?Spells "
            )
            cells = re.split(r"(\d+) ", re.split(header, section)[1])
            expected = [
                (int(rank), name)
                for rank, cell in zip(cells[1::2], cells[2::2])
                for name in cell.strip().split(", ")
            ]
        else:
            (names,) = re.findall(r"always have the (.*?) spells? prepared\.", section)
            expected = [(start, name) for name in names.split(" and ")]
        require(sorted(expected) == actual, (key, expected, actual))
        prefix = f"If another {track.title()} feature gives you spells that you always have prepared, those spells don't count"
        suffix = f"against the number of spells you can prepare with this feature, but those spells otherwise count as {track.title()} spells for you."
        require(
            text.count(prefix) == text.count(suffix) == 1
            and text.index(prefix) < text.index(suffix),
            "capacity text",
        )
    return tables


def damage(g, expected):
    rejected = 0
    for i, e in enumerate(g.edges):
        if e["predicate"] != "grants_outside_limit":
            continue
        for change in (
            [],
            [dict(e, witness="stale")],
            [dict(e, track="wrong")],
            [dict(e, rank=True)],
            [e, e],
        ):
            g.edges[i : i + 1] = change
            try:
                verify(g, expected)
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
        g, u = read_gold(Path(os.environ["LCG"]).read_bytes(), pins["free_graph"])
        port = compile_ranks(g)["ports"]["progression"]
        controls = {"druid_druidic", "life_domain_spells"}
        frozen = gate.digest("semantic_lifting/rank_fixed.py")
        seeds = fixed_links(g, port, controls)
        require(len(seeds) == 11 and printed(port, seeds) == 1, "controls")
        enrich(g, u, pins["book"])
        links = fixed_links(g, port)
        require([e for e in links if e["subject"] in controls] == seeds, "seed drift")
        tables = printed(port, links)
        g.edges.extend(links)
        src = gate.load(os.environ["LCG"])["graph"]["sources"]
        revision = project_gold(
            g,
            u,
            release=src["release"],
            overlays=src["overlays"] + [digest(canonical(links))],
        )
        g, u = read_gold(revision, digest(revision))
        program = compile_fixed(g)
        require(
            program["ports"]["fixed_choices"]["progression"] == pins["program"]
            and digest(canonical(compile_free_changes(g))) == pins["free_program"],
            "change policies",
        )
        with open(os.environ["LFI"]) as f:
            ids = {row["id"] for row in csv.DictReader(f)}
        affected = sorted(
            {e[k] for e in links for k in ("subject", "object", "policy")}
        )
        require(set(affected) <= ids, ("missing catalog source", set(affected) - ids))
        rows, _ = check_programs(
            g, u, gate.load(here.parent / "graph_composition/summary.json")["programs"]
        )
        total = len({e["subject"] for e in links})
        stats = dict(
            prior=len(rows),
            controls=len(controls),
            transfer=total - len(controls),
            direct=total - tables,
            tables=tables,
            links=len(links),
            refused=damage(g, links),
            overlap=len(links) - len({e["object"] for e in links}),
        )
        require(
            stats
            == dict(
                prior=174,
                controls=2,
                transfer=8,
                direct=6,
                tables=4,
                links=47,
                refused=235,
                overlap=2,
            )
            and pins == freeze()
            and program == compile_fixed(g)
            and frozen == gate.digest("semantic_lifting/rank_fixed.py"),
            ("frozen comparison", stats),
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
            compiler=frozen,
        )
        (out / "summary.json").write_bytes(canonical(summary) + b"\n")
        return stats

    with gate.experiment(
        "h4-rank-fixed-grants",
        here / "plan.json",
        here.parent / "rank_cantrip_worker/summary.json",
        dict(construction="fixed_grants"),
        pins,
        construct=construct,
    ) as r:
        print(r.stem, gate.load(r)["measurements"])


if __name__ == "__main__":
    run(Path(sys.argv[1]).resolve())
