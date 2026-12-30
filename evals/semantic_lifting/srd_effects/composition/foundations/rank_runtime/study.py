"""Replay the frozen advancement trace via the same JSON-lines worker as Buddy."""

import os
import shutil
import subprocess
import sys
from hashlib import sha256
from pathlib import Path

import gate

from evals.semantic_lifting.srd_effects.composition.foundations.host_coverage.study import (
    pins,
)
from semantic_lifting.reviewed import canonical, require

here = Path(__file__).resolve().parent


def freeze():
    os.environ.update(HG=os.environ["RANKG"], HI=os.environ["RINDEX"])
    state = pins()
    state.pop("sample")
    state.pop("engine")
    parent = "c286e794b35352bb65961cd5b16ff8dc7a99a278"
    root = os.environ["E"]
    subprocess.run(
        ["git", "merge-base", "--is-ancestor", parent, "HEAD"], cwd=root, check=True
    )
    ident = subprocess.check_output(["git", "rev-parse", parent], cwd=root)
    return dict(
        state,
        engine_base=sha256(ident).hexdigest(),
        program=gate.digest(os.environ["PRANK"]),
        book=gate.digest(os.environ["SRD"]),
        advancement=gate.digest(here.parent / "advancement/summary.json"),
        permissions=gate.digest(Path(os.environ["AB"]) / "permissions.json"),
    )


def run(out, check=False):
    frozen = freeze()

    def construct():
        out.mkdir()
        require(__debug__, "assertions disabled")
        prior = gate.load(here.parent / "rank_axes/summary.json")
        require(
            prior["revision"] == frozen["gold"]
            and prior["program"] == frozen["program"],
            "program drift",
        )
        engine = Path(os.environ["E"])
        build = out.parent / "worker"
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
        binary = build / "debug/attacks"
        bundle = out / "bundle"
        shutil.copytree(os.environ["AB"], bundle)
        file = bundle / "progression.json"
        require(not file.exists(), "historical bundle already has progression")
        file.write_bytes(Path(os.environ["PRANK"]).read_bytes() + b" ")
        mismatch = subprocess.run(
            [str(binary), str(bundle), "--stdio"],
            input=b"",
            capture_output=True,
            timeout=20,
        )
        require(
            mismatch.returncode and b"progression bundle mismatch" in mismatch.stderr,
            "bad pin accepted",
        )
        shutil.copyfile(os.environ["PRANK"], file)
        host = Path(os.environ["U"])
        env = dict(
            os.environ,
            PYTHONPATH=os.pathsep.join((str(host), str(host / "src"))),
            PYTEST_DISABLE_PLUGIN_AUTOLOAD="1",
            BUDDY_ATTACK_WORKER=str(binary),
        )
        subprocess.run(
            [sys.executable, str(here / "host.py"), str(out)],
            cwd=host,
            env=env,
            check=True,
        )
        result = gate.load(out / "observed.json")
        trace = result.pop("trace")
        require(trace == prior["trace"], "different coordinates")
        require(
            (result["mixed"], result["singles"], result["pairs"], result["thresholds"])
            == (37, 240, 25080, 59),
            "incomplete runtime replay",
        )
        path = out / "providers.json"
        subprocess.run(
            [sys.executable, str(here.parent / "action_host/host.py"), str(path)],
            cwd=host,
            env=env,
            check=True,
        )
        require(
            gate.digest(path)
            == gate.load(here.parent / "action_host/summary.json")["observations"],
            "provider regression",
        )
        stats = dict(result, providers=gate.load(path)["tests"], pin_refusals=1)
        require(freeze() == frozen, "release drift")
        files = ["src/bin/attacks.rs", "src/bin/attacks/progression.rs"]
        (out / "summary.json").write_bytes(
            canonical(
                dict(
                    trace=trace,
                    program=frozen["program"],
                    stats=stats,
                    reader={f: gate.digest(engine / f) for f in files},
                )
            )
            + b"\n"
        )
        return stats

    with gate.experiment(
        "h4-rank-runtime",
        here / "plan.json",
        here.parent / "rank_axes/summary.json",
        dict(consumer="rust"),
        frozen,
        construct=construct,
        check=check,
    ) as receipt:
        if receipt:
            print(receipt.stem, gate.load(receipt)["measurements"])


if __name__ == "__main__":
    run(Path(sys.argv[1]).resolve(), "--check" in sys.argv)
