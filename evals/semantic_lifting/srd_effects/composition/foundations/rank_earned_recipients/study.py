"""Test earned feature sources and independent active instances against observed intervals."""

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
from semantic_lifting.rank_fixed import compile_fixed

here = Path(__file__).resolve().parent
prior = here.parent / "rank_observed_intervals"


def freeze():
    root = Path(os.environ["R"])
    host = Path(os.environ["FCR"]) / "apps/live_control_server/services"
    engine = Path(os.environ["E"])
    bundle = host / "attack_bundle"
    paths = dict(
        catalog=os.environ["QJI"],
        gold=Path(os.environ["LXD"]) / "projection.gold",
        cases=root / os.environ["IFF"] / "study.py",
        probe=root / os.environ["IFF"] / "host.py",
        fixture=root / os.environ["IVF"] / "host.py",
        compiler=root / "semantic_lifting/rank_fixed.py",
        fixed_proof=root / os.environ["F"] / "rank_fixed_worker" / "summary.json",
        qualification=root / os.environ["F"] / "rank_qualification" / "overlay.py",
    )
    for k in "life attacks allocation interactions selectors subscriptions progression fixed_choices recipient_requirements instance_limits instance_lifecycle".split():
        paths[k] = bundle / (k + ".json")
    for k in "combat_inventory.py player_inventory/active_items.py player_inventory/intervals.py player_inventory/projection.py player_inventory/service.py player_inventory/references.py player_inventory/recipient.py player_inventory/item_references.json progression.py action_economy.py attack_worker.py".split():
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
    bundle = host / "apps/live_control_server/services/attack_bundle"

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
        with open(os.environ["QJI"]) as f:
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
        baseline = gate.load(prior / "summary.json")
        ctrl = baseline["controls"] + ["magic_pearl_power", "magic_dwarven_thrower"]
        links = sorted(
            (e for e in g.edges if e["predicate"] == "grants_outside_limit"),
            key=lambda e: (e["subject"], e["object"]),
        )
        require(
            len(links) == 47
            and digest(canonical(compile_fixed(g))) == pins["fixed_choices"],
            "grant definition drift",
        )
        missing = set(baseline["unsupported"])
        sources = sorted({e["subject"] for e in links})
        require(len(sources) == 10 and len(missing) == 8, "source drift")

        def batch(label, ordered):
            src = out / (label + ".json")
            dest = out / (label + "-results.json")
            src.write_text(
                json.dumps(dict(keys=ordered, required=sorted(required), links=links))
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
            and {k for k, d in answers.items() if d != [{"omitted": True}]} == required,
            "requirements",
        )
        facts = {}
        for k in sorted(required):
            first, *attempts = answers[k]
            if k not in missing:
                require(
                    first["before"] == first["after"] == "begin" and not attempts,
                    "prior decision " + k,
                )
                continue
            require(
                first["before"] == "unknown" and not first["earned"], "unearned source"
            )
            if attempts:
                require(
                    len(attempts) == len(links) and first["after"] == "unknown",
                    "unearned spell",
                )
                for attempt in attempts:
                    require(
                        attempt["before"] == "unknown"
                        and attempt["after"] == "begin"
                        and attempt["matched"] == [["spell_source", "feature"]],
                        "wrong feature",
                    )
                facts[k] = "spell_source"
            else:
                require(
                    first["after"] == "begin"
                    and len(first["matched"]) == 1
                    and first["matched"][0][0] == "active_bond",
                    "independent bond",
                )
                facts[k] = "active_bond"
        require(facts.keys() == missing, "missing scope")
        stats = dict(
            headers=len(keys),
            requirements=len(required),
            controls=len(ctrl),
            transfer=len(rest),
            prior=len(preserved),
            links=len(links),
            sources=len(sources),
            gained=len(facts),
            abstained=sum(
                first[0].get("after") == "unknown" for first in answers.values()
            ),
            bonds=list(facts.values()).count("active_bond"),
            omissions=len(keys - required),
            parity=sum(len(answers[k]) for k in required),
        )
        require(
            stats["bonds"] == 1 and stats["abstained"] == 7 and stats["parity"] == 469,
            "count drift",
        )
        require(pins == freeze() and hashes() == frozen and clean(), "input drift")
        del frozen["attacks"]
        report = dict(
            witnesses=facts,
            stats=stats,
            inputs=frozen,
            catalog=pins["catalog"],
            controls=ctrl,
            sources=sources,
            answers=digest(canonical(answers)),
        )
        (out / "summary.json").write_bytes(canonical(report) + b"\n")
        return stats

    mode = (
        "earned"
        if all(
            p.is_file()
            for p in [
                bridge,
                here / "host.py",
                bundle / "fixed_choices.json",
                bundle / "instance_lifecycle.json",
            ]
        )
        else "absent"
    )
    with gate.experiment(
        "h5-rank-earned-recipients",
        here / "plan.json",
        prior / "summary.json",
        dict(observation=mode),
        pins,
        construct=construct,
    ) as receipt:
        print(receipt.stem, gate.load(receipt)["measurements"])


if __name__ == "__main__":
    run(Path(sys.argv[1]).resolve())
