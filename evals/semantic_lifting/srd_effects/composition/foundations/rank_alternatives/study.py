"""Earned alternatives from the existing graph. Check independently against print."""

from pathlib import Path
import csv
import os
import re
import subprocess
import sys
import gate
from semantic_lifting.gold_space import read_gold
from semantic_lifting.progression import compile_ranks
from semantic_lifting.rank_alternatives import rules, compile_alternatives
from semantic_lifting.rank_collections import compile_collections
from semantic_lifting.reviewed import canonical, digest, require, Review
from ..rank_observed_collections.study import freeze as baseline
from ..graph_composition.study import check_programs

here = Path(__file__).resolve().parent
compiler = "semantic_lifting/rank_alternatives.py"


def freeze():
    return dict(baseline(), observations_index=gate.digest(os.environ["FCOI"]))


def printed(graph, units, port, groups):
    # Compare the bounded print controls only. The compiler has no page map.
    by_track = {}
    for track, page in (("cleric", 37), ("druid", 42)):
        raw = subprocess.check_output(
            [
                "pdftotext",
                "-f",
                str(page),
                "-l",
                str(page + 1),
                "-raw",
                os.environ["SRD"],
                "-",
            ],
            text=True,
        )
        by_track[track] = " ".join(raw.replace("-\n", "").split())
    observed = []
    for key, row in groups.items():
        track = row["track"]
        text = by_track[track]
        definitions = port["branches"][track]["definitions"]

        def section(rank, anchor):
            heading = definitions[anchor]["title"]
            start = f"Level {rank}: {heading} "
            require(text.count(start) == 1, ("heading", start))
            return heading, re.split(r" Level \d+: ", text.split(start)[1], maxsplit=1)[
                0
            ]

        title, body = section(row["rank"], row["anchor"])
        require(
            "one of the following" in body
            and row["count"] == 1
            and len(row["options"]) == 2,
            "printed choice",
        )
        names = sorted(row["options"].values())
        for label in names:
            require(label + ". " in body, ("option", label))
        later = set()
        for child, condition in row["consequences"].items():
            _, content = section(condition["rank"], condition["anchor"])
            label = row["options"][condition["option"]]
            (ref,) = graph.links(child, "supported_by")
            require(
                f"The option you chose for {title} grows" in content
                and label + ". " in content
                and units[ref].startswith(label + ". "),
                ("printed requirement", child),
            )
            later.add((label, condition["rank"]))
        observed.append((track, title, row["rank"], names, sorted(later)))
    return sorted(observed)


def faults(g, u, port, groups):
    count = 0

    def reject(db, key, replacement):
        old = db[key]
        db[key] = replacement
        try:
            rules(g, u, port)
        except Review:
            return 1
        finally:
            db[key] = old
        raise AssertionError(key)

    for key, row in groups.items():
        m = g.nodes[key]["mechanics"]
        count += reject(m, "pick_count", True)
        first, second = m["options"]
        count += reject(m, "options", [second, second])
        count += reject(m, "options", [first, key])
        for child in m["options"]:
            count += reject(g.nodes[child], "class_level", row["rank"] + 1)
            (ref,) = g.links(child, "supported_by")
            count += reject(u, ref, "")
        for child in row["consequences"]:
            count += reject(g.nodes[child]["mechanics"], "requires_choice", key)
            other = next(
                x
                for v in groups.values()
                if v["owner"] != row["owner"]
                for x in v["options"]
            )
            count += reject(g.nodes[child]["mechanics"], "requires_choice", other)
    return count


def run(out):
    pins = freeze()

    def construct():
        g, u = read_gold(Path(os.environ["BKG"]).read_bytes(), pins["collection_graph"])
        ranks = compile_ranks(g)
        port = ranks["ports"]["progression"]
        frozen = gate.digest(compiler)
        control = rules(g, u, port, {"cleric"})
        first = printed(g, u, port, control)
        program = compile_alternatives(g, u)
        groups = program["ports"]["alternatives"]["groups"]
        require(
            control == {k: v for k, v in groups.items() if v["track"] == "cleric"},
            "control drift",
        )
        all_rows = printed(g, u, port, groups)
        require(
            len(first) == 2
            and [r[2] for r in sorted(all_rows, key=lambda x: x[2])] == [1, 1, 7, 7]
            and sorted(n for *_, up in all_rows for _, n in up) == [14, 14, 15, 15],
            "print count",
        )
        require(
            digest(canonical(ranks)) == pins["program"]
            and digest(canonical(compile_collections(g))) == pins["collection_program"],
            "regression",
        )
        with open(os.environ["FCOI"]) as f:
            index = {r["id"]: r for r in csv.DictReader(f)}
        sources = []
        for key, v in groups.items():
            for item in [key, *v["options"], *v["consequences"]]:
                require(
                    index[item]["definition_owner"] == v["owner"], "wrong catalog owner"
                )
                sources.append(item)
        rows, _ = check_programs(
            g, u, gate.load(here.parent / "graph_composition/summary.json")["programs"]
        )
        stats = dict(
            prior=len(rows),
            controls=len(first),
            transfer=len(groups) - len(first),
            groups=len(groups),
            options=sum(len(v["options"]) for v in groups.values()),
            upgrades=sum(len(v["consequences"]) for v in groups.values()),
            refused=faults(g, u, port, groups),
        )
        require(
            stats
            == dict(
                prior=174,
                controls=2,
                transfer=2,
                groups=4,
                options=8,
                upgrades=4,
                refused=36,
            )
            and program == compile_alternatives(g, u)
            and gate.digest(compiler) == frozen
            and freeze() == pins,
            ("coverage", stats),
        )
        out.mkdir()
        payload = canonical(program)
        (out / "program.json").write_bytes(payload)
        (out / "summary.json").write_bytes(
            canonical(
                dict(
                    stats=stats,
                    compiler=frozen,
                    sources=sorted(sources),
                    program=digest(payload),
                    printed=digest(canonical(all_rows)),
                )
            )
            + b"\n"
        )
        return stats

    with gate.experiment(
        "h4-rank-alternatives",
        here / "plan.json",
        here.parent / "rank_observed_collections/summary.json",
        dict(construction="feature_alternatives"),
        pins,
        construct=construct,
    ) as receipt:
        print(receipt.stem, gate.load(receipt)["measurements"])


if __name__ == "__main__":
    run(Path(sys.argv[1]).resolve())
