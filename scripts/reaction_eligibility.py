"""Offline eligibility probe. Run with the revision 5 archive and a fresh output."""

import csv
import json
import os
import sys
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile

from scripts import delayed_damage_projection as prior
from scripts import spell_projection as portfolio
from scripts.lifecycle_build import renamed
from scripts.projection_probe import controls, indexed
from semantic_lifting.reaction import compile_windows, discover_windows, project_window
from semantic_lifting.reviewed import Review, canonical, digest, require
from semantic_lifting.srd_program import Slice

DATA = prior.DATA.parent / "reaction_eligibility"
FAMILY = "srd-reaction-eligibility"
CHAIN = [
    "line",
    "restore",
    "group",
    "cover",
    "wave",
    "fixed_area",
    "hit_duration",
    "save_condition",
    "condition_hit",
    "temporary",
    "secondary",
    "lethal",
    "cleanse",
    "prevention",
    "type_save",
    "mixed_save",
    "component_pools",
    "next_attack",
    "delayed_damage",
]


def inputs(om, archive):
    root = om / "Docs/Plans/RulesGraph"
    return {
        "archive": archive,
        "patch": root / f"{FAMILY}.json",
        "protocol": om / "Research/preflight" / f"{FAMILY}.md",
        "audit": DATA.parent / "spell_coverage/results/spells.csv",
        "prior": portfolio.DATA / "projection.csv",
        "delta": DATA.parent / "poison_spray/gain.csv",
        "probe": Path(__file__).with_name("projection_probe.py"),
        "parent_runner": Path(prior.__file__),
        "bindings": root / "srd-evidence-bindings.json",
        "ignition": root / "srd-ignition.json",
        **{k: root / ("srd-" + k.replace("_", "-") + ".json") for k in CHAIN},
    }


def exclusions(g, key, units):
    def rejected(graph):
        try:
            project_window(graph, key, units)
        except Review:
            return 1
        raise AssertionError("unverified window")

    n = 0
    for edge in g.edges:
        if edge["subject"] == key and edge.get("role", "").startswith("reaction_"):
            n += rejected(Slice(g.nodes, [e for e in g.edges if e != edge], g.evidence))
            n += rejected(
                Slice(g.nodes, [*g.edges, dict(edge, object="turn")], g.evidence)
            )
    event = g.nodes[key]["reaction_event"]
    for k in [
        key,
        "reaction_limit",
        "reaction_timing",
        "reaction_trigger",
        "spell_one_slot_per_turn",
        "spell_slot_expenditure",
    ]:
        n += rejected(
            Slice(
                g.nodes,
                [
                    e
                    for e in g.edges
                    if not (e["subject"] == k and e["predicate"] == "supported_by")
                ],
                g.evidence,
            )
        )
    for patch in (
        {"kind": "hit"},
        {"reactor": "other"},
        {"range_feet": 0},
        {"casting_source": ""},
        {"self_alternative": 1},
        {"visible_creature": "absent"},
        {"extra": "interrupt"},
    ):
        node = dict(g.nodes[key], reaction_event={**event, **patch})
        n += rejected(Slice({**g.nodes, key: node}, g.edges, g.evidence))
    for k, attr, value in [
        ("reaction_limit", "reset", "turn_end"),
        ("reaction_timing", "default", "before"),
        ("reaction_trigger", "any_turn", False),
        ("reaction_trigger", "any_turn", 1),
        ("spell_slot_expenditure", "slots_spent_on_cast", True),
        ("spell_slot_expenditure", "requires_slot_at_least_spell_level", 1),
        ("spell_one_slot_per_turn", "applies_to_slotless_casts", 0),
        ("spell_one_slot_per_turn", "slot_spends_for_casting_per_turn", True),
        ("spell_one_slot_per_turn", "slot_spends_for_casting_per_turn", 2),
    ]:
        node = g.nodes[k]
        changed = dict(node, mechanics={**node["mechanics"], attr: value})
        n += rejected(Slice({**g.nodes, k: changed}, g.edges, g.evidence))
    return n


def paired(paths, state, *, observe=None):
    raw = paths["archive"].read_bytes()
    root = paths["patch"].parent
    for name in portfolio.PATCHES:
        raw = portfolio.successor(
            raw, json.loads((root / f"srd-{name}.json").read_bytes())
        )
    raw = prior.successor(
        raw, json.loads((root / "srd-poison-spray.json").read_bytes())
    )
    require(digest(raw) == prior.GRAPH, "parent")
    for k in ["ignition", *CHAIN]:
        raw = portfolio.successor(raw, json.loads(paths[k].read_bytes()))
    with ZipFile(BytesIO(raw)) as z:
        m = json.loads(z.read("release-manifest.json"))
        rows = json.loads(
            z.read(
                "source/ingestion/"
                + m["replay_revision"]
                + "/joins/joined.evidence_units.json"
            )
        )["units"]
        units = {u["unit_id"]: u["text"] for u in rows}

    def inventory(data, *, check=False):
        graph, meta = portfolio.project(data, portfolio.descriptor(data))
        graph = prior.bind(
            graph,
            meta,
            json.loads(paths["bindings"].read_bytes()),
            Path(os.environ["M32"]),
        )
        g = indexed(graph)
        found = portfolio.discover(graph, meta)
        if check:
            state["opaque"], state["omissions"] = controls(graph, meta, found)
        found = prior.grants(g, prior.conditions(g, prior.extend(g, found)))
        routes = {
            k: digest(canonical(next(iter(v.values())))) if v else ""
            for k, (v, _) in found.items()
        }
        return graph, routes, discover_windows(g, units), meta

    _, before, old, _ = inventory(raw)
    require(
        not old
        and digest(canonical(before))
        == "d25be12ca4476625455202e55e733cd0323b71cdfb7eabbcc7804840022ae1e4",
        "baseline drift",
    )
    successor = portfolio.successor(raw, json.loads(paths["patch"].read_bytes()))
    graph, routes, windows, meta = inventory(successor, check=True)
    if observe is not None:
        observe(graph, units)
    audit = {
        r["spell"] for r in csv.DictReader(paths["audit"].read_text().splitlines())
    }
    require(
        len(audit) == 339 and routes == before and routes.keys() == audit,
        "portfolio drift",
    )
    names = {key: f"alias-{i}" for i, key in enumerate(routes)}
    other = renamed(graph, names)
    for name in names.values():
        other.nodes[name]["name"] = name
    alt = discover_windows(indexed(other), units)
    require(alt.keys() == {names[k] for k in windows}, "window aliases")
    for key, w in windows.items():
        expected_alias = renamed(Slice({}, [w], {}), names).edges[0]
        expected_alias["edges"].sort()
        require(
            canonical(expected_alias) == canonical(alt[names[key]]),
            "identity-dependent eligibility",
        )

    # Score only after discovery. Never send this oracle to the compiler.
    def expected(kind, reactor, visible, own):
        return {
            "kind": kind,
            "reactor": reactor,
            "visible_creature": visible,
            "self_alternative": own,
            "range_feet": 60,
        }

    require(
        {k: w["event"] for k, w in windows.items()}
        == {
            "spell_hellish_rebuke": expected(
                "damage_taken", "recipient", "source", False
            ),
            "spell_feather_fall": expected("fall", "either", "subject", True),
        },
        "wrong event inventory",
    )
    negatives = sum(exclusions(graph, k, units) for k in windows)
    meta["physical_bindings"] = digest(paths["bindings"].read_bytes())
    rev = digest((portfolio.ROOT / "semantic_lifting/reaction.py").read_bytes())
    state.update(
        graph=digest(successor),
        routes=routes,
        windows=compile_windows(graph, meta, windows, rev),
    )
    return {
        "spells": len(routes),
        "opaque": state["opaque"],
        "omissions": state["omissions"],
        "retained": sum(map(bool, routes.values())),
        "triggers": len(windows),
        "aliases": len(alt),
        "exclusions": negatives,
    }


def main():
    om = Path(os.environ["OM"])
    sys.path.insert(0, str(om))
    from Research.preflight import gate

    paths = inputs(om, Path(sys.argv[1]))
    frozen = {k: gate.digest(p) for k, p in paths.items()}
    state = {}
    with gate.experiment(
        FAMILY,
        DATA / "plan.json",
        paths["archive"],
        {"graph": "successor", "selection": "portfolio"},
        frozen,
        construct=lambda: paired(paths, state),
    ) as receipt:
        require(frozen == {k: gate.digest(p) for k, p in paths.items()}, "input drift")
        with Path(sys.argv[2]).open("xb") as out:
            out.write(canonical(state))
        print(
            receipt.stem,
            state["graph"],
            state["windows"]["canonical_sha256"],
            json.loads(receipt.read_bytes())["measurements"],
        )


if __name__ == "__main__":
    main()
