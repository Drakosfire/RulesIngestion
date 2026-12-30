"""Compare a collection, its advancement and its conditional additions to print."""

import csv
import os
from pathlib import Path
import subprocess
import sys
import gate
from semantic_lifting.reviewed import canonical, digest, require, Review
from semantic_lifting.gold_space import project_gold, read_gold
from semantic_lifting.progression import compile_ranks
from semantic_lifting.rank_free_changes import compile_free_changes
from semantic_lifting.rank_fixed import compile_fixed
from semantic_lifting.rank_collections import schedules, verify, compile_collections
from ..rank_fixed_worker.study import freeze as previous
from ..rank_selections.source import read
from ..rank_selections.oracle import compare
from ..graph_composition.study import check_programs

here = Path(__file__).resolve().parent


def freeze():
    src = Path(os.environ["E"]) / "src"
    return dict(
        previous(),
        fixed_index=gate.digest(os.environ["BKI"]),
        subset=gate.digest(src / "operations.rs"),
        set_check=gate.digest(src / "bin/attacks/revisions.rs"),
        selection_reader=gate.digest(src / "bin/attacks/selection.rs"),
    )


def oracle(port):
    pdf = os.environ["SRD"]
    heads, lists, classes = read(pdf)
    raw = subprocess.check_output(
        ["pdftotext", "-f", "77", "-l", "82", "-raw", pdf, "-"], text=True
    )
    text = " ".join(raw.replace("-\n", "").split())
    for clause in (
        "It starts with six level 1 Wizard spells of your choice.",
        "Whenever you gain a Wizard level after 1, add two Wizard spells of your choice to your spellbook.",
        "Each of these spells must be of a level for which you have spell slots, as shown in the Wizard Features table.",
        "Level 3: Evocation Savant Choose two Wizard spells from the Evocation school, each of which must be no higher than level 2, and add them to your spellbook for free.",
        "whenever you gain access to a new level of spell slots in this class, you can add one Wizard spell from the Evocation school to your spellbook for free.",
        "The chosen spell must be of a level for which you have spell slots.",
    ):
        require(text.count(clause) == 1, ("printed clause", clause))
    labels = {v: k for k, v in port["selection"]["labels"].items()}
    options = {}
    holds = []
    for title, (tier, school, owners, _) in heads.items():
        if "wizard" not in owners or tier == 0:
            continue
        if lists.get(("wizard", title), ())[:2] != (tier, school):
            holds.append(labels[title])
            continue
        options[labels[title]] = (tier, school)
    windows = []
    src = classes["wizard"]
    prior = 0
    for rank, values in enumerate(src["rows"], 1):
        row = dict(zip(src["columns"], values, strict=True))
        ceiling = sum(
            k.startswith("Spell Slots Level ") and v != "—" for k, v in row.items()
        )
        eligible = sorted(k for k, (tier, _) in options.items() if tier <= ceiling)
        specialty = sorted(k for k in eligible if options[k][1] == "Evocation")
        windows.append(
            dict(
                ceiling=ceiling,
                count=6 if rank == 1 else 2,
                domain=eligible,
                specialty=specialty if rank >= 3 and ceiling > prior else [],
                extra=2 if rank == 3 else int(rank > 3 and ceiling > prior),
                unresolved=rank == 3,
            )
        )
        prior = ceiling
    return windows, sorted(holds)


def corrupt(g, expected):
    refused = 0
    for i, e in enumerate(g.edges):
        if e["predicate"] != "adds_to_collection":
            continue
        for change in (
            [],
            [e, e],
            [dict(e, witness="stale")],
            [dict(e, at=True)],
            [dict(e, track="other")],
            [dict(e, count=0)],
            [dict(e, object="other")],
            [dict(e, allowed=[])],
            [dict(e, trigger="unknown")],
        ):
            g.edges[i : i + 1] = change
            try:
                verify(g, expected)
            except Review:
                refused += 1
            else:
                raise AssertionError(e)
            finally:
                g.edges[i : i + len(change)] = [e]
    return refused


def run(out):
    pins = freeze()

    def construct():
        g, u = read_gold(Path(os.environ["LFG"]).read_bytes(), pins["fixed_graph"])
        port = compile_ranks(g)["ports"]["progression"]
        counts, trace = compare(g, port, os.environ["SRD"], port["selection"]["labels"])
        require(
            trace == gate.load(here.parent / "rank_selections/summary.json")["trace"],
            "printed drift",
        )
        windows, holds = oracle(port)
        profile = port["selection"]["sources"]["wizard"]
        require(sorted(profile["holds"]) == holds, "unresolved options")
        before = gate.digest("semantic_lifting/rank_collections.py")
        base = schedules(g, port, False)
        start, growth = base
        require(
            start["track"] == growth["track"] == "wizard"
            and start["ceiling"] == 1
            and [start["at"], growth["at"]] == [1, 2]
            and [start["trigger"], growth["trigger"]] == ["entry", "advance"],
            "ordinary clock",
        )
        for i, w in enumerate(windows):
            choices = sorted(
                k for k, t in profile["options"].items() if 0 < t <= w["ceiling"]
            )
            require(
                (growth if i else start)["count"] == w["count"]
                and choices == w["domain"],
                "ordinary domain",
            )
        links = schedules(g, port)
        require(links[:2] == base, "base drift")
        first, extra = links[2:]
        require(
            first["at"] == extra["at"] == 3
            and first["count"] == 2
            and first["ceiling"] == 2
            and first["trigger"] == "entry"
            and extra["trigger"] == "higher_tier"
            and extra["count"] == 1
            and extra["optional"]
            and extra["simultaneous"] == "unresolved"
            and first["allowed"] == extra["allowed"],
            "conditional clock",
        )
        for w in windows:
            if w["specialty"]:
                require(
                    [
                        k
                        for k in first["allowed"]
                        if profile["options"][k] <= w["ceiling"]
                    ]
                    == w["specialty"],
                    "filtered options",
                )
        g.edges.extend(links)
        src = gate.load(os.environ["LFG"])["graph"]["sources"]
        revision = project_gold(
            g,
            u,
            release=src["release"],
            overlays=src["overlays"] + [digest(canonical(links))],
        )
        g, u = read_gold(revision, digest(revision))
        result = compile_collections(g)
        require(
            result["ports"]["collections"]["progression"] == pins["program"]
            and digest(canonical(compile_fixed(g))) == pins["fixed_program"]
            and digest(canonical(compile_free_changes(g))) == pins["free_program"],
            "prior artifact",
        )
        rows, _ = check_programs(
            g, u, gate.load(here.parent / "graph_composition/summary.json")["programs"]
        )
        sources = sorted({e["subject"] for e in links} | {start["object"]})
        with open(os.environ["BKI"]) as f:
            ids = {r["id"] for r in csv.DictReader(f)}
        require(set(sources + holds + windows[-1]["domain"]) <= ids, "catalog coverage")
        stats = dict(
            prior=len(rows),
            controls=len(base),
            transfer=len(links) - len(base),
            ranks=len(windows),
            options=sum(len(w["domain"]) for w in windows),
            bonus=sum(len(w["specialty"]) for w in windows),
            refused=corrupt(g, links),
            held=len(holds) + sum(w["unresolved"] for w in windows),
        )
        require(
            stats["prior"] == 174
            and stats["ranks"] == 20
            and stats["options"] == counts["collection"] == 2758
            and stats["refused"] == 36
            and stats["held"] == 3
            and stats["bonus"] > 0
            and len(first["allowed"]) == 31
            and pins == freeze()
            and before == gate.digest("semantic_lifting/rank_collections.py")
            and result == compile_collections(g),
            ("replay", stats),
        )
        out.mkdir()
        body = canonical(result)
        (out / "projection.gold").write_bytes(revision)
        (out / "program.json").write_bytes(body)
        summary = dict(
            stats=stats,
            program=digest(body),
            revision=digest(revision),
            compiler=before,
            sources=sources,
            holds=holds,
            windows=digest(canonical(windows)),
            trace=trace,
        )
        (out / "summary.json").write_bytes(canonical(summary) + b"\n")
        return stats

    with gate.experiment(
        "h4-rank-collections",
        here / "plan.json",
        here.parent / "rank_fixed_worker/summary.json",
        dict(construction="collections"),
        pins,
        construct=construct,
    ) as r:
        print(r.stem, gate.load(r)["measurements"])


if __name__ == "__main__":
    run(Path(sys.argv[1]).resolve())
