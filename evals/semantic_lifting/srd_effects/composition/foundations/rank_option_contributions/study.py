"""Independent printed qualification of local capacity and paired skill benefits."""

import csv
import os
from pathlib import Path
import re
import subprocess
import sys
import gate
from semantic_lifting.gold_space import read_gold
from semantic_lifting.rank_option_contributions import compile_contributions, derive
from semantic_lifting.rank_alternatives import rules
from semantic_lifting.reviewed import canonical, digest, require, Review
from ..rank_mastery_worker.study import freeze as baseline, engine
from ..rank_selections.oracle import compare
from ..graph_composition.study import check_programs

here = Path(__file__).resolve().parent
compiler = "semantic_lifting/rank_option_contributions.py"


def freeze():
    return dict(
        baseline(),
        mastery_index=gate.digest(os.environ["OCI"]),
        rank_selection_reader=gate.digest(engine / "src/bin/attacks/selection.rs"),
        rank_skills_reader=gate.digest(engine / "src/bin/attacks/skills.rs"),
    )


def printed(track, page, name):
    text = subprocess.check_output(
        ["pdftotext", "-f", str(page), "-l", str(page), "-raw", os.environ["SRD"], "-"],
        text=True,
    )
    text = " ".join(text.replace("-\n", "").split())
    start = f"{name}. You know one extra cantrip from the {track.title()} spell list."
    require(text.count(start) == 1, "printed option")
    match = re.match(
        r" In addition,[^.]*?your Intelligence \((\w+) or (\w+)\) checks\. The bonus equals your Wisdom modifier \(minimum (?:bonus )?of \+1\)\.",
        text.split(start)[1],
    )
    require(match, "printed check")
    return set(match.groups())


def inspect(effects, groups, skills, profile, tracks):
    expected = {"cleric": (37, "Thaumaturge"), "druid": (42, "Magician")}
    require(
        len(effects) == len(tracks)
        and {e["track"] for e in effects.values()} == tracks,
        "source coverage",
    )
    trace = []
    for key, e in sorted(effects.items()):
        track = e["track"]
        page, name = expected[track]
        group = groups[e["group"]]
        require(
            group["options"][key] == name
            and group["rank"] == 1
            and group["track"] == track,
            "choice origin",
        )
        names = printed(track, page, name)
        check = e["check"]
        require(
            e["allowance"] == dict(amount=1, column="Cantrips")
            and check
            == dict(
                axis="intelligence",
                skills=sorted(k for k, v in skills.items() if v["label"] in names),
                modifier="wisdom",
                minimum=1,
            )
            and len(check["skills"]) == 2,
            "printed benefit",
        )
        options = profile["selection"]["sources"][track]["options"]
        members = sorted(k for k, v in options.items() if v == 0)
        for rank, row in enumerate(profile["tracks"][track]["rows"], 1):
            checks = {k: v["label"] in names for k, v in skills.items()}
            require(
                all((k in check["skills"]) == v for k, v in checks.items()),
                "skill membership",
            )
            trace.append([track, rank, int(row["Cantrips"]) + 1, members, checks])
    return trace


def negatives(graph, profile, groups, skills, effects):
    count = 0
    for option, e in effects.items():
        for concept in [e["group"], e["track"], *e["check"]["skills"]]:
            (i,) = [
                i
                for i, a in enumerate(graph.edges)
                if a["subject"] == option
                and a["object"] == concept
                and a["predicate"] == "uses_concept"
            ]
            edge = graph.edges.pop(i)
            try:
                derive(graph, profile, groups, skills)
            except Review:
                count += 1
            else:
                raise AssertionError(edge)
            finally:
                graph.edges.insert(i, edge)
    return count


def run(out):
    pins = freeze()

    def construct():
        g, u = read_gold(Path(os.environ["GMGRAPH"]).read_bytes(), pins["ranked_graph"])
        profile = gate.load(os.environ["RCPROGRAM"])["ports"]["progression"]
        require(
            gate.digest(os.environ["SKPROGRAM"]) == pins["skills"]
            and gate.digest(os.environ["RCPROGRAM"]) == pins["program"],
            "inputs",
        )
        skills = gate.load(os.environ["SKPROGRAM"])["ports"]["skills"]["skills"]
        groups = rules(g, u, profile)
        with open(os.environ["OCI"]) as f:
            catalog = list(csv.DictReader(f))
        ids = {r["id"] for r in catalog}
        _, spells = compare(
            g,
            profile,
            os.environ["SRD"],
            sorted(r["id"] for r in catalog if r["kind"] == "spell"),
        )
        dev = derive(g, profile, groups, skills, {"cleric"})
        first = inspect(dev, groups, skills, profile, {"cleric"})
        frozen = gate.digest(compiler)
        program = compile_contributions(g, u)
        port = program["ports"]["option_contributions"]
        require(
            port["progression"] == pins["program"]
            and port["alternatives"] == pins["window_program"]
            and port["skills"] == pins["skills"],
            "input drift",
        )
        effects = port["effects"]
        trace = inspect(effects, groups, skills, profile, {"cleric", "druid"})
        require(
            dev.items() <= effects.items()
            and first == [r for r in trace if r[0] == "cleric"],
            "development drift",
        )
        sources = set(effects)
        for e in effects.values():
            sources.update([e["group"], e["track"], *e["check"]["skills"]])
        require(sources <= ids, "catalog join")
        prior, _ = check_programs(
            g, u, gate.load(here.parent / "graph_composition/summary.json")["programs"]
        )
        stats = dict(
            prior=len(prior),
            sources=len(effects),
            ranks=len(trace),
            eligible=sum(len(r[3]) for r in trace),
            checks=sum(len(r[4]) for r in trace),
            controls=len(dev),
            transfer=len(effects) - len(dev),
            refused=negatives(g, profile, groups, skills, effects),
        )
        require(
            stats
            == dict(
                prior=174,
                sources=2,
                ranks=40,
                eligible=360,
                checks=720,
                controls=1,
                transfer=1,
                refused=8,
            ),
            stats,
        )
        require(
            gate.digest(compiler) == frozen
            and freeze() == pins
            and program == compile_contributions(g, u),
            "drift",
        )
        out.mkdir()
        payload = canonical(program)
        result = dict(
            stats=stats,
            sources=sorted(sources),
            compiler=frozen,
            program=digest(payload),
            selection=spells,
            trace=digest(canonical(trace)),
        )
        (out / "program.json").write_bytes(payload)
        (out / "summary.json").write_bytes(canonical(result) + b"\n")
        return stats

    with gate.experiment(
        "h4-rank-option-contributions",
        here / "plan.json",
        here.parent / "rank_mastery_worker/summary.json",
        dict(construction="option_contributions"),
        pins,
        construct=construct,
    ) as receipt:
        print(receipt.stem, gate.load(receipt)["measurements"])


if __name__ == "__main__":
    run(Path(sys.argv[1]).resolve())
