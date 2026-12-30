"""Reconcile all selectable and scheduled permanent increases against the existing release."""

from pathlib import Path
import csv
import os
import sys

import gate
from semantic_lifting.gold_space import project_gold, read_gold
from semantic_lifting.rank_advances import terms, compile_advances, verify_edges
from semantic_lifting.reviewed import canonical, digest, require, Review
from ..graph_composition.study import check_programs

here = Path(__file__).resolve().parent


def freeze():
    return dict(
        gold=gate.digest(os.environ["AXG"]),
        index=gate.digest(os.environ["AXI"]),
        program=gate.digest(os.environ["RCPROGRAM"]),
        book=gate.digest(os.environ["SRD"]),
        option=gate.digest("semantic_lifting/first_level.py"),
        actor=gate.digest("semantic_lifting/first_level_actor.py"),
        allocation=gate.digest(os.environ["SXPROGRAM"]),
        skills=gate.digest(os.environ["SKPROGRAM"]),
        compiler=gate.digest("semantic_lifting/rank_feat_choices.py"),
        grants=gate.digest(os.environ["GKPROGRAM"]),
        elections=gate.digest(os.environ["FTPROGRAM"]),
    )


def compare(port, axes, options):
    rules = port["rules"]
    all_axes = sorted(axes)
    require(len(options) == 17 and len(all_axes) == 6, "population")
    require(
        set(port["selected"])
        == {k for k, v in options.items() if v["category"] in {"General", "Epic Boon"}},
        "ownership",
    )
    for owner, key in port["selected"].items():
        if owner == "feat_ability_score_improvement":
            expected = (all_axes, [[1, 1], [2]], 20)
        elif owner == "feat_grappler":
            expected = (["dexterity", "strength"], [[1]], 20)
        elif owner == "boon_irresistible_offense":
            expected = (["dexterity", "strength"], [[1]], 30)
        elif owner == "boon_spell_recall":
            expected = (["charisma", "intelligence", "wisdom"], [[1]], 30)
        else:
            expected = (all_axes, [[1]], 30)
        require(
            rules[key] == dict(zip(("allowed", "patterns", "cap"), expected)), owner
        )
    fixed = {"barbarian": ["constitution", "strength"], "monk": ["dexterity", "wisdom"]}
    require(
        len(port["scheduled"]) == len(fixed)
        and {v["track"] for v in port["scheduled"].values()} == fixed.keys(),
        "both capstones",
    )
    for key, at in port["scheduled"].items():
        require(
            at["rank"] == 20
            and rules[key]
            == dict(allowed=fixed[at["track"]], patterns=[[4, 4]], cap=25),
            "automatic",
        )
    require(len(rules) == 7 and len(port["selected"]) == 9, "shared terms")


def run(out):
    pins = freeze()

    def construct():
        policy = gate.load(here / "roles.json")
        raw = Path(os.environ["AXG"]).read_bytes()
        g, units = read_gold(raw, pins["gold"])
        axes = gate.load(os.environ["SXPROGRAM"])["ports"]["allocation"]["axes"]
        tracks = gate.load(os.environ["RCPROGRAM"])["ports"]["progression"]["branches"]
        options = gate.load(os.environ["FTPROGRAM"])["ports"]["elections"]["options"]
        require(len(tracks) == 12, "all classes")
        root = g.nodes[policy["root"]]
        require("increment_policy" not in root, "already enriched")
        root["increment_policy"] = policy
        edges, port, keys = terms(g, policy, axes, tracks, options)
        controls = {"feat_ability_score_improvement", "barb_primal_champion"}
        control = dict(
            policy,
            elective={k: v for k, v in policy["elective"].items() if k in controls},
            automatic=sorted(controls.intersection(policy["automatic"])),
            unchanged=sorted(options.keys() - controls),
        )
        _, trial, _ = terms(g, control, axes, tracks, options)
        require(
            set(trial["rules"]) == controls
            and all(port["rules"][k] == trial["rules"][k] for k in controls),
            "controls",
        )
        g.edges.extend(edges)
        src = gate.load(os.environ["AXG"])["graph"]["sources"]
        revised = project_gold(
            g,
            units,
            release=src["release"],
            overlays=src["overlays"] + [digest(canonical([policy, pins]))],
        )
        joint, u = read_gold(revised, digest(revised))
        action = compile_advances(joint)
        actual = action["ports"]["advances"]
        require(
            actual
            == dict(port, allocation=pins["allocation"], elections=pins["elections"]),
            "previous programs",
        )
        compare(actual, axes, options)
        with open(os.environ["AXI"]) as f:
            index = {r["id"] for r in csv.DictReader(f)}
        require(set(keys) <= index, sorted(set(keys) - index))
        rows, _ = check_programs(
            joint,
            u,
            gate.load(here.parent / "graph_composition/summary.json")["programs"],
        )
        invalid = 0
        for i in range(len(edges)):
            try:
                verify_edges(joint, edges[:i] + edges[i + 1 :])
            except Review:
                invalid += 1
        require(
            invalid == len(edges)
            and len(rows) == 174
            and pins == freeze()
            and action == compile_advances(joint),
            "frozen comparison",
        )
        stats = dict(
            prior=len(rows),
            definitions=len(options),
            fixed=len(port["scheduled"]),
            selectable=len(port["selected"]),
            patterns=sum(len(r["patterns"]) for r in port["rules"].values()),
            transfers=len(port["scheduled"]) + len(port["selected"]) - len(controls),
            invalid=invalid,
        )
        payload = canonical(action)
        out.mkdir()
        (out / "projection.gold").write_bytes(revised)
        (out / "program.json").write_bytes(payload)
        summary = dict(
            stats=stats, revision=digest(revised), program=digest(payload), sources=keys
        )
        (out / "summary.json").write_bytes(canonical(summary) + b"\n")
        return stats

    with gate.experiment(
        "h4-rank-advances",
        here / "plan.json",
        here.parent / "rank_feat_worker/summary.json",
        dict(construction="compiled"),
        pins,
        construct=construct,
    ) as r:
        print(r.stem, gate.load(r)["measurements"])


if __name__ == "__main__":
    run(Path(sys.argv[1]).resolve())
