"""Prove source-specific alternative replacement windows against the earned schedule."""

from copy import deepcopy
from pathlib import Path
import csv
import os
import subprocess
import sys
import gate
from semantic_lifting.gold_space import read_gold
from semantic_lifting.rank_alternatives import rules, compile_alternatives
from semantic_lifting.progression import compile_ranks
from semantic_lifting.reviewed import canonical, digest, require, Review
from ..rank_alternative_worker.study import freeze as baseline, readers
from ..graph_composition.study import check_programs

here = Path(__file__).resolve().parent
compiler = "semantic_lifting/rank_alternatives.py"


def freeze():
    pins = baseline()
    pins["alternative_compiler"] = digest(
        subprocess.check_output(["git", "show", "4918707:" + compiler])
    )
    before = readers()
    return dict(
        pins,
        feature_index=gate.digest(os.environ["HTINDEX"]),
        alternative_reader=before["attacks/alternatives.rs"],
        alternative_rank=before["attacks/progression.rs"],
        alternative_dispatcher=before["attacks.rs"],
    )


def printed(port, groups):
    raw = subprocess.check_output(
        ["pdftotext", "-f", "61", "-l", "61", "-raw", os.environ["SRD"], "-"], text=True
    )
    text = " ".join(raw.replace("-\n", "").replace("’", "'").split())
    # Expectations below are independent controls, never inputs to lowering.
    expected = {
        3: ("Hunter's Prey", {"Colossus Slayer", "Horde Breaker"}),
        7: ("Defensive Tactics", {"Escape the Horde", "Multiattack Defense"}),
    }
    for group in groups.values():
        rank = group["rank"]
        title, options = expected[rank]
        start = f"Level {rank}: {title} "
        require(text.count(start) == 1, "printed heading")
        body = text.split(start)[1].split(" Level ")[0]
        heading = port["branches"][group["track"]]["definitions"][group["anchor"]][
            "title"
        ]
        require(
            heading.replace("’", "'") == title
            and group["owner"] == "hunter"
            and group["track"] == "ranger"
            and group["count"] == 1
            and set(group["options"].values()) == options
            and all(t + ". " in body for t in options)
            and "one of the following feature options" in body
            and "finish a Short or Long Rest" in body
            and "replace the chosen option with the other one" in body
            and group["replace"]
            == {"finish_short_rest": "short_rest", "finish_long_rest": "long_rest"},
            ("printed contrast", rank),
        )


def negatives(g, u, port, groups):
    count = 0
    for key, group in groups.items():
        old = g.nodes[key]["mechanics"]
        events = old["replace_events"]
        for fields in [
            dict(choice_count=True),
            dict(choice_count=2),
            dict(pick_count=1),
            dict(options=[]),
            dict(replace_events=[]),
            dict(replace_events=events[:1]),
            dict(replace_events=events * 2),
            dict(replace_events=["refresh"]),
            dict(replace_events=[None]),
            dict(replace_events=["finish_unknown", *events]),
        ]:
            g.nodes[key]["mechanics"] = dict(old, **fields)
            try:
                rules(g, u, port)
            except Review:
                count += 1
            else:
                raise AssertionError((key, fields))
            finally:
                g.nodes[key]["mechanics"] = old
        for item in group["replace"].values():
            ref = sorted(g.links(item, "supported_by"))[0]
            text = u[ref]
            u[ref] = ""
            try:
                rules(g, u, port)
            except Review:
                count += 1
            else:
                raise AssertionError(item)
            finally:
                u[ref] = text
    return count


def run(out):
    pins = freeze()

    def construct():
        g, u = read_gold(Path(os.environ["BKG"]).read_bytes(), pins["collection_graph"])
        ranks = compile_ranks(g)
        require(digest(canonical(ranks)) == pins["program"], "rank drift")
        port = ranks["ports"]["progression"]
        earlier = gate.load(os.environ["FCPROGRAM"])["ports"]["alternatives"]["groups"]
        scope = deepcopy(port)
        headings = scope["branches"]["ranger"]["definitions"]
        scope["branches"]["ranger"]["definitions"] = {
            k: v for k, v in headings.items() if v["rank"] <= 3
        }
        control = rules(g, u, scope, {"ranger"})
        require(len(control) == 1, "control")
        printed(port, control)
        frozen = gate.digest(compiler)
        program = compile_alternatives(g, u)
        groups = program["ports"]["alternatives"]["groups"]
        new = {k: v for k, v in groups.items() if "replace" in v}
        require(
            {k: v for k, v in groups.items() if k not in new} == earlier
            and all(new.get(k) == v for k, v in control.items())
            and sorted(v["rank"] for v in new.values()) == [3, 7],
            "fixed choices",
        )
        require(
            set(new)
            == {
                k
                for k, v in g.nodes.items()
                if "replace_events" in v.get("mechanics", {})
            },
            "population",
        )
        printed(port, new)
        with open(os.environ["HTINDEX"]) as f:
            index = {v["id"]: v for v in csv.DictReader(f)}
        sources = []
        for k, row in new.items():
            for ref in [k, *row["options"]]:
                require(index[ref]["definition_owner"] == row["owner"], "catalog owner")
                sources.append(ref)
        rows, _ = check_programs(
            g, u, gate.load(here.parent / "graph_composition/summary.json")["programs"]
        )
        stats = dict(
            prior=len(rows),
            preserved=len(earlier),
            controls=len(control),
            transfer=len(new) - len(control),
            windows=sum(len(v["replace"]) for v in new.values()),
            options=sum(len(v["options"]) for v in new.values()),
            sources=len(set(sources)),
            refused=negatives(g, u, port, new),
        )
        require(
            stats
            == dict(
                prior=174,
                preserved=4,
                controls=1,
                transfer=1,
                windows=4,
                options=4,
                sources=6,
                refused=24,
            )
            and compile_alternatives(g, u) == program
            and gate.digest(compiler) == frozen
            and freeze() == pins,
            ("coverage", stats),
        )
        out.mkdir()
        payload = canonical(program)
        result = dict(
            stats=stats,
            program=digest(payload),
            compiler=frozen,
            sources=sorted(sources),
        )
        (out / "program.json").write_bytes(payload)
        (out / "summary.json").write_bytes(canonical(result) + b"\n")
        return stats

    with gate.experiment(
        "h4-rank-alternative-changes",
        here / "plan.json",
        here.parent / "rank_alternative_worker/summary.json",
        dict(construction="alternative_changes"),
        pins,
        construct=construct,
    ) as receipt:
        print(receipt.stem, gate.load(receipt)["measurements"])


if __name__ == "__main__":
    run(Path(sys.argv[1]).resolve())
