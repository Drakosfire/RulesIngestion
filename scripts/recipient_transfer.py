"""Offline-only diagnostics. Never route an action using these labels."""

from scripts import roll_grants as prior
from semantic_lifting import (
    roll_grants,
)
from semantic_lifting.reviewed import require
from scripts.roll_grants import history, previous, history_sight
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import sys
import os


from scripts import gold_only as base
from semantic_lifting import recipient


from scripts import recipient as control
from mechanical_definitions import recipient_export


def diagnose(paths, stage, out):
    metrics = control.diagnose(dict(paths, recipient=paths["transfer"]), stage, out)
    before = json.loads(paths["control"].read_bytes())
    after = json.loads(out.read_bytes())
    gains = set(after["routes"]) - before["routes"].keys()
    require(
        len(gains) == 1
        and before["routes"].items() <= after["routes"].items()
        and before["partial"] == after["partial"]
        and before["retained"] == after["retained"]
        and sorted(set(before["held"]) - gains) == after["held"],
        "transfer drift",
    )
    return dict(
        metrics,
        transferred=len(gains),
        prior_recipient_hashes=len(before["routes"]),
        remaining=len(after["held"]),
    )


def main():
    om = Path(os.environ["OM"])
    sys.path.insert(0, str(om))
    from Research.preflight import gate

    paths = history.inputs(om, Path(sys.argv[1]))
    paths["reaction_protocol"] = paths["protocol"]
    paths["target_protocol"] = om / "Research/preflight/srd-target-scaling.md"
    paths["target_compiler"] = (
        history.portfolio.ROOT / "semantic_lifting/target_scaling.py"
    )
    paths["protocol"] = om / "Research/preflight/srd-touch-action.md"
    paths["reaction_compiler"] = history.portfolio.ROOT / "semantic_lifting/reaction.py"
    paths.update(
        elapsed_protocol=om / "Research/preflight/srd-elapsed-speed.md",
        elapsed_compiler=Path(__file__).resolve().parents[1]
        / "semantic_lifting/elapsed_speed.py",
        factory=Path(os.environ["K"]) / "factory.json",
        saves=Path(os.environ["K"]) / "saves.json",
        index=Path(os.environ["U"]) / "spells/index.json",
    )
    paid = Path(os.environ["B"]) / "apps/live_control_server/services/attack_bundle"
    paths.update(
        touch_runner=Path(previous.__file__),
        touch_compiler=Path("semantic_lifting/touch_action.py"),
        sense_patch=om / "Docs/Plans/RulesGraph/srd-sense-grants.json",
        sense_protocol=om / "Research/preflight/srd-sense-grants.md",
        paid_factory=paid / "factory.json",
        paid_saves=paid / "saves.json",
    )
    sight = Path(os.environ["SIGHT"])
    paths.update(
        roll_patch=om / "Docs/Plans/RulesGraph/srd-roll-grants.json",
        roll_protocol=om / "Research/preflight/srd-roll-grants.md",
        sight_runner=Path(history_sight.__file__),
        sight_compiler=Path("semantic_lifting/sense_grants.py"),
        sight_factory=sight / "factory.json",
        attacks=sight / "catalog.json",
    )
    paths.update(
        roll_compiler=Path(roll_grants.__file__),
        roll_runner=Path(prior.__file__),
        gold_protocol=om / "Research/preflight/srd-gold-only.md",
        reference=Path(os.environ["GOLD_REFERENCE"]),
    )
    family = "srd-recipient-transfer"
    paths.update(
        recipient=om / "Docs/Plans/RulesGraph/srd-recipient.json",
        diagnostic_runner=Path(base.__file__),
        diagnostic=Path(os.environ["GOLD_DIAGNOSTIC"]),
    )
    paths.update(
        transfer=om / "Docs/Plans/RulesGraph/srd-recipient-transfer.json",
        control=Path(os.environ["RECIPIENT_CONTROL"]),
        recipient_runner=Path(control.__file__),
        recipient_compiler=Path(recipient.__file__),
        recipient_export=Path(recipient_export.__file__),
    )
    frozen = {k: gate.digest(p) for k, p in paths.items()}

    with (
        TemporaryDirectory() as stage,
        gate.experiment(
            family,
            history.DATA.parent / "recipient/transfer.json",
            paths["archive"],
            {
                "graph": "successor",
                "selection": "portfolio",
                "target_scaling": "typed",
                "elapsed": "finite",
                "touch": "composed",
                "senses": "typed",
                "roll_grants": "persistent",
                "diagnosis": "portfolio",
                "recipient": "recurring",
                "transfer": "graph",
            },
            frozen,
            check=len(sys.argv) == 2,
            construct=lambda: diagnose(
                paths, Path(stage) / "bundle", Path(stage) / "result"
            ),
        ) as receipt,
    ):
        if len(sys.argv) == 2:
            return
        require(frozen == {k: gate.digest(p) for k, p in paths.items()}, "input drift")

        with open(sys.argv[2], "xb") as target:
            target.write((Path(stage) / "result").read_bytes())
        print(receipt.stem, json.loads(receipt.read_bytes())["measurements"])


if __name__ == "__main__":
    main()
