"""Broader positive collection evidence on an unchanged worker."""

import os
import subprocess
import sys
from pathlib import Path
import gate
from semantic_lifting.reviewed import canonical, digest, require
from semantic_lifting.gold_space import read_gold
from semantic_lifting.progression import compile_ranks
from semantic_lifting.rank_collections import compile_collections
from ..rank_collection_worker.study import freeze as prior
from ..rank_collections.study import oracle
from ..graph_composition.study import check_programs

here = Path(__file__).resolve().parent
engine = Path(os.environ["E"])
host = Path(os.environ["OBU"])


def freeze():
    src = engine / "src/bin"
    return dict(
        prior(),
        collections_index=gate.digest(os.environ["OBI"]),
        collection_reader=gate.digest(src / "attacks/collections.rs"),
        rank_reader=gate.digest(src / "attacks/progression.rs"),
        dispatcher=gate.digest(src / "attacks.rs"),
        capacity_reader=gate.digest(src / "attacks/capacity.rs"),
    )


def adapter():
    base = host / "apps/live_control_server/services"
    return {
        f.name: gate.digest(f)
        for f in [
            host / "src/application_state/player_sheets.py",
            base / "progression.py",
            base / "spell_rosters.py",
            base / "action_economy.py",
            base / "attack_worker.py",
        ]
    }


def run(out):
    pins = freeze()

    def construct():
        readers = adapter()
        require(
            __debug__ and readers["attack_worker.py"] == pins["adapter"], "transport"
        )
        graph, space = read_gold(
            Path(os.environ["BKG"]).read_bytes(), pins["collection_graph"]
        )
        ranks = compile_ranks(graph)
        bundle = host / "apps/live_control_server/services/attack_bundle"
        for filename, key, body in [
            ("progression", "program", ranks),
            ("collections", "collection_program", compile_collections(graph)),
        ]:
            require(
                digest(canonical(body))
                == pins[key]
                == gate.digest(bundle / (filename + ".json")),
                "host program",
            )
        body, holds = oracle(ranks["ports"]["progression"])
        initial = gate.load(here.parent / "rank_collections/summary.json")
        require(
            holds == initial["holds"] and digest(canonical(body)) == initial["windows"],
            "print",
        )
        rows, _ = check_programs(
            graph,
            space,
            gate.load(here.parent / "graph_composition/summary.json")["programs"],
        )
        out.mkdir()
        (out / "book.json").write_bytes(canonical(body))
        build = out.parent / "mixed-history-engine"
        subprocess.run(
            [
                "cargo",
                "build",
                "--locked",
                "--offline",
                "--features",
                "controls",
                "--bin",
                "attacks",
                "--target-dir",
                str(build),
            ],
            cwd=engine,
            check=True,
        )
        env = dict(
            os.environ,
            PYTHONPATH=os.pathsep.join((str(host), str(host / "src"))),
            BUDDY_ATTACK_WORKER=str(build / "debug/attacks"),
        )
        subprocess.run(
            [os.environ["OBPY"], str(here / "host.py"), str(out)],
            env=env,
            cwd=host,
            check=True,
        )
        result = gate.load(out / "observed.json")
        result["stats"]["prior"] = len(rows)
        require(len(rows) == 174 and freeze() == pins and adapter() == readers, "drift")
        (out / "summary.json").write_bytes(
            canonical(dict(result, reader=readers)) + b"\n"
        )
        return result["stats"]

    with gate.experiment(
        "h5-observed-collections",
        here / "plan.json",
        here.parent / "rank_collection_worker/summary.json",
        dict(construction="observed_collection"),
        pins,
        construct=construct,
    ) as receipt:
        print(receipt.stem, gate.load(receipt)["measurements"])


if __name__ == "__main__":
    run(Path(sys.argv[1]).resolve())
