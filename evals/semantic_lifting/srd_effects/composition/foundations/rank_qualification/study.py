"""Reconcile all reviewed heading restrictions against typed recipient selectors."""

import csv
import os
import sys
from pathlib import Path
from collections import Counter

import gate
from semantic_lifting import rank_qualification
from semantic_lifting.gold_space import read_gold, project_gold
from semantic_lifting.reviewed import Slice, Review, canonical, digest, require
from semantic_lifting.rank_payments import compile_payments
from ..definitions.projection import measure
from ..graph_composition.study import check_programs
from . import overlay

here = Path(__file__).resolve().parent
prior = here.parent / "rank_attunement"
compile_qualification = rank_qualification.compile_qualification


def freeze():
    d = Path(os.environ["AQD"])
    E = Path(os.environ["E"])
    paths = dict(
        gold=d / "projection.gold",
        edges=d / "relations.json",
        index=os.environ["AQI"],
        reader=prior / "reader.py",
        identity=here.parent / "definitions/projection.py",
        prior=here.parent / "graph_composition/summary.json",
        payment=os.environ["ATCTRL"],
        selector=Path(rank_qualification.__file__).with_name("applicability.py"),
        worker=E / "src/lifecycle/subscriptions/life/applicability.rs",
        operators=E / "src/operations.rs",
    )
    return {k: gate.digest(p) for k, p in paths.items()}


def admitted(pins, **kwargs):
    return gate.experiment(
        "h4-rank-qualification",
        here / "plan.json",
        prior / "summary.json",
        dict(projection="selectors"),
        pins,
        **kwargs,
    )


def implementation():
    return dict(
        compiler=gate.digest(rank_qualification.__file__),
        overlay=gate.digest(overlay.__file__),
    )


# Independent expectations, confined to evaluation. No runtime looks up item names.
GROUPS = {
    "Bard Cleric Druid": "staff_healing",
    "Cleric Druid Paladin": "necklace_prayer_beads",
    "Bard Cleric Druid Sorcerer Warlock Wizard": "staff_charming staff_swarming_insects_cloud",
    "Wizard": "hat_many_spells_opening",
    "Paladin": "holy_avenger",
    "Sorcerer Warlock Wizard": "robe_archmagi staff_power_opening staff_magi_opening",
    "Druid Sorcerer Warlock Wizard": "staff_fire staff_frost",
    "Druid": "staff_woodlands",
    "Cleric Paladin": "talisman_pure_good_opening",
}


def expected():
    oracle = {}
    for classes, items in GROUPS.items():
        for item in items.split():
            oracle["magic_" + item] = {
                (field, c)
                for c in classes.split()
                for field in ("membership", "scoped_tag")
            }
    for item in "pearl_power wand_fireballs_opening wand_lightning_bolts wand_paralysis wand_polymorph wand_web wand_war_mage".split():
        oracle["magic_" + item] = {
            ("spell_source", "trait"),
            ("spell_source", "feature"),
        }
    oracle["magic_dwarven_thrower"] = {
        ("species", "Dwarf"),
        ("active_bond", "Belt of Dwarvenkind"),
    }
    return oracle


def verify(g, program, rows):
    routes = program["ports"]["recipient_requirements"]["routes"]
    oracle = expected()
    require(routes.keys() == {e["subject"] for e in rows}, "route set")
    for row in rows:
        k = row["subject"]
        route = routes[k]
        require(route["state"] == row["state"], "heading changed")
        found = set()
        for s in route["selectors"]:
            ((op, field, value),) = s["tests"]
            require(
                op == "eq" and field == "value" and s["source"] == k,
                "invalid comparison",
            )
            if s["kind"] != "spell_source":
                value = g.nodes[value]["definition_witness"]["title"]
            found.add((s["kind"], value))
        require(
            found == oracle.get(k, set()) and len(found) == len(route["selectors"]),
            "wrong alternatives " + k,
        )
    return routes


def negative(g, units):
    examples = {e["predicate"]: e for e in g.edges if e["subject"] == "magic_wand_web"}
    fact = examples["recipient_fact"]
    header = examples["item_requirement_evidence"]

    def refused(edges, data=units):
        try:
            compile_qualification(Slice(g.nodes, edges, g.evidence), data)
        except Review:
            return 1
        raise Review("mutation accepted")

    n = refused(g.edges, units | {header["evidence"]: "changed"})
    for edge in (fact, header, examples["recipient_requirement"]):
        n += refused(g.edges + [edge])
        n += refused([e for e in g.edges if e is not edge])
    for update in [
        dict(field="origin"),
        dict(value="equipment"),
        dict(object=header["subject"]),
    ]:
        n += refused([e | update if e is fact else e for e in g.edges])
    return n


def run(out):
    pins = freeze()

    def construct():
        out.mkdir()
        d = Path(os.environ["AQD"])
        file = d / "projection.gold"
        g, units = read_gold(file.read_bytes(), pins["gold"])
        sources = gate.load(file)["graph"]["sources"]
        rows = gate.load(d / "relations.json")
        existing = [e for e in g.edges if e["predicate"] == "item_requirement_evidence"]
        require(
            sorted(existing, key=canonical) == sorted(rows, key=canonical),
            "heading mismatch",
        )
        with open(os.environ["AQI"]) as f:
            ids = [
                r["id"] for r in csv.DictReader(f) if r["source_family"] == "magic item"
            ]
        require(
            len(ids) == 258
            and len(set(ids)) == 258
            and sorted(ids) == sorted(e["subject"] for e in rows),
            "catalog drift",
        )
        overlay.recover_tag(g, units, gate.load(prior / "plan.json")["freeze"]["book"])
        controls = {
            "magic_amulet_health": "required",
            "magic_bag_holding": "no_header_requirement",
            "magic_staff_healing": "restricted",
            "magic_dwarven_thrower": "restricted",
            "magic_wand_web": "restricted",
        }
        sample = [e for e in rows if e["subject"] in controls]
        require({e["subject"]: e["state"] for e in sample} == controls, "controls")
        trial = Slice(
            g.nodes,
            [
                e
                for e in g.edges
                if e["predicate"] != "item_requirement_evidence"
                or e["subject"] in controls
            ],
            g.evidence,
        )
        overlay.settle(trial, units, sample)
        first = verify(trial, compile_qualification(trial, units), sample)
        frozen = implementation()
        additions = overlay.settle(g, units, rows)
        raw = project_gold(
            g,
            units,
            release=sources["release"],
            overlays=sources["overlays"] + [digest(canonical(additions))],
        )
        reopened, units = read_gold(raw, digest(raw))
        program = compile_qualification(reopened, units)
        routes = verify(reopened, program, rows)
        require(all(routes[k] == v for k, v in first.items()), "control drift")
        roots, owners = measure(reopened)
        require(
            {k for k, v in roots.items() if v == "magic item"} == set(ids),
            "lost definition",
        )
        preserved, _ = check_programs(
            reopened,
            units,
            gate.load(here.parent / "graph_composition/summary.json")["programs"],
        )
        require(
            digest(canonical(compile_payments(reopened, units))) == pins["payment"],
            "payment drift",
        )
        states = Counter(r["state"] for r in routes.values())
        kinds = Counter(
            k for r in routes.values() for k in {s["kind"] for s in r["selectors"]}
        )
        stats = dict(
            headers=len(routes),
            prior=len(preserved),
            evidence=len(owners),
            general=states["required"],
            restricted=states["restricted"],
            omitted=states["no_header_requirement"],
            class_groups=kinds["membership"],
            spell_sources=kinds["spell_source"],
            alternatives=kinds["active_bond"],
            negative=negative(trial, units),
            transfer=len(routes) - len(first),
        )
        require(
            tuple(stats.values()) == (258, 174, 1292, 119, 21, 118, 13, 7, 1, 10, 253),
            "unexpected coverage",
        )
        require(implementation() == frozen and freeze() == pins, "input drift")
        for name, data in [
            ("projection.gold", raw),
            ("relations.json", canonical(additions)),
            ("program.json", canonical(program)),
        ]:
            (out / name).write_bytes(data)
        report = dict(
            stats=stats,
            freeze=frozen,
            graph=digest(raw),
            program=digest(canonical(program)),
            relations=digest(canonical(additions)),
            roles=kinds,
            controls=sorted(first),
        )
        (out / "summary.json").write_bytes(canonical(report) + b"\n")
        return stats

    with admitted(pins, construct=construct) as receipt:
        print(receipt.stem, gate.load(receipt)["measurements"])


if __name__ == "__main__":
    run(Path(sys.argv[1]).resolve())
