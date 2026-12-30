"""Compare each saved Gold revision against the complete common program population."""

import os
from pathlib import Path
import csv
import json
import sys
import gate
from semantic_lifting import capabilities, ordinary, offers
from semantic_lifting.common_program import compile_all, SCHEMA
from semantic_lifting.gold_space import read_gold
from semantic_lifting.reviewed import canonical, digest, require, Review
from evals.semantic_lifting.srd_effects.composition.foundations.definitions.study import (
    parity,
)
from evals.semantic_lifting.srd_effects.composition.foundations.grant_reconciliation.study import (
    project,
)
from evals.semantic_lifting.srd_effects.composition.foundations.grant_reconciliation import (
    study as prior,
)

here = Path(__file__).resolve().parent
STAGES = dict(
    binding="RELEASE",
    definitions="DG",
    components="LG",
    advancement="CG",
    features="SG",
)


def freeze():
    return dict(
        prior.freeze(prior.here),
        **{name: gate.digest(os.environ[key]) for name, key in STAGES.items()},
    )


def experiment(pins, **options):
    return gate.experiment(
        "h4-graph-composition",
        here / "plan.json",
        prior.here / "comparison.json",
        dict(composition="scoped"),
        pins,
        **options,
    )


def check_programs(graph, units, expected):
    rows, holds = compile_all(graph, units)
    actual = {k: r["sha256"] for k, r in rows.items()}
    require(
        actual == expected
        and all(
            digest(canonical(r["program"])) == expected[k] for k, r in rows.items()
        ),
        "program drift",
    )
    return rows, holds


def drop_provider(graph, units, rows):
    edges = graph.edges
    count = 0
    for i, e in enumerate(edges):
        root = e["subject"]
        if (
            root not in rows
            or "offer" not in rows[root]["program"]["ports"]
            or not e.get("role", "").startswith("provider.")
        ):
            continue
        graph.edges = edges[:i] + edges[i + 1 :]
        try:
            offers.compile_offer(graph, units, root, SCHEMA)
        except Review:
            count += 1
        else:
            raise ValueError("unbound provider")
        finally:
            graph.edges = edges
    require(count, "no shared providers")
    return count


def run(out):
    frozen = freeze()
    paths = prior.inputs(prior.here)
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
        original_programs, baseline_holds = compile_all(untouched, u0)
        require(
            original_programs.keys() == from_parent, "payment overlay changed coverage"
        )
        with open(os.environ["GI"]) as f:
            constructed = {
                r["id"]
                for r in csv.DictReader(f)
                if r["kind"] == "spell" and r["status"] == "constructed"
            }

        expected = {k: r["sha256"] for k, r in original_programs.items()}
        require(
            len(expected) == 174
            and len(constructed) == 165
            and constructed <= expected.keys(),
            "parent population",
        )

        with open(os.environ["GI"]) as stream:
            index = {r["id"]: r for r in csv.DictReader(stream)}
        immediate = gate.load(bundle / "immediate.json")
        linked = {k: v["digest"] for k, v in immediate["grants"].items()}
        for key, row in original_programs.items():
            if key not in linked and "offer" in row["program"]["ports"]:
                linked[key] = immediate["attack"]
        require(
            len(linked) == 3
            and all(
                linked.get(k, index[k]["program_sha256"]) == v
                for k, v in expected.items()
            ),
            "historical program mismatch",
        )
        require(
            {k for k in expected if index[k]["program_sha256"] != expected[k]}
            == linked.keys(),
            "alternate receipt drift",
        )
        actions = sum(index[k]["kind"] != "spell" for k in expected)
        partial = sorted(k for k in expected if index[k]["status"] == "partial")
        require(len(partial) == 6 and actions == 8, "credited partial")

        def check_stage(g, units):
            rows, holds = check_programs(g, units, expected)
            require(
                set(holds) - rows.keys()
                == set(baseline_holds) - original_programs.keys(),
                "hold drift",
            )
            return rows, holds

        series = {"parent": len(expected)}
        for stage, key in STAGES.items():
            g, units = read_gold(Path(os.environ[key]).read_bytes(), frozen[stage])
            stage_rows, _ = check_stage(g, units)
            series[stage] = len(stage_rows)
        now = Path(os.environ["HG"]).read_bytes()
        previous, units = read_gold(now, frozen["gold"])
        existing = check_stage(previous, units)
        series["gold"] = len(existing[0])
        body, g, u = project(now, paths["relationships"], records)
        lineage = json.loads(now)["graph"]["sources"]
        current_sources = json.loads(body)["graph"]["sources"]
        require(
            current_sources["release"] == lineage["release"]
            and current_sources["overlays"]
            == lineage["overlays"]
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
        rows, holds = check_stage(g, u)
        current = standard(g)

        def funding(graph):
            return capabilities.profile(graph, rows, policy, current)

        candidate = funding(g)

        def compare(x, y):
            return [
                key for key in sorted(x.keys() | y.keys()) if x.get(key) != y.get(key)
            ]

        require(
            canonical([rows, holds]) == canonical(existing),
            "joint program or proof drift",
        )
        require(
            compare(current, old_menu) == ["proof"]
            and compare(candidate, old) == ["digest", "program"]
            and compare(candidate["program"], old["program"]) == ["proof"],
            "unexpected grant differences",
        )
        parity(g, bundle, bundle / "binding.json")
        shared = drop_provider(g, u, rows)
        edges = g.edges
        for key in linked:
            g.edges = [
                e
                for e in edges
                if not (e["subject"] == key and e["predicate"] == "supported_by")
            ]
            try:
                offers.compile_offer(g, u, key, SCHEMA)
            except Review:
                pass
            else:
                raise ValueError("uncited offer")
            finally:
                g.edges = edges
        stats = prior.controls(
            g, menu, funding, standard, current, candidate, records, out, bundle, frozen
        )
        stats.update(
            stages=len(series),
            spells=len(constructed),
            actions=actions,
        )
        require(frozen == freeze(), "pin drift")
        (out / "projection.gold").write_bytes(body)
        result = dict(
            stats=stats,
            providers_removed=shared,
            stages=series,
            revision=digest(body),
            previous=frozen["gold"],
            historical=historical,
            standard=digest(canonical(current)),
            funding=digest(canonical(candidate)),
            installed=digest(canonical(old)),
            proof_changes=sorted(
                k
                for k in rows
                if canonical(rows[k]["proof"])
                != canonical(original_programs[k]["proof"])
            ),
            programs=expected,
            partial=partial,
            distinct_receipts=sorted(linked),
        )
        (out / "summary.json").write_bytes(canonical(result) + b"\n")
        return stats

    with experiment(frozen, construct=construct) as receipt:
        print(receipt.stem, gate.load(receipt)["measurements"])


if __name__ == "__main__":
    run(Path(sys.argv[1]).resolve())
