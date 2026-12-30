"""Independent host observations. No expected outcomes in the worker payload."""

from pathlib import Path
import sys
import csv
import subprocess
import os
from semantic_lifting.reviewed import require
from semantic_lifting.first_level import lists, norm

HERE = Path(__file__).resolve().parent
sys.path.extend(str(HERE.parent / name) for name in ("party", "shared"))
from builds import PARTY  # noqa: E402
from sheets import derive, validate  # noqa: E402


def step(key, facts, expect, **options):
    require(expect is None or expect, key)
    return dict(key=key, facts=facts, expect=expect, **options)


def scenario(cases, lines, *steps, **stocks):
    cases.append(dict(lines=lines, steps=list(steps), stocks=stocks))


def population(g, path):
    rows = list(csv.DictReader(path.open()))
    spells = {
        r["id"]: r for r in rows if r["kind"] == "spell" and r["first_level_scope"]
    }
    weapons = {r["id"]: r for r in rows if r["kind"] == "weapon"}
    raw = subprocess.check_output(
        ["pdftotext", "-raw", os.environ["SRD"], "-"]
    ).decode()
    book = [""] + [
        " ".join(p.replace("-\n", "").replace("\u200b", "").split())
        for p in raw.split("\f")
    ]
    by_name = {r["name"].replace(" ", "_"): r for r in rows if r["kind"] == "spell"}
    for k, r in spells.items():
        r["components"] = g.nodes[k]["components"]
    actors = [derive(b, book, by_name) for b in PARTY]
    validate(actors)
    domains = lists(g.nodes)
    require((len(actors), len(spells), len(weapons)) == (12, 84, 38), "domain drift")
    out = {}
    for k, r in spells.items():
        n = g.nodes[k]
        allowed = sorted(
            job
            for (job, tier), pool in domains.items()
            if tier == n["level"] and norm(n["name"]) in {norm(x) for x in pool}
        )
        require(allowed == sorted(r["first_level_scope"].split("|")), k)
        out[k] = dict(
            lists=allowed,
            level=n["level"],
            components=n["components"],
            activation=n["casting_time"],
            duration=n["duration"],
            status=r["status"],
        )
    arms = {
        k: dict(
            name=g.nodes[k]["name"],
            light="Light" in g.nodes[k]["properties"].split(", "),
            mastery=g.nodes[k]["mastery"],
        )
        for k in weapons
    }
    require(sum(w["light"] for w in arms.values()) == 8, "Light roster")
    return dict(party=actors, spells=out, weapons=arms)
