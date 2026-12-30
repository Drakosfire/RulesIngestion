import csv
import os
import subprocess
import sys
from pathlib import Path

import gate

from evals.semantic_lifting.srd_effects.composition.foundations.definitions.study import (
    parity,
)
from evals.semantic_lifting.srd_effects.composition.foundations.graph_composition.study import (
    check_programs,
)
from evals.semantic_lifting.srd_effects.composition.foundations.host_coverage.study import (
    pins,
)
from evals.semantic_lifting.srd_effects.composition.foundations.rank_axes.link import (
    attach,
)
from evals.semantic_lifting.srd_effects.composition.foundations.rank_axes.probe import (
    refuse,
    verify,
)
from semantic_lifting.gold_space import project_gold, read_gold
from semantic_lifting.progression import compile_ranks
from semantic_lifting.reviewed import canonical, digest, require

here = Path(__file__).resolve().parent


def freeze():
    os.environ.update(HG=os.environ["RG"], HI=os.environ["RI_INDEX"])
    state = pins()
    state.pop("sample")
    return dict(
        state,
        book=gate.digest(os.environ["SRD"]),
        advancement=gate.digest(here.parent / "advancement/summary.json"),
        permissions=gate.digest(Path(os.environ["AB"]) / "permissions.json"),
    )


def run(out, check=False):
    frozen = freeze()

    def construct():
        out.mkdir()
        require(__debug__, "assertions disabled")
        graph, units = read_gold(Path(os.environ["RG"]).read_bytes(), frozen["gold"])
        spec = gate.load(here / "roles.json")
        attach(graph, spec)
        sources = gate.load(os.environ["RG"])["graph"]["sources"]
        raw = project_gold(
            graph,
            units,
            release=sources["release"],
            overlays=sources["overlays"] + [digest(canonical(spec))],
        )
        graph, units = read_gold(raw, digest(raw))
        program = compile_ranks(graph)
        (out / "program.json").write_bytes(canonical(program))
        bundle = Path(os.environ["AB"])
        catalog = {
            r["id"]: r
            for r in csv.DictReader(
                Path(os.environ["RI_INDEX"]).read_text().splitlines()
            )
        }
        port = program["ports"]["progression"]
        require(
            {k: v["table"] for k, v in port["tracks"].items()}
            == {
                k: r["progression_table"]
                for k, r in catalog.items()
                if r["source_family"] == "class"
            },
            "class scope",
        )
        measured = verify(
            port, os.environ["SRD"], gate.load(bundle / "permissions.json")["mixed"]
        )
        trace = measured.pop("trace")
        n = refuse(graph, port)
        require(compile_ranks(graph) == program, "restoration")
        baseline = gate.load(here.parent / "graph_composition/summary.json")
        rows, holds = check_programs(graph, units, baseline["programs"])
        parity(graph, bundle, bundle / "binding.json")
        host = Path(os.environ["U"])
        env = dict(
            os.environ, PYTHONPATH=os.pathsep.join([str(host), str(host / "src")])
        )
        subprocess.run(
            [sys.executable, str(here / "host.py"), str(out / "host.json")],
            env=env,
            cwd=host,
            check=True,
        )
        report = gate.load(out / "host.json")
        require(
            (report["singles"], report["pairs"])
            == (measured["singles"], measured["pairs"]),
            "sheet parser",
        )
        stats = dict(
            measured,
            tables=len(port["tracks"]) + 1,
            levels=len(port["levels"]),
            retained=len(rows),
            negative=n,
            sheets=report["sheets"],
        )
        require(freeze() == frozen, "release drift")
        (out / "projection.gold").write_bytes(raw)
        (out / "summary.json").write_bytes(
            canonical(
                dict(
                    stats=stats,
                    revision=digest(raw),
                    previous=frozen["gold"],
                    trace=trace,
                    host=report,
                    program=digest(canonical(program)),
                    policy=digest(canonical(spec)),
                )
            )
            + b"\n"
        )
        return stats

    with gate.experiment(
        "h4-rank-axes",
        here / "plan.json",
        here.parent / "graph_composition/summary.json",
        dict(advancement="rank_program"),
        frozen,
        construct=construct,
        check=check,
    ) as receipt:
        if receipt:
            print(receipt.stem, gate.load(receipt)["measurements"])


if __name__ == "__main__":
    run(Path(sys.argv[1]).resolve(), "--check" in sys.argv)
