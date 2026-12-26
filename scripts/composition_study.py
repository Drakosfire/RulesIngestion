"""Offline H4 admission. Use a plan independent of runtime configuration."""
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "evals/semantic_lifting/srd_effects"
HERE = DATA / "composition"


def inputs(om, archive, baseline):
    tables = DATA / "spell_coverage/results"
    return dict(
        archive=archive, baseline=baseline, inventory=tables / "current.csv",
        cohort=tables / "closure.csv",
        protocol=om / "Research/preflight/srd-composition.md",
        reaction=om / "Docs/Plans/RulesGraph/srd-reaction-eligibility.json",
    )


def main():
    om = Path(os.environ["DUNGEON_RESEARCH_ROOT"])
    sys.path.insert(0, str(om))
    from Research.preflight import gate

    archive, baseline = map(Path, sys.argv[1:3])
    paths = inputs(om, archive, baseline)
    frozen = {k: gate.digest(v) for k, v in paths.items()}
    with gate.experiment(
        "srd-composition", HERE / "plan.json", archive,
        {"portfolio": "ac", "composition": "controls"},
        frozen, check=True,
    ):
        print("Composition admission checked. No execution.")


if __name__ == "__main__":
    main()
