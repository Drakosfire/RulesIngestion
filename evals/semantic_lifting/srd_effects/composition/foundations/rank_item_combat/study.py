"""Verify the same observations across saved Combat actions."""

import csv
import os
import subprocess
import sys
from pathlib import Path

import gate
from semantic_lifting import common_program
from semantic_lifting.gold_space import read_gold
from semantic_lifting.reviewed import canonical, digest, require

here = Path(__file__).resolve().parent
prior = here.parent / "rank_item_projection"


def freeze():
    r = Path(os.environ["R"])
    e = Path(os.environ["E"])
    d = Path(os.environ["PBINPUT"])
    b = Path(os.environ["FCR"]) / "apps/live_control_server/services"
    files = dict(
        catalog=os.environ["PCI"],
        gold=Path(os.environ["PWDATA"]) / "projection.gold",
        release=d / "bundle/items.json",
        prior=r / os.environ["PBF"] / "study.py",
        control=r / os.environ["PNF"] / "control.json",
        handoff=r / os.environ["IVF"] / "host.py",
        compiler=r / "semantic_lifting/item_modifiers.py",
    )
    for k in "attack_worker.py mechanical_change.py player_inventory/benefits.py player_inventory/active_items.py player_inventory/references.py player_inventory/item_references.json player_inventory/projection.py player_inventory/recipient.py player_inventory/earned.py player_inventory/intervals.py".split():
        files[k] = b / k
    for k in "life attacks allocation interactions selectors subscriptions progression fixed_choices recipient_requirements instance_limits instance_lifecycle".split():
        files[k] = b / "attack_bundle" / (k + ".json")
    files["binding"] = b / "attack_bundle/binding.json"
    pins = {k: gate.digest(p) for k, p in files.items()}
    pins["engine_tree"] = digest(
        subprocess.check_output(
            ["git", "rev-parse", os.environ["PBENGINE"] + "^{tree}"], cwd=e
        )
    )
    return pins


def run(out):
    pins = freeze()
    host = Path(os.environ["FCR"])
    services = host / "apps/live_control_server/services"
    binary = Path(os.environ["IRBIN"])

    def construct():
        out.mkdir()
        report = gate.load(prior / "summary.json")
        require(
            gate.digest(services / "attack_bundle/items.json")
            == pins["release"]
            == report["release"],
            "installation",
        )
        grants = gate.load(here.parent / "rank_item_modifiers/summary.json")[
            "modifiers"
        ]
        controls = gate.load(here.parent / "rank_item_modifiers/control.json")
        g, u = read_gold(
            (Path(os.environ["PWDATA"]) / "projection.gold").read_bytes(), pins["gold"]
        )
        old = gate.load(here.parent / "graph_composition/summary.json")["programs"]
        rows, _ = common_program.compile_all(g, u)
        require(
            rows.keys() == old.keys() | grants.keys()
            and all(digest(canonical(rows[k]["program"])) == v for k, v in old.items()),
            "prior programs",
        )
        with open(os.environ["PCI"]) as stream:
            keys = [
                r["id"]
                for r in csv.DictReader(stream)
                if r["source_family"] == "magic item"
            ]
        require(
            len(keys) == len(set(keys)) == 258 and grants.keys() <= set(keys), "catalog"
        )

        def batch(label, ordered, overlap=False):
            src = out / (label + ".json")
            dest = out / (label + "-results.json")
            src.write_bytes(
                canonical(dict(keys=ordered, modifiers=grants, overlap=overlap))
            )
            subprocess.run(
                [
                    Path(os.environ["ZZ"]) / "copy-venv/bin/python3",
                    "-B",
                    here / "host.py",
                    src,
                    dest,
                ],
                cwd=host,
                env=dict(
                    os.environ,
                    PYTHONPATH=os.pathsep.join((str(host), str(host / "src"))),
                    BUDDY_ATTACK_WORKER=str(binary),
                ),
                check=True,
            )
            return gate.load(dest)

        def implementation():
            return {
                p.name: gate.digest(p)
                for p in [
                    here / "host.py",
                    here / "study.py",
                    services / "player_inventory/active_items.py",
                    services / "player_inventory/benefits.py",
                    services / "player_inventory/capabilities.py",
                    services / "combat_inventory.py",
                    services / "player_inventory/service.py",
                    *[
                        services / k
                        for k in "combat_equipment.py combat_cast.py roll_cast.py standard_actions.py combat_items.py immediate.py funded_actions.py funding.py delayed_damage.py save_cast.py".split()
                    ],
                ]
            }

        first = batch("control", list(controls))
        frozen = implementation()
        reader = gate.digest(binary)
        others = sorted(
            set(keys) - controls.keys(), reverse=os.environ["PYTHONHASHSEED"] == "93"
        )
        results = first | batch("transfer", others, True)
        require(
            implementation() == frozen
            and pins == freeze()
            and reader == gate.digest(binary),
            "drift",
        )
        accepted = {k for k in keys if results[k].get("saved")}
        require(
            accepted == grants.keys()
            and all(results[k] == {"withheld": True} for k in set(keys) - accepted),
            "coverage",
        )
        overlap = len(results) - len(keys)
        require(overlap == 10, "incomplete transfer")
        require(
            all(
                all(
                    v[k]
                    for k in "retried reopened cleared undone stale included".split()
                )
                for v in results.values()
                if v.get("saved")
            ),
            "replay",
        )
        stats = dict(
            headers=len(keys),
            controls=len(first),
            transfer=len(others),
            compiled=len(accepted),
            withheld=len(keys) - len(accepted),
            overlap=overlap,
            **{
                k: sum(bool(v.get(k)) for v in results.values())
                for k in "saved retried reopened cleared undone stale included armor saves checks".split()
            },
        )
        summary = dict(
            stats=stats,
            catalog=pins["catalog"],
            inputs=frozen,
            release=pins["release"],
            decisions=digest(canonical(results)),
        )
        (out / "summary.json").write_bytes(canonical(summary) + b"\n")
        return stats

    with gate.experiment(
        "h5-rank-item-combat",
        here / "plan.json",
        prior / "summary.json",
        dict(projection="combat"),
        pins,
        construct=construct,
    ) as receipt:
        print(receipt.stem, gate.load(receipt)["measurements"])


if __name__ == "__main__":
    run(Path(sys.argv[1]).resolve())
