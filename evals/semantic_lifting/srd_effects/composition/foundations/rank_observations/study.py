"""Compare the Buddy worker against the printed choice domains."""

import os
import sys
import subprocess
from hashlib import sha256
from pathlib import Path

import gate
from semantic_lifting.reviewed import canonical, require
from evals.semantic_lifting.srd_effects.composition.foundations.rank_entry_worker.study import (
    worker_replay,
)


here = Path(__file__).resolve().parent
evidence = here.parent / "rank_growth_worker/summary.json"


def freeze():
    parent = "b013c992352aadb3d56e4b42d018e459f6530a6f"
    engine = os.environ["E"]
    host = os.environ["HPHOST"]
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
        catalog=gate.digest(os.environ["OINDEX"]),
        engine_base=pin(engine, parent),
        host=pin(host, "HEAD"),
        gold=gate.digest(os.environ["HPG"]),
        branches=gate.digest(os.environ["BRPROGRAM"]),
        book=gate.digest(os.environ["SRD"]),
        changes=gate.digest(os.environ["CPROGRAM"]),
        windows=gate.digest(os.environ["CHWINDOWS"]),
        rollback=gate.digest(os.environ["POOLPROGRAM"]),
        program=gate.digest(os.environ["HPPROGRAM"]),
        prior_program=gate.digest(os.environ["SPROGRAM"]),
        entry=gate.digest(os.environ["ENTRYPROGRAM"]),
    )


def domains(frozen):
    import csv
    from itertools import permutations
    from semantic_lifting.gold_space import read_gold
    from evals.semantic_lifting.srd_effects.composition.foundations.components.study import (
        spans,
    )
    from evals.semantic_lifting.srd_effects.composition.foundations.class_features import (
        features,
    )

    g, _ = read_gold(Path(os.environ["HPG"]).read_bytes(), frozen["gold"])
    headings, mapping = features.headings(list(spans(os.environ["SRD"])), g)
    with open(os.environ["OINDEX"]) as f:
        names = {
            r["id"]: r["name"] for r in csv.DictReader(f) if r["kind"] == "subclass"
        }
    require(
        len(names) == 12 and set(mapping.values()) == names.keys(), "catalog options"
    )
    owners = ["fighter", "wizard"]
    owners += sorted(mapping.keys() - set(owners))
    trace = sha256()
    singles = {}
    for k in owners:
        choice = mapping[k]
        at = min(
            h["rank"]
            for h in headings.values()
            if h["job"] == k and h["owner"] == choice
        )
        for n in range(1, 21):
            singles[k, n] = {k: {choice: names[choice]}} if n >= at else {}
            trace.update(canonical([[[k, n]], singles[k, n]]))
    for a, b in permutations(sorted(owners), 2):
        for i in range(1, 20):
            for j in range(1, 21 - i):
                trace.update(
                    canonical([[[a, i], [b, j]], singles[a, i] | singles[b, j]])
                )
    return owners, trace.hexdigest()


def run(out, check=False):
    frozen = freeze()

    def construct():
        out.mkdir()
        source = gate.load(evidence)
        require(
            source["program"] == frozen["program"],
            "program drift",
        )
        engine = Path(os.environ["E"])
        from evals.semantic_lifting.srd_effects.composition.foundations.rank_growth import (
            oracle,
        )

        values = oracle.printed(os.environ["SRD"])
        (out / "inputs.json").write_bytes(
            canonical([[k, r, q] for k, r, q, _ in oracle.cases(values)])
        )
        owners, expected = domains(frozen)
        (out / "tracks.json").write_bytes(canonical(owners))
        result = worker_replay(
            out,
            engine,
            out.parent / "observation-engine",
            Path(os.environ["HPHOST"]),
            os.environ["HPPROGRAM"],
            here / "host.py",
            dict(frozen, prior_program=frozen["branches"]),
        )
        old = result["prior"]
        require(
            source["trace"] == old["trace"]
            and source["stats"]
            == dict(old["stats"], parity=old["prior"]["stats"]["pairs"]),
            "prior growth drift",
        )
        for key in ("branches", "changes", "choices", "capacity", "entry"):
            old = old["prior"]
            require(old["trace"] == source[key], "prior " + key)
        require(
            old["coordinates"]["trace"] == source["coordinates"], "coordinate drift"
        )
        stats = dict(result["stats"], prior=source["stats"]["paired"])
        require(
            stats["options"] == 216
            and stats["single"] == 240
            and stats["paired"] == 25080
            and stats["premature"] == 24
            and stats["multi"] > 0
            and stats["rejected"] == 48
            and stats["repeat"] == 1,
            "domain population",
        )
        require(result["trace"] == expected, "offered domains")
        require(freeze() == frozen, "release changed")
        report = dict(
            stats=stats,
            program=frozen["program"],
            trace=expected,
            growth=source["trace"],
            readers={
                name: gate.digest(engine / "src/bin/attacks" / name)
                for name in source["readers"]
            },
        )
        (out / "summary.json").write_bytes(canonical(report) + b"\n")
        return stats

    with gate.experiment(
        "h4-rank-observations",
        here / "plan.json",
        evidence,
        dict(choices="offered"),
        frozen,
        construct=construct,
        check=check,
    ) as receipt:
        if receipt:
            print(receipt.stem, gate.load(receipt)["measurements"])


if __name__ == "__main__":
    run(Path(sys.argv[1]).resolve(), "--check" in sys.argv)
