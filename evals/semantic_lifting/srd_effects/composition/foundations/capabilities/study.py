"""Compare a published Gold revision with the existing accepted economic profile."""

import json
import sys
from pathlib import Path

import gate
from semantic_lifting.common_program import compile_all
from semantic_lifting.gold_space import read_gold
from semantic_lifting.reviewed import Review, canonical

HERE = Path(__file__).parent
PARTY = HERE.parent / "party"


def run(gold, bundle, catalog, out, transfer=None):
    inputs = dict(
        gold=gold,
        menu=bundle / "standard.json",
        funding=bundle / "funding.json",
        choices=PARTY / "builds.py",
        catalog=catalog,
    )
    frozen = {k: gate.digest(v) for k, v in inputs.items()}

    def construct():
        graph, units = read_gold(gold.read_bytes(), frozen["gold"])
        from semantic_lifting.capabilities import attach, profile
        from semantic_lifting.gold_space import project_gold
        from semantic_lifting.reviewed import digest, require

        records = gate.load(HERE / "sources.json")
        if transfer:
            extra = gate.load(transfer)
            require(not records.keys() & extra.keys(), "duplicate source")
            records.update(extra)
        attach(graph, records)
        src = json.loads(gold.read_bytes())["graph"]["sources"]
        revised = project_gold(
            graph,
            units,
            release=src["release"],
            overlays=src["overlays"] + [digest(canonical(records))],
        )
        graph, units = read_gold(revised, digest(revised))
        rows, holds = compile_all(graph, units)

        def build():
            return profile(
                graph,
                rows,
                gate.load(bundle / "economy.json"),
                gate.load(bundle / "standard.json"),
            )

        release = build()
        f = release["program"]["ports"]["funding"]
        old = gate.load(bundle / "funding.json")
        prior = old["program"]["ports"]["funding"]
        for field in ["accounts", "choices"]:
            for k, v in prior[field].items():
                require(f[field][k] == v, "parity " + k)
        for k, v in old["predicates"].items():
            require(release["predicates"][k] == v, "binding " + k)
        negative = 0
        for role in [
            "shared_second_wind_resource",
            "always_prepared_by_druidic_feature",
            "alternative_slot_route",
            "resource_limit_context",
            "forest_gnome_spell_separate_trait_resource_context",
        ]:
            original = graph.edges
            graph.edges = [e for e in original if e.get("role") != role]
            try:
                build()
            except (ValueError, KeyError, Review):
                negative += 1
            else:
                raise AssertionError(role)
            finally:
                graph.edges = original
        out.mkdir(exist_ok=True)
        for key, data in [("funding", release), ("holds", holds)]:
            (out / (key + ".json")).write_bytes(canonical(data))
        print("Gold", digest(revised), "profile", digest(canonical(release)))
        return dict(
            sources=len(release["predicates"]),
            prior=len(prior["choices"]),
            alternatives=len(f["choices"]),
            programs=len({v["action"] for v in f["choices"].values()}),
            negative=negative,
        )

    with gate.experiment(
        "h4-capability-construction",
        HERE / "plan.json",
        PARTY / "expected.sha256",
        dict(construction="composed"),
        frozen,
        construct=construct,
    ) as receipt:
        print(receipt.stem, gate.load(receipt)["measurements"])


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
