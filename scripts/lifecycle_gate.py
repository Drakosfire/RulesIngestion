"""Research admission for construction and scoring."""
import os
import sys
from pathlib import Path
from zipfile import ZipFile

from semantic_lifting.reviewed import digest

ROOT = Path(__file__).resolve().parents[1]
CASES = "rules_graph/sleep-effects-replay-cases.json"


def admission(archive, native, construct=None, check=False):
    om = Path(os.environ["OM"])
    sys.path.insert(0, str(om))
    from Research.preflight import gate

    paths = {
        "protocol": om / "Research/preflight/effect-lifecycle.md",
        "reference": archive,
        "native": native,
        "reader": ROOT / "semantic_lifting/decision_graph.py",
        "initial": ROOT / "semantic_lifting/derive.py",
        "baseline": ROOT / "scripts/run_srd_effects.py",
    }
    frozen = {k: gate.digest(p) for k, p in paths.items()}
    with ZipFile(archive) as z:
        frozen["cases"] = digest(z.read(CASES))
    return gate.experiment(
        "srd-effect-lifecycle",
        ROOT / "evals/semantic_lifting/srd_effects/lifecycle.json",
        archive,
        {"reference": "native", "resolver": "compiled"},
        frozen,
        check=check,
        construct=construct,
    )


if __name__ == "__main__":
    with admission(Path(sys.argv[1]), Path(sys.argv[2]), check=True):
        print("Lifecycle plan validated")
