"""Compare installed components and successful host controls with prior claims."""

import os
import csv
from hashlib import sha256
import sys
import subprocess
from pathlib import Path
import gate
from semantic_lifting import capabilities
from semantic_lifting.common_program import compile_all
from semantic_lifting.gold_space import read_gold
from semantic_lifting.reviewed import require, canonical
from evals.semantic_lifting.srd_effects.composition.foundations.host_coverage.study import (
    pins,
    parity,
)

here = Path(__file__).resolve().parent


def classify(rows, graph, menu, deployed, data):
    # Reconcile observed roles by exact source and action links, never display text.
    seen = data["observations"]
    installed = data["installed"]
    require(
        set(installed["funding"]) == deployed["predicates"].keys(),
        "source projection drift",
    )
    forms = menu["forms"]
    require(seen["forms"].keys() <= forms.keys(), "unknown settled form")
    result = {}
    for key, row in rows.items():
        reader = row["reader"]
        if reader == "standard":
            members = {f for f, x in forms.items() if x["root"] == key}
            require(members, "empty action")
            result[key] = dict(
                members=sorted(members), observed=sorted(members & seen["forms"].keys())
            )
        elif reader == "funding":
            if key in deployed["predicates"]:
                channel = "payment"
                keys = {key}
            elif key in deployed["program"]["ports"]["funding"]["accounts"]:
                channel = "spent"
                keys = {key}
            else:
                channel = "selection"
                keys = {
                    s
                    for s in deployed["selected"]
                    if key in graph.links(s, "uses_concept")
                }
            require(keys, ("unverified funding source", key))
            scope = "spent" if channel == "spent" else "payment"
            result[key] = dict(
                channel=channel,
                members=sorted(keys),
                observed=sorted(keys & seen[scope].keys()),
            )
        else:
            kind = {
                "activated": "grants",
                "interventions": "charged",
                "offers": "committed",
            }[reader]
            candidates = set(installed[reader])
            matches = {
                k
                for k in candidates
                if key == k
                or (
                    reader == "activated"
                    and k.startswith(key + ".")
                    and k in installed["alternatives"]
                )
            }
            require(len(matches) <= 1, "ambiguous installed feature")
            result[key] = dict(
                members=sorted(matches), observed=sorted(matches & seen[kind].keys())
            )
    return result


def run(out):
    root = Path(os.environ["U"])
    bundle = Path(os.environ["AB"])
    os.environ["HI"] = os.environ["FI"]

    def freeze():
        return dict(
            pins(),
            reference=gate.digest(
                root / "apps/live-control-ui/src/players/equipment.json"
            ),
        )

    frozen = freeze()

    def construct():
        out.mkdir()
        require(__debug__ and not os.getenv("PYTHONOPTIMIZE"), "assertions disabled")
        require(
            bundle.resolve()
            == (root / "apps/live_control_server/services/attack_bundle").resolve(),
            "host path",
        )
        build = out.parent / "worker"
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
                str(build),
            ],
            cwd=os.environ["E"],
            check=True,
        )
        graph, units = read_gold(Path(os.environ["HG"]).read_bytes(), frozen["gold"])
        parity(graph, bundle, bundle / "binding.json")
        with open(os.environ["FI"]) as f:
            catalog = {r["id"]: r for r in csv.DictReader(f)}
        rows = {
            k: r
            for k, r in catalog.items()
            if not r["buddy_route"]
            and (r["status"] in {"constructed", "partial"} or r["reader"] == "funding")
        }
        require(len(rows) == 27, "prior claim drift")
        program = gate.load(bundle / "standard.json")
        require(
            gate.digest(bundle / "standard.json")
            == gate.load(here.parent / "control-proof.json")["program"],
            "menu drift",
        )
        menu = program["ports"]["standard"]
        require(
            set(menu["roots"]) == {k for k, v in rows.items() if v["kind"] == "action"},
            "menu change",
        )
        compiled, _ = compile_all(graph, units)
        profile = capabilities.profile(
            graph, compiled, gate.load(bundle / "economy.json"), program
        )
        deployed = gate.load(bundle / "funding.json")
        (out / "derived.json").write_bytes(canonical(profile))
        for value in [profile, deployed]:
            require(
                sha256(canonical(value["program"])).hexdigest() == value["digest"],
                "invalid program pin",
            )
        source = gate.load(here.parent / "relationships.json")["menu"]
        boundary = dict(
            ordinary="ordinary" in graph.nodes[source],
            authorizations=sum(e["predicate"] == capabilities.REL for e in graph.edges),
            rebuilt=len(profile["predicates"]),
            installed=len(deployed["predicates"]),
            alternatives=len(deployed["program"]["ports"]["funding"]["choices"]),
            identical=canonical(profile) == canonical(deployed),
        )
        require(
            boundary
            == dict(
                ordinary=False,
                authorizations=0,
                rebuilt=0,
                installed=8,
                alternatives=18,
                identical=False,
            ),
            str(boundary),
        )
        (out / "boundary.json").write_bytes(canonical(boundary) + b"\n")
        env = dict(
            os.environ,
            BUDDY_ATTACK_WORKER=str(build / "debug/attacks"),
            PYTEST_DISABLE_PLUGIN_AUTOLOAD="1",
            PYTHONPATH=os.pathsep.join([str(root), str(root / "src")]),
        )
        path = out / "actual.json"
        subprocess.run(
            [sys.executable, str(here / "host.py"), str(path)],
            cwd=root,
            check=True,
            env=env,
        )
        data = gate.load(path)
        result = classify(rows, graph, menu, deployed, data)
        (out / "summary.json").write_bytes(
            canonical(
                dict(
                    reconciliation=result,
                    comparison=boundary,
                    observations=gate.digest(path),
                    tests=data["tests"],
                    incidental=sorted(
                        k
                        for k, r in menu["forms"].items()
                        if r["root"] not in menu["roots"]
                    ),
                )
            )
            + b"\n"
        )
        observed = data["observations"]
        require(frozen == freeze(), "input drift")
        return dict(
            candidates=len(rows),
            roots=len(menu["roots"]),
            forms=len(menu["forms"]),
            tests=data["tests"],
            observations=sum(map(len, observed.values())),
        )

    with gate.experiment(
        "h4-action-host",
        here / "plan.json",
        here.parent / "equipment_host/summary.json",
        dict(actions="tested"),
        frozen,
        construct=construct,
    ) as receipt:
        print(receipt.stem, gate.load(receipt)["measurements"])


if __name__ == "__main__":
    run(Path(sys.argv[1]).resolve())
