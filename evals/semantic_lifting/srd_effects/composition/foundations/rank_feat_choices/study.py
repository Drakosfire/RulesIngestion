"""Check eligible domains against prior creation and rank evidence."""

from pathlib import Path
import csv
import os
import sys

import gate
from semantic_lifting.first_level import FEATS, STYLES
from semantic_lifting.gold_space import project_gold, read_gold
from semantic_lifting.rank_feat_choices import terms, compile_elections, verify_edges
from semantic_lifting.srd_program import Slice
from semantic_lifting.reviewed import canonical, digest, require, Review
from ..graph_composition.study import check_programs

here = Path(__file__).resolve().parent


def freeze():
    return dict(
        gold=gate.digest(os.environ["FTG"]),
        index=gate.digest(os.environ["FTI"]),
        program=gate.digest(os.environ["RCPROGRAM"]),
        book=gate.digest(os.environ["SRD"]),
        option=gate.digest("semantic_lifting/first_level.py"),
        actor=gate.digest("semantic_lifting/first_level_actor.py"),
        allocation=gate.digest(os.environ["SXPROGRAM"]),
        skills=gate.digest(os.environ["SKPROGRAM"]),
        compiler=gate.digest("semantic_lifting/rank_grant_choices.py"),
        grants=gate.digest(os.environ["GKPROGRAM"]),
    )


def compare(port):
    options = port["options"]
    awards = port["awards"]
    groups = {
        group: {k for k, v in options.items() if v["category"] == group}
        for group in ("Origin", "Fighting Style", "General", "Epic Boon")
    }
    require(
        groups["Origin"] == set(FEATS.values())
        and groups["Fighting Style"] == {"feat_" + k for k in STYLES}
        and len(groups["General"]) == 2
        and len(groups["Epic Boon"]) == 7
        and len(options) == 17,
        "definition parity",
    )
    for key, row in options.items():
        require(
            row["level"]
            == {"Origin": 0, "General": 4, "Fighting Style": 0, "Epic Boon": 19}[
                row["category"]
            ],
            "minimum level",
        )
        require(
            row["repeat"]
            == (
                key
                in {"feat_skilled", "feat_ability_score_improvement", "magic_initiate"}
            ),
            "repeat",
        )
        require(
            len(row["features"])
            == (
                3
                if key in groups["Fighting Style"]
                else 7
                if key == "boon_spell_recall"
                else 0
            ),
            "feature prerequisites",
        )
    require(
        options["feat_grappler"]["any_axis"] == ["dexterity", "strength"]
        and options["feat_grappler"]["minimum"] == 13,
        "any axis",
    )
    require(
        set(options["magic_initiate"]["variants"]) == {"Cleric", "Druid", "Wizard"},
        "variant parity",
    )
    require(
        {
            v["label"]: (v["choice"], v["variant"])
            for v in awards.values()
            if v["kind"] == "fixed"
        }
        == {
            "Acolyte": ("magic_initiate", "Cleric"),
            "Sage": ("magic_initiate", "Wizard"),
            "Criminal": ("feat_alert", None),
            "Soldier": ("feat_savage_attacker", None),
        },
        "background parity",
    )
    require(
        len(awards) == 33 and awards["human_versatile"]["category"] == "Origin",
        "award sources",
    )
    counts = {}
    for grant in awards.values():
        if grant["kind"] != "rank":
            continue
        levels = grant["ranks"]
        track = grant["track"]
        if grant["category"] is None:
            counts.setdefault(track, []).extend(levels)
        else:
            require(
                grant["category"] == "Fighting Style"
                and levels
                == [
                    {"champion": 7, "fighter": 1, "ranger": 2, "paladin": 2}[
                        grant["owner"]
                    ]
                ]
                and bool(grant["alternative"]) == (track != "fighter"),
                "style",
            )
    require(len(counts) == 12, "all classes")
    for name, ranks in counts.items():
        require(
            sorted(ranks)
            == sorted(
                [4, 8, 12, 16, 19] + {"fighter": [6, 14], "rogue": [10]}.get(name, [])
            ),
            "award schedule",
        )


def transfer(g, policy, axes, branches, port):
    # Hold out whole rank tracks. Preserve every candidate prerequisite
    # in the complete program. A missing prerequisite is not free access.
    controls = {"fighter", "wizard"}
    others = branches.keys() - controls
    for track in [None, *sorted(others)]:
        include = controls | ({track} if track else set())
        subset = {k: v for k, v in branches.items() if k in include}
        rules = {}
        for label, config in policy["milestones"].items():
            rules[label] = dict(
                config,
                alternatives={
                    k: v
                    for k, v in config.get("alternatives", {}).items()
                    if k in include
                },
            )
        _, test, _ = terms(g, dict(policy, milestones=rules), axes, subset)
        require(
            test["awards"]
            == {
                k: v
                for k, v in port["awards"].items()
                if v.get("track", "fighter") in include
            },
            "transfer grants",
        )
        for key, row in port["options"].items():
            require(
                test["options"][key]
                == dict(row, features=[f for f in row["features"] if f[0] in include]),
                "transfer requirements",
            )
    # Add the remaining candidates one at a time to the fixed origin and style controls.
    import copy

    fixed = set(policy["groups"]["Origin"] + policy["groups"]["Fighting Style"])
    extra = port["options"].keys() - fixed
    for key in [None, *sorted(extra)]:
        include = fixed | ({key} if key else set())
        selected = copy.deepcopy(policy)
        selected["groups"] = {
            k: [v for v in values if v in include]
            for k, values in policy["groups"].items()
            if include.intersection(values)
        }
        view = Slice(
            {
                k: v
                for k, v in g.nodes.items()
                if k not in port["options"] or k in include
            },
            g.edges,
            g.evidence,
        )
        _, test, _ = terms(view, selected, axes, branches)
        require(
            test["options"] == {k: port["options"][k] for k in include},
            "transfer candidates",
        )
    return len(others) + len(extra)


def damage(g, expected):
    from copy import deepcopy

    tested = 0
    frozen = deepcopy(expected)
    for e in g.edges:
        if e["predicate"] not in (
            "elective_requirement",
            "elective_source",
            "elective_pending",
        ):
            continue
        old = e["terms"]
        e["terms"] = None
        try:
            verify_edges(g, frozen)
        except Review:
            tested += 1
        else:
            raise AssertionError(e)
        finally:
            e["terms"] = old
    return tested


def run(out):
    pins = freeze()

    def construct():
        policy = gate.load(here / "roles.json")
        raw = Path(os.environ["FTG"]).read_bytes()
        graph, units = read_gold(raw, pins["gold"])
        axes = gate.load(os.environ["SXPROGRAM"])["ports"]["allocation"]["axes"]
        branches = gate.load(os.environ["RCPROGRAM"])["ports"]["progression"][
            "branches"
        ]
        root = graph.nodes[policy["root"]]
        require("elective_policy" not in root, "repeat")
        root["elective_policy"] = policy
        edges, _, keys = terms(graph, policy, axes, branches)
        graph.edges.extend(edges)
        src = gate.load(os.environ["FTG"])["graph"]["sources"]
        revised = project_gold(
            graph,
            units,
            release=src["release"],
            overlays=src["overlays"] + [digest(canonical([policy, pins]))],
        )
        g, u = read_gold(revised, digest(revised))
        action = compile_elections(g)
        port = action["ports"]["elections"]
        require(
            port["progression"] == pins["program"] and port["grants"] == pins["grants"],
            "previous programs",
        )
        with open(os.environ["FTI"]) as f:
            index = {row["id"] for row in csv.DictReader(f)}
        require(set(keys) <= index, sorted(set(keys) - index))
        compare(port)
        rows, _ = check_programs(
            g, u, gate.load(here.parent / "graph_composition/summary.json")["programs"]
        )
        stats = dict(
            prior=len(rows),
            definitions=len(port["options"]),
            sources=len(port["awards"]),
            occurrences=sum(len(v.get("ranks", [0])) for v in port["awards"].values()),
            categories=len(policy["groups"]),
            pending=len(port["pending"]),
            transfers=transfer(g, policy, axes, branches, port),
            invalid=damage(g, edges),
        )
        require(
            len(rows) == 174 and pins == freeze() and action == compile_elections(g),
            "frozen comparison",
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
        "h4-rank-feat-choices",
        here / "plan.json",
        here.parent / "rank_grant_worker/summary.json",
        dict(construction="compiled"),
        pins,
        construct=construct,
    ) as r:
        print(r.stem, gate.load(r)["measurements"])


if __name__ == "__main__":
    run(Path(sys.argv[1]).resolve())
