"""Compose two existing sealed programs and verify the joined source before replay."""

import csv
import os
from pathlib import Path
import sys
import gate
from semantic_lifting.gold_space import read_gold
from semantic_lifting.progression import compile_ranks
from semantic_lifting.rank_advances import compile_advances
from semantic_lifting.reviewed import require, canonical, digest
from ..graph_composition.study import check_programs
from ..rank_entry_worker.study import worker_replay
from ..rank_growth.oracle import printed
from ..rank_advance_worker.study import freeze as prior

here = Path(__file__).resolve().parent
host = Path(os.environ["HDHOST"])


def freeze():
    return dict(
        prior(),
        history=gate.digest(os.environ["HDG"]),
        catalog=gate.digest(os.environ["HDI"]),
        growth=gate.digest("semantic_lifting/rank_growth.py"),
    )


def compilation(pins):
    g, units = read_gold(Path(os.environ["HDG"]).read_bytes(), pins["history"])
    ranks = compile_ranks(g)
    require(
        digest(canonical(ranks)) == pins["program"]
        and digest(canonical(compile_advances(g))) == pins["compiled"],
        "release drift",
    )
    config = ranks["ports"]["progression"]["growth"]
    values = printed(os.environ["SRD"])
    require(
        {k: (v["initial"], v["fixed"]) for k, v in config["sources"].items()} == values,
        "printed values",
    )
    links = [e for e in g.edges if e["predicate"] == "growth_basis"]
    roots = {e["object"] for e in links}
    with open(os.environ["HDI"]) as stream:
        index = {r["id"] for r in csv.DictReader(stream)}
    require(
        len(roots) == 8 and roots <= index and set(values) <= index, "source coverage"
    )
    body, _ = check_programs(
        g, units, gate.load(here.parent / "graph_composition/summary.json")["programs"]
    )
    require(len(body) == 174, "action coverage")
    return values, sorted(roots)


def run(out):
    pins = freeze()

    def construct():
        require(__debug__ and not os.getenv("PYTHONOPTIMIZE"), "assertions required")
        directory = host / "apps/live_control_server/services"
        require(
            gate.digest(directory / "attack_worker.py") == pins["adapter"]
            and gate.digest(directory / "attack_bundle/advances.json")
            == pins["compiled"],
            "host drift",
        )
        values, sources = compilation(pins)
        out.mkdir()
        (out / "reference.json").write_bytes(canonical(values))
        engine = Path(os.environ["E"])

        def readers():
            return {
                name: gate.digest(engine / "src/bin/attacks" / name)
                for name in ["growth.rs", "advances.rs", "progression.rs"]
            }

        before = readers()
        result = worker_replay(
            out,
            engine,
            out.parent / "gain-engine",
            host,
            os.environ["RCPROGRAM"],
            here / "host.py",
            dict(prior_program=pins["program"]),
        )
        stats = result["stats"]
        require(
            stats["ranks"] == stats["rolled"] == stats["mixed"] == 240
            and stats["automatic"] == 2
            and stats["transfer"] == 10
            and stats["prior"] == 240
            and stats["refused"] >= 10
            and stats["minimum"] >= 12
            and stats["held"] > 0,
            "incomplete gain checks",
        )
        require(before == readers() and pins == freeze(), "changed inputs")
        result.update(readers=before, sources=sources)
        (out / "summary.json").write_bytes(canonical(result) + b"\n")
        return stats

    with gate.experiment(
        "h4-rank-gain-history",
        here / "plan.json",
        here.parent / "rank_advance_worker/summary.json",
        dict(construction="history"),
        pins,
        construct=construct,
    ) as r:
        print(r.stem, gate.load(r)["measurements"])


if __name__ == "__main__":
    run(Path(sys.argv[1]).resolve())
