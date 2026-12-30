"""Compare the Buddy worker against the frozen, independent entry vectors."""

import os
import shutil
import subprocess
import sys
from hashlib import sha256
from pathlib import Path

import gate

from semantic_lifting.reviewed import canonical, require

here = Path(__file__).resolve().parent
evidence = here.parent / "rank_entry/summary.json"


def freeze():
    parent = "8fa48e367479d6d4eb50359c3544d89e7f71225c"
    engine = os.environ["E"]
    host = os.environ["ENTRYHOST"]
    subprocess.run(
        ["git", "merge-base", "--is-ancestor", parent, "HEAD"], cwd=engine, check=True
    )

    def pin(root, rev):
        require(
            not subprocess.check_output(
                ["git", "status", "--porcelain", "--untracked-files=no"], cwd=root
            ),
            "dirty release",
        )
        return sha256(
            subprocess.check_output(["git", "rev-parse", rev], cwd=root)
        ).hexdigest()

    return dict(
        engine_base=pin(engine, parent),
        host=pin(host, "HEAD"),
        gold=gate.digest(os.environ["ENTRYG"]),
        index=gate.digest(os.environ["ENTRYINDEX"]),
        program=gate.digest(os.environ["ENTRYPROGRAM"]),
        prior_program=gate.digest(os.environ["PRANK"]),
    )


def run(out, check=False):
    frozen = freeze()

    def construct():
        require(__debug__, "assertions disabled")
        out.mkdir()
        expected = gate.load(evidence)
        require(
            (expected["program"], expected["revision"])
            == (frozen["program"], frozen["gold"]),
            "program drift",
        )
        engine = Path(os.environ["E"])
        build = out.parent / "entry-engine"
        host = Path(os.environ["ENTRYHOST"])
        original = host / "apps/live_control_server/services/attack_bundle"
        require(
            gate.digest(original / "progression.json") == frozen["prior_program"],
            "historical drift",
        )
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
        shutil.copytree(
            original, bundle, ignore=shutil.ignore_patterns("progression.json")
        )
        shutil.copytree(bundle, out / "empty")
        shutil.copytree(original, out / "previous/bundle")
        path = bundle / "progression.json"
        path.write_bytes(Path(os.environ["ENTRYPROGRAM"]).read_bytes() + b" ")
        bad = subprocess.run(
            [str(binary), str(bundle), "--stdio"],
            input=b"",
            capture_output=True,
            timeout=20,
        )
        require(
            bad.returncode and b"progression bundle mismatch" in bad.stderr,
            "pin bypass",
        )
        shutil.copyfile(os.environ["ENTRYPROGRAM"], path)
        env = dict(
            os.environ,
            PYTHONPATH=os.pathsep.join((str(host), str(host / "src"))),
            BUDDY_ATTACK_WORKER=str(binary),
        )
        subprocess.run(
            [sys.executable, str(here / "host.py"), str(out)],
            env=env,
            cwd=host,
            check=True,
        )
        result = gate.load(out / "observed.json")
        previous = gate.load(here.parent / "rank_runtime/summary.json")
        coords = result["coordinates"]
        require(
            coords.pop("trace") == previous["trace"]
            and coords
            == {
                k: v
                for k, v in previous["stats"].items()
                if k not in ("pin_refusals", "providers")
            },
            "coordinate regression",
        )
        stats = result["stats"]
        require(result["trace"] == expected["trace"], "wrong qualification vector")
        require(
            stats["calls"] == 131008
            and all(stats[k] == expected["stats"][k] for k in ("subsets", "decisions")),
            "incomplete",
        )
        require(frozen == freeze(), "release drift")
        report = dict(
            trace=result["trace"],
            program=frozen["program"],
            coordinates=previous["trace"],
            stats=stats,
            reader=gate.digest(engine / "src/bin/attacks/progression.rs"),
        )
        (out / "summary.json").write_bytes(canonical(report) + b"\n")
        return stats

    with gate.experiment(
        "h4-rank-entry-worker",
        here / "plan.json",
        evidence,
        dict(consumer="worker"),
        frozen,
        construct=construct,
        check=check,
    ) as receipt:
        if receipt:
            print(receipt.stem, gate.load(receipt)["measurements"])


if __name__ == "__main__":
    run(Path(sys.argv[1]).resolve(), "--check" in sys.argv)
