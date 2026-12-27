"""Freeze inputs independently of local checkout and private artifact paths."""

import os
import sys
from pathlib import Path
from semantic_lifting.reviewed import canonical, digest, require

BASE = Path(__file__).resolve().parents[1]
DIRECTORY = BASE / "evals/semantic_lifting/srd_effects/composition/common"


def locations():
    p = {k: Path(os.environ[k]) for k in ("OM", "BB", "M32", "A", "OUT", "U")}
    return dict(
        revision=p["U"] / "h4-common-gold-17.gold",
        protocol=p["OM"] / "Research/preflight/srd-common.md",
        folder=p["OM"] / "Docs/Plans/RulesGraph",
        bundle=p["BB"],
        pages=p["M32"],
        archive=p["A"],
        catalog=DIRECTORY.parents[1] / "spell_coverage/results/actions.csv",
        prior=p["OUT"] / "attack17",
        reference=p["U"] / "reference",
        attacks=p["U"] / "attacks",
    )


def freeze(gate, paths):
    def tree(root, files):
        return digest(
            canonical({str(p.relative_to(root)): gate.digest(p) for p in files})
        )

    pins = {k: gate.digest(v) for k, v in paths.items() if v.is_file()}
    for name, pattern in (("folder", "srd-*.json"), ("bundle", "**/*.json")):
        root = paths[name]
        pins[name] = tree(root, root.glob(pattern))
    pins["implementation"] = tree(
        BASE,
        (
            p
            for d in ("semantic_lifting", "scripts", "mechanical_definitions")
            for p in (BASE / d).rglob("*.py")
        ),
    )
    return pins


def main():
    paths = locations()
    sys.path.insert(0, str(Path(os.environ["OM"])))
    from Research.preflight import gate
    from scripts.common_compile import qualify

    family = sys.argv[1]
    plan = DIRECTORY / (family + ".json")
    pins = freeze(gate, paths)

    def run():
        out = Path(sys.argv[2])
        report, metrics = qualify(paths, out)
        require(freeze(gate, paths) == pins, "inputs changed")
        with out.open("xb") as f:
            f.write(canonical(report))
        return metrics

    with gate.experiment(
        family,
        plan,
        paths["prior"],
        {"projection": pins["implementation"]},
        pins,
        check=len(sys.argv) == 2,
        construct=run,
    ) as receipt:
        if receipt:
            print(receipt.stem, gate.load(receipt)["measurements"])


if __name__ == "__main__":
    main()
