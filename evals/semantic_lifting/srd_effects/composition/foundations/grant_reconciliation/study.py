from pathlib import Path
import os
import gate
from evals.semantic_lifting.srd_effects.composition.foundations.host_coverage.study import (
    pins,
)

from semantic_lifting import capabilities, ordinary
from semantic_lifting.common_program import compile_all
from semantic_lifting.gold_space import read_gold, project_gold
from semantic_lifting.reviewed import canonical, digest, require, Review
import subprocess
import sys
import json
import csv

here = Path(__file__).resolve().parent


def inputs(here):
    activations = here.parent.parent / "activated/projection"
    return dict(
        parent=Path(os.environ["GOLD"]),
        relationships=here.parent / "relationships.json",
        sources=here.parent / "capabilities/sources.json",
        transfer=here.parent / "capabilities/transfer.json",
        programs=activations / "transfer-programs.json",
        evidence=activations / "transfer-sources.json",
        reference=Path(os.environ["U"])
        / "apps/live-control-ui/src/players/equipment.json",
    )


def freeze(here):
    os.environ["HI"] = os.environ["GI"]
    return dict(pins(), **{k: gate.digest(v) for k, v in inputs(here).items()})


def project(raw, roles=None, records=None):
    graph, units = read_gold(raw, digest(raw))
    parent = json.loads(raw)["graph"]["sources"]
    overlays = parent["overlays"].copy()
    if roles is not None:
        ordinary.attach(graph, gate.load(roles))
        overlays.append(gate.digest(roles))
    if records is not None:
        capabilities.attach(graph, records)
        overlays.append(digest(canonical(records)))
    body = project_gold(graph, units, release=parent["release"], overlays=overlays)
    reopened, units = read_gold(body, digest(body))
    return body, reopened, units


def remove_one(graph, menu, funding, standard):
    # Removing an authorization may validly compile fewer grants. The lost
    # source must never survive. Dropping a required menu form must refuse.
    edges = graph.edges
    count = 0
    for i, edge in enumerate(edges):
        grant = edge["predicate"] == capabilities.REL
        if not grant and not (edge["subject"] == menu and edge.get("role") == "form"):
            continue
        graph.edges = edges[:i] + edges[i + 1 :]
        try:
            if grant:
                missing = edge["subject"]
                reduced = funding(graph)
                require(
                    missing not in reduced["predicates"]
                    and all(
                        missing not in r["sources"]
                        for r in reduced["program"]["ports"]["funding"][
                            "choices"
                        ].values()
                    ),
                    "stale grant",
                )
            else:
                try:
                    standard(graph)
                except Review:
                    pass
                else:
                    raise ValueError("stale form")
            count += 1
        finally:
            graph.edges = edges
    return count


def run(out):
    frozen = freeze(here)
    paths = inputs(here)
    bundle = Path(os.environ["AB"])

    def construct():
        out.mkdir()
        require(__debug__ and not os.getenv("PYTHONOPTIMIZE"), "assertions disabled")
        host = Path(os.environ["U"])
        require(
            bundle.resolve()
            == (host / "apps/live_control_server/services/attack_bundle").resolve(),
            "host path",
        )
        base = paths["parent"].read_bytes()
        menu = gate.load(paths["relationships"])["menu"]
        initial = gate.load(paths["sources"])
        new = gate.load(paths["transfer"])
        require(not initial.keys() & new.keys(), "duplicate provider")
        records = initial | new
        policy = gate.load(bundle / "economy.json")
        grants = gate.load(paths["programs"])["grants"]
        evidence = gate.load(paths["evidence"])

        def standard(graph):
            return ordinary.compile_actions(graph, menu, policy, grants, evidence)

        raw, graph, _ = project(base, roles=paths["relationships"])
        old_menu = standard(graph)
        require(
            digest(raw) == gate.load(here.parent / "control-proof.json")["graph"]
            and canonical(old_menu) == (bundle / "standard.json").read_bytes(),
            "historical menu",
        )
        raw, graph, units = project(base, records=records)
        rows, holds = compile_all(graph, units)
        old = capabilities.profile(graph, rows, policy, old_menu)
        require(
            canonical(old) == (bundle / "funding.json").read_bytes(),
            "historical funding",
        )
        historical = digest(raw)
        from_parent = set(rows)
        untouched, u0 = read_gold(base, frozen["parent"])
        original_programs, _ = compile_all(untouched, u0)
        require(
            original_programs.keys() == from_parent, "payment overlay changed coverage"
        )
        with open(os.environ["GI"]) as f:
            constructed = {
                r["id"]
                for r in csv.DictReader(f)
                if r["kind"] == "spell" and r["status"] == "constructed"
            }
        now = Path(os.environ["HG"]).read_bytes()
        previous, units = read_gold(now, frozen["gold"])
        existing = compile_all(previous, units)
        body, g, u = project(now, paths["relationships"], records)
        prior = json.loads(now)["graph"]["sources"]
        current_sources = json.loads(body)["graph"]["sources"]
        require(
            current_sources["release"] == prior["release"]
            and current_sources["overlays"]
            == prior["overlays"]
            + [frozen["relationships"], digest(canonical(records))],
            "lineage",
        )
        require(
            g.edges[: len(previous.edges)] == previous.edges
            and all(
                node == g.nodes[k] for k, node in previous.nodes.items() if k != menu
            ),
            "prior facts",
        )
        original = g.nodes[menu].copy()
        del original["ordinary"]
        require(
            original == previous.nodes[menu]
            and g.nodes.keys() == previous.nodes.keys(),
            "menu overwritten",
        )
        rows, holds = compile_all(g, u)
        current = standard(g)

        def funding(graph):
            return capabilities.profile(graph, rows, policy, current)

        candidate = funding(g)

        def compare(x, y):
            return [
                key for key in sorted(x.keys() | y.keys()) if x.get(key) != y.get(key)
            ]

        def programs(x, y):
            return dict(
                missing=sorted(x.keys() - y.keys()),
                extra=sorted(y.keys() - x.keys()),
                changed=sorted(
                    k for k in x.keys() & y.keys() if canonical(x[k]) != canonical(y[k])
                ),
            )

        def coverage(p):
            return dict(programs=len(p), missing=sorted(constructed - p.keys()))

        result = dict(
            previous=coverage(existing[0]),
            parent=coverage(original_programs),
            joint=coverage(rows),
            previous_delta=programs(original_programs, existing[0]),
            joint_delta=programs(existing[0], rows),
            menu_changed=compare(current, old_menu),
            funding_changed=compare(candidate, old),
            funding_program=compare(candidate["program"], old["program"]),
            menu=digest(canonical(current)),
            funding=digest(canonical(candidate)),
            expected_funding=digest(canonical(old)),
            historical=historical,
            failures={k: holds[k] for k in existing[0].keys() - rows.keys()},
        )

        require(
            result["menu_changed"] == ["proof"]
            and result["funding_changed"] == ["digest", "program"]
            and result["funding_program"] == ["proof"],
            "changed semantics",
        )
        require(
            result["joint_delta"]
            == dict(missing=["action_attack"], extra=[], changed=[])
            and len(result["previous"]["missing"]) == 15
            and not result["parent"]["missing"],
            "revisit refusal",
        )
        result["releasable"] = False
        result["changed_bodies"] = [
            k
            for k in result["previous_delta"]["changed"]
            if original_programs[k]["sha256"] != existing[0][k]["sha256"]
        ]
        result["changed_owners"] = {
            k: sorted(
                set(original_programs[k]["proof"][0]["proof"])
                ^ set(existing[0][k]["proof"][0]["proof"])
            )
            for k in result["previous_delta"]["changed"]
        }
        with open(os.environ["GI"]) as f:
            keys = {r["id"] for r in csv.DictReader(f)}
        require(
            records.keys() <= keys
            and set(current["ports"]["standard"]["roots"]) <= keys,
            "unindexed relationship",
        )
        n = remove_one(g, menu, funding, standard)
        require(n == 32, "role count")
        for role in (
            "shared_second_wind_resource",
            "always_prepared_by_druidic_feature",
            "alternative_slot_route",
            "resource_limit_context",
            "forest_gnome_spell_separate_trait_resource_context",
        ):
            edges = g.edges
            g.edges = [e for e in edges if e.get("role") != role]
            try:
                funding(g)
            except (Review, KeyError, ValueError):
                n += 1
            else:
                raise ValueError(role)
            finally:
                g.edges = edges
        require(standard(g) == current and funding(g) == candidate, "restoration drift")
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
        env = dict(
            os.environ,
            BUDDY_ATTACK_WORKER=str(build / "debug/attacks"),
            PYTEST_DISABLE_PLUGIN_AUTOLOAD="1",
            PYTHONPATH=os.pathsep.join([str(host), str(host / "src")]),
        )

        def probe(script, destination):
            subprocess.run(
                [sys.executable, str(script), str(destination)],
                cwd=host,
                check=True,
                env=env,
            )

        env["BASELINE"] = os.environ["GI"]
        (out / "binding.json").write_bytes((bundle / "binding.json").read_bytes())
        probe(here.parent / "binding/host.py", out)
        require(gate.digest(out / "transfer.json") == frozen["sample"], "party drift")
        probe(here.parent / "action_host/host.py", out / "host.json")
        require(
            gate.digest(out / "host.json")
            == gate.load(here.parent / "action_host/summary.json")["observations"],
            "provider drift",
        )
        p = current["ports"]["standard"]
        stats = dict(
            roots=len(p["roots"]),
            forms=len(p["forms"]),
            sources=len(records),
            payments=len(candidate["program"]["ports"]["funding"]["choices"]),
            actors=len(gate.load(out / "transfer.json")["actors"]),
            negative=n,
        )
        require(freeze(here) == frozen, "release drift")

        result["stats"] = stats
        (out / "comparison.json").write_bytes(canonical(result) + b"\n")
        return stats

    with gate.experiment(
        "h4-grant-reconciliation",
        here / "plan.json",
        here.parent / "action_host/summary.json",
        dict(lineage="joined"),
        frozen,
        construct=construct,
    ) as receipt:
        print(receipt.stem, gate.load(receipt)["measurements"])


if __name__ == "__main__":
    run(Path(sys.argv[1]).resolve())
