"""Replay the printed starting choices and compare against the installed Buddy pipe."""

import os
from pathlib import Path
import sys
import gate
from semantic_lifting.reviewed import require, canonical
from semantic_lifting.gold_space import read_gold
from semantic_lifting.first_level_actor import SKILLS
from semantic_lifting.first_level import Space, skill_domain
from ..rank_entry_worker.study import worker_replay
from ..rank_skills.study import freeze as previous

here = Path(__file__).resolve().parent
host = Path(os.environ["SKHOST"])


def freeze():
    return dict(
        previous(),
        compiled=gate.digest(os.environ["SKPROGRAM"]),
        adapter=gate.digest(
            host / "apps/live_control_server/services/attack_worker.py"
        ),
    )


def reference(g):
    space = Space(g.nodes)
    axes = {s: k for k, group in SKILLS.items() for s in group.split("|")}
    names = {
        g.nodes[k]["label"]: k
        for k in g.links("skill_typical_ability", "uses_concept", "lists_skill")
    }
    require(set(names) == set(axes) and len(names) == 18, "skill population")
    choices = {}
    for track in sorted(e["object"] for e in g.edges if e["predicate"] == "rank_track"):
        (table,) = g.links(track, "entry_traits")
        count, allowed = skill_domain(
            dict(g.nodes[table]["rows"])["Skill Proficiencies"], space.skills
        )
        choices[track] = dict(
            source=table, count=count, allowed=sorted(names[s] for s in allowed)
        )
    fixed = {}
    for key in space.origins.values():
        b = g.nodes[key]
        fixed[key] = [names[s] for s in (b.get("skills") or b["mechanics"]["skills"])]
    return dict(
        choices=choices, fixed=fixed, axes={names[k]: [k, v] for k, v in axes.items()}
    )


def run(out):
    pins = freeze()

    def construct():
        require(__debug__ and not os.getenv("PYTHONOPTIMIZE"), "assertions required")
        out.mkdir()
        raw = Path(os.environ["SKG"]).read_bytes()
        g, _ = read_gold(raw, pins["gold"])
        (out / "reference.json").write_bytes(canonical(reference(g)))
        engine = Path(os.environ["E"])
        result = worker_replay(
            out,
            engine,
            out.parent / "skill-engine",
            host,
            os.environ["RCPROGRAM"],
            here / "host.py",
            dict(prior_program=pins["program"]),
        )
        stats = result["stats"]
        require(
            stats["prior"] == 2
            and stats["choices"] == 5032
            and stats["overlaps"] == 1628
            and stats["transfer"] == 10
            and stats["values"] == 18 * 5032
            and stats["refused"] >= 50,
            "coverage",
        )
        require(pins == freeze(), "input drift")
        result["readers"] = {
            k: gate.digest(engine / "src/bin" / k)
            for k in [
                "attacks.rs",
                "attacks/progression.rs",
                "attacks/training.rs",
                "attacks/scores.rs",
                "attacks/skills.rs",
            ]
        }
        (out / "summary.json").write_bytes(canonical(result) + b"\n")
        return stats

    with gate.experiment(
        "h4-rank-skill-worker",
        here / "plan.json",
        here.parent / "rank_skills/summary.json",
        dict(construction="worker"),
        pins,
        construct=construct,
    ) as r:
        print(r.stem, gate.load(r)["measurements"])


if __name__ == "__main__":
    run(Path(sys.argv[1]).resolve())
