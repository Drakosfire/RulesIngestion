from pathlib import Path
import os
import subprocess
from hashlib import sha256
import gate

import csv
import sys
from semantic_lifting.gold_space import read_gold
from semantic_lifting.reviewed import require
from evals.semantic_lifting.srd_effects.composition.foundations.definitions.study import (
    parity,
)

here = Path(__file__).resolve().parent


def revision(name):
    root = os.environ[name]
    if subprocess.check_output(
        ["git", "status", "--porcelain", "--untracked-files=no"], cwd=root
    ):
        raise ValueError("dirty release")
    return sha256(
        subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=root)
    ).hexdigest()


def pins():
    bundle = Path(os.environ["AB"])
    party = Path(os.environ["F"])
    content = "".join(f"{gate.digest(p)}  {p.name}\n" for p in sorted(bundle.iterdir()))
    return dict(
        gold=gate.digest(Path(os.environ["HG"])),
        index=gate.digest(Path(os.environ["HI"])),
        host=revision("U"),
        engine=revision("E"),
        bundle=sha256(content.encode()).hexdigest(),
        sample=gate.digest(here.parent / "binding/receipt.json"),
        party=gate.digest(party / "characters.json"),
        trace=gate.digest(party / "trace.csv"),
    )


def run(out):
    frozen = pins()

    def construct():
        out.mkdir()
        require(__debug__ and not os.getenv("PYTHONOPTIMIZE"), "assertions disabled")
        build = out.parent / "worker"
        subprocess.run(
            [
                "cargo",
                "build",
                "--offline",
                "--locked",
                "--features",
                "controls",
                "--bin",
                "attacks",
                "--target-dir",
                str(build),
            ],
            cwd=os.environ["E"],
            check=True,
        )
        os.environ["BUDDY_ATTACK_WORKER"] = str(build / "debug/attacks")
        bundle = Path(os.environ["AB"])
        host = Path(os.environ["U"])
        require(
            bundle.resolve()
            == (host / "apps/live_control_server/services/attack_bundle").resolve(),
            "wrong bundle",
        )
        graph, _ = read_gold(Path(os.environ["HG"]).read_bytes(), frozen["gold"])
        parity(graph, bundle, bundle / "binding.json")
        with open(os.environ["HI"]) as file:
            rows = [r for r in csv.DictReader(file) if r["kind"] == "spell"]
        require(
            len(rows) == len({r["id"] for r in rows}) == 339
            and all(r["id"] in graph.nodes for r in rows),
            "spell inventory",
        )

        def probe(script, destination):
            subprocess.run(
                [sys.executable, str(script), str(destination)],
                cwd=host,
                env=dict(
                    os.environ,
                    BASELINE=os.environ["HI"],
                    PYTHONPATH=os.pathsep.join([str(host), str(host / "src")]),
                    PYTEST_DISABLE_PLUGIN_AUTOLOAD="1",
                ),
                check=True,
            )

        (out / "binding.json").write_bytes((bundle / "binding.json").read_bytes())
        probe(here.parent / "binding/host.py", out)
        require(
            gate.digest(out / "transfer.json") == frozen["sample"],
            "binding replay mismatch",
        )
        probe(here / "host.py", out / "actual.json")
        actual = gate.load(out / "actual.json")
        spells = {r["id"] for r in rows}
        offered = set(actual["offers"])
        require(
            offered <= spells
            and offered
            == actual["proposals"].keys()
            == actual["commits"].keys()
            == actual["sources"].keys(),
            "incomplete shared route",
        )
        require(
            all(
                r["status"] == "constructed"
                and r["name"] == actual["offers"][r["id"]]["name"]
                for r in rows
                if r["id"] in offered
            ),
            "unmatched offer",
        )
        require(pins() == frozen, "changed release")
        return dict(
            spells=len(spells),
            offered=len(offered),
            missing=len(spells - offered),
            actors=len(gate.load(out / "transfer.json")["actors"]),
            checked=sum(len(r["checks"]) for r in actual["offers"].values()),
        )

    with gate.experiment(
        "h4-host-coverage",
        here / "plan.json",
        here.parent / "source_locators/summary.json",
        dict(projection="probed"),
        frozen,
        construct=construct,
    ) as receipt:
        print(receipt.stem, gate.load(receipt)["measurements"])


if __name__ == "__main__":
    run(Path(sys.argv[1]).resolve())
