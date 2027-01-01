"""Compare lifecycle outcomes from the actual request built by both inventory readers."""

import csv
import json
import os
import subprocess
import sys
from pathlib import Path

import gate
from semantic_lifting.reviewed import canonical, digest, require
from semantic_lifting.gold_space import read_gold
from ..graph_composition.study import check_programs
from ..rank_existing_copies.study import regression

here = Path(__file__).resolve().parent
prior = here.parent / "rank_active_items"


def freeze():
    root = Path(os.environ["R"])
    host = Path(os.environ["FCR"]) / "apps/live_control_server/services"
    engine = Path(os.environ["E"])
    bundle = Path(os.environ["IHD"]) / "bundle"
    paths = dict(
        catalog=os.environ["IFI"],
        gold=Path(os.environ["LXD"]) / "projection.gold",
        cases=root / os.environ["IVF"] / "study.py",
        probe=root / os.environ["IVF"] / "host.py",
        compiler=root / "semantic_lifting/rank_instance_lifecycle.py",
        lifecycle=root / os.environ["F"] / "rank_instance_events" / "summary.json",
        examples=root / os.environ["F"] / "rank_instance_events" / "study.py",
        fleet=root / os.environ["IAF"] / "study.py",
    )
    for k in "life attacks allocation interactions selectors subscriptions progression recipient_requirements instance_limits instance_lifecycle".split():
        paths[k] = bundle / (k + ".json")
    for k in "combat_inventory.py player_inventory/active_items.py player_inventory/projection.py player_inventory/service.py player_inventory/references.py player_inventory/recipient.py player_inventory/item_references.json progression.py action_economy.py".split():
        paths[k] = host / k
    pins = {k: gate.digest(p) for k, p in paths.items()}
    pins["engine_tree"] = digest(
        subprocess.check_output(["git", "rev-parse", "HEAD^{tree}"], cwd=engine)
    )
    return pins


def run(out):
    pins = freeze()
    host = Path(os.environ["FCR"])
    bridge = host / "apps/live_control_server/services/player_inventory/active_items.py"
    bundle = Path(os.environ["IHD"]) / "bundle"

    def construct():
        out.mkdir()
        g, u = read_gold(
            (Path(os.environ["LXD"]) / "projection.gold").read_bytes(), pins["gold"]
        )
        preserved, _ = check_programs(
            g, u, gate.load(here.parent / "graph_composition/summary.json")["programs"]
        )
        routes = gate.load(bundle / "recipient_requirements.json")["ports"][
            "recipient_requirements"
        ]["routes"]
        required = set(
            gate.load(bundle / "instance_limits.json")["ports"]["instance_limits"][
                "bindings"
            ]
        )
        with open(os.environ["IFI"]) as f:
            rows = [r for r in csv.DictReader(f) if r["source_family"] == "magic item"]
        keys = {r["id"] for r in rows}
        require(
            keys == routes.keys()
            and len(keys) == len(rows) == 258
            and len(required) == 140
            and required
            == {
                r["id"]
                for r in rows
                if "magic_item_attunement" in r["concept_refs"].split("|")
            }
            and len(preserved) == 174,
            "population",
        )
        e = Path(os.environ["E"])

        def clean():
            return not subprocess.check_output(["git", "status", "--porcelain"], cwd=e)

        require(clean(), "dirty engine")
        target = out.parent / "mixed-history-engine"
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
                target,
            ],
            cwd=e,
            check=True,
        )
        binary = target / "debug/attacks"
        ctrl = gate.load(prior / "summary.json")["controls"]

        def batch(label, ordered):
            src = out / (label + ".json")
            dest = out / (label + "-results.json")
            src.write_text(
                json.dumps(
                    dict(keys=ordered, required=sorted(required), bundle=str(bundle))
                )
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

        answers = batch("controls", ctrl)

        def hashes():
            return {
                p.name: gate.digest(p)
                for p in [binary, bridge, here / "host.py", here / "study.py"]
            }

        frozen = hashes()
        rest = sorted(keys - set(ctrl), reverse=os.environ["PYTHONHASHSEED"] == "93")
        answers.update(batch("transfer", rest))
        require(
            answers.keys() == keys
            and {k for k, d in answers.items() if not d.get("omitted")} == required,
            "requirements",
        )
        stats = dict(
            headers=len(keys),
            requirements=len(required),
            controls=len(ctrl),
            transfer=len(rest),
            stale=8 * len(required),
            prior=len(preserved),
            mixed=regression(binary, bundle, keys, required, routes),
        )
        expected = {
            "start": ["begin", "begin"],
            "minutes": ["blocked", "interval"],
            "used_for_inspection": ["blocked", "begin"],
            "focus": ["blocked", "interval"],
            "interruptions": ["blocked", "interrupt"],
            "contact": ["unknown", "begin"],
            "unknown_rest": ["unknown", "interval"],
            "observe": ["retain", "terminate"],
            "release": ["end", "release"],
            "cursed": ["blocked", "block"],
            "unknown_curse": ["unknown", "block"],
        }
        mandatory = {
            "death": ["end", "death"],
            "separation": ["end", "separation"],
            "replaced": ["end", "replace"],
        }
        undecided = {
            k: [
                "unknown",
                "recipient"
                if k not in {"observe", "release", "cursed", "unknown_curse"}
                else "terminate",
            ]
            for k in expected
        }
        outcomes = []
        resolved = []
        missing = []
        for k in sorted(required):
            eligible = not routes[k]["selectors"] or any(
                s["kind"] == "membership" for s in routes[k]["selectors"]
            )
            check = expected if eligible else undecided
            require(
                answers[k]
                == check | mandatory | {"unobserved": ["unknown", "terminate"]},
                f"outcome {k}: {answers[k]}",
            )
            (resolved if eligible else missing).append(k)
            outcomes.extend(v[0] for v in answers[k].values())
        stats.update(
            begin=outcomes.count("begin"),
            retained=outcomes.count("retain"),
            released=sum(answers[k]["release"][0] == "end" for k in required),
            blocked=outcomes.count("blocked"),
            unknown=outcomes.count("unknown"),
            exits=outcomes.count("end"),
            parity=len(outcomes),
        )
        require(pins == freeze() and hashes() == frozen and clean(), "input drift")
        del frozen["attacks"]
        report = dict(
            unsupported=missing,
            stats=stats,
            inputs=frozen,
            catalog=pins["catalog"],
            controls=ctrl,
            answers=digest(canonical(answers)),
        )
        (out / "summary.json").write_bytes(canonical(report) + b"\n")
        return stats

    mode = (
        "interval"
        if bridge.is_file()
        and (here / "host.py").is_file()
        and (bundle / "instance_lifecycle.json").is_file()
        else "absent"
    )
    with gate.experiment(
        "h5-rank-observed-intervals",
        here / "plan.json",
        prior / "summary.json",
        dict(observation=mode),
        pins,
        construct=construct,
    ) as receipt:
        print(receipt.stem, gate.load(receipt)["measurements"])


if __name__ == "__main__":
    run(Path(sys.argv[1]).resolve())
