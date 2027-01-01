"""Check reviewed data against the frozen source evidence. No inferred grants."""

import os
from pathlib import Path
from collections import Counter
import gate
from semantic_lifting import common_program
from semantic_lifting.gold_space import project_gold, read_gold
from semantic_lifting.reviewed import canonical, digest, require, Review
from ..printed_attacks.audit import assess
from .overlay import enrich

here = Path(__file__).resolve().parent


def source_agrees(text, mode, profile):
    pool = profile["damage"]
    if "fixed" in pool:
        damage = dict(amount=pool["fixed"], type=pool["kind"], dice=None)
    else:
        delta = pool["modifier"]
        dice = f"{pool['dice']}d{pool['sides']}" + (f"{delta:+d}" if delta else "")
        damage = dict(amount=pool["average"], type=pool["kind"], dice=dice)
    verdict = assess(
        text.replace("–", "-"),
        dict(attack_bonus=profile["bonus"], damage=damage, ranges=profile["distances"]),
        False,
    )
    return (
        verdict["mode"] == mode
        and verdict["context"] == "simple"
        and all(verdict[k] == "match" for k in ("bonus", "damage", "distance"))
    )


def supplements(loc, m, value):
    require(
        set(m)
        <= {
            "weapon",
            "attack_bonus",
            "damage",
            "range",
            "long",
            "ranges",
            "hit",
            "bonus",
            "reach_ft",
            "range_ft",
            "normal_range_ft",
            "long_range_ft",
        },
        "unconsumed terms " + loc,
    )
    d = value["distances"]
    if "hit" in m:
        (row,) = m["hit"]["damage"]
        require(
            set(m["hit"]) == {"damage"}
            and set(row) == {"fixed", "dice", "type"}
            and value["damage"]
            == dict(
                type=row["type"],
                amount=row["fixed"],
                dice=row["dice"].replace(" ", "") if row["dice"] else None,
            ),
            "different hit",
        )
    if "bonus" in m:
        require(m["bonus"] == value["attack_bonus"], "different bonus")
    for key in ("range_ft", "normal_range_ft", "long_range_ft", "reach_ft"):
        if key in m:
            mode = "melee" if key == "reach_ft" or "ranged" not in d else "ranged"
            require(
                m[key] == d[mode][int(key == "long_range_ft")], "different distance"
            )
    # Remove duplicate quantities. Only the owned graph supplies an existing fact.
    result = dict(value)
    for field in ("attack_bonus", "damage"):
        if field in m:
            require(m[field] == value[field], "incompatible native field")
            del result[field]
    if "ranges" in m or "range" in m:
        del result["distances"]
    return result


def attempt(
    g,
    units,
    strikes,
    controls,
    rules,
    pins,
    old,
    control_rows,
    data,
    out,
    lock,
    mutations,
):
    require(lock == gate.load(here / "freeze.json"), "implementation changed")
    supplements_in = gate.load(here / "transfer.json")
    limits = gate.load(here / "limits.json")
    simple = {loc for loc, d in strikes.items() if d["context"] == "simple"}
    require(
        len(strikes) == 429
        and len(simple) == 175
        and set(supplements_in) | set(controls) | set(limits) == simple
        and len(supplements_in) + len(controls) + len(limits) == len(simple),
        "simple coverage",
    )
    segments = gate.load(Path(os.environ["NSA"]) / "segments.json")
    edits = gate.load(here / "revisions.json")
    for loc, edit in edits.items():
        key = strikes[loc]["key"]
        node = g.nodes[key]
        after = edit["after"]
        require(
            g.links(key, "supported_by") == {edit["source"]}
            and node["mechanics"]["damage"]
            == edit["before"]
            == {after["type"]: after["amount"]}
            and supplements_in[loc]["damage"] == after
            and "prior_damage" not in node,
            "unverified correction",
        )
        g.nodes[key] = dict(
            node,
            prior_damage=edit["before"],
            mechanics=dict(node["mechanics"], damage=after),
        )
    claims = controls.copy()
    holds = {}
    for loc in sorted(
        simple - controls.keys(), reverse=os.environ.get("PYTHONHASHSEED") == "93"
    ):
        node = g.nodes[strikes[loc]["key"]]
        (w,) = node["component_witnesses"]
        if loc in limits:
            require(
                "(" in w["title"] and limits[loc] in ("form", "recharge"),
                "unverified hold",
            )
            holds[loc] = limits[loc]
            continue
        require("(" not in w["title"], "unresolved heading")
        try:
            claims[loc] = supplements(
                loc, node.get("mechanics", {}), supplements_in[loc]
            )
        except Review as err:
            holds[loc] = str(err)
    enriched = enrich(g, units, rules, claims, pins["source"])
    sources = gate.load(data)["graph"]["sources"]
    overlay = digest(canonical([rules, claims, edits]))
    raw = project_gold(
        enriched,
        units,
        release=sources["release"],
        overlays=sources["overlays"] + [overlay],
    )
    reopened, u = read_gold(raw, digest(raw))
    before, stops = common_program.compile_all(enriched, units)
    built, denied = common_program.compile_all(reopened, u)
    require(built == before and denied == stops, "reopening changed projection")
    require(
        all(built[k] == v for k, v in control_rows.items()),
        "control or prior proof changed",
    )
    programs = {}
    modes = Counter()
    owners = set()
    for loc, d in strikes.items():
        key = d["key"]
        if loc not in claims:
            require(key not in built, "unreviewed admission")
            continue
        require(key in built, str((loc, denied.get(key))))
        row = built[key]
        p = row["program"]["ports"]["offer"]["profile"]
        require(
            p["owner"] == d["owner"] and source_agrees(segments[loc], d["mode"], p),
            "printed mismatch " + loc,
        )
        require(row["sha256"] == digest(canonical(row["program"])), "changed body")
        owners.add(p["owner"])
        programs[key] = row["sha256"]
        modes.update(p["distances"].keys())
    require(
        len(programs) == len(claims) and built.keys() == old.keys() | programs.keys(),
        "population",
    )
    stats = dict(
        attack_lines=len(strikes),
        owners=len(owners),
        simple=len(simple),
        controls=len(controls),
        prior=len(old),
        attempted=len(simple) - len(controls),
        compiled=len(programs),
        melee=modes["melee"],
        ranged=modes["ranged"],
        holds=len(strikes) - len(programs),
        mutations=mutations,
    )
    inputs = {
        k: gate.digest(here / k)
        for k in (
            "transfer.json",
            "revisions.json",
            "limits.json",
            "freeze.json",
            "study.py",
            "transfer.py",
            "plan.json",
        )
    }
    summary = dict(
        stats=stats,
        programs=programs,
        holds=holds,
        catalog=pins["catalog"],
        inputs=inputs,
        graph=digest(raw),
        overlay=overlay,
        only_mode=sum(set(v) == {"mode"} for v in claims.values()),
    )
    (out / "projection.gold").write_bytes(raw)
    (out / "summary.json").write_bytes(canonical(summary) + b"\n")
    (out / "profiles.json").write_bytes(
        canonical({k: built[k] for k in programs}) + b"\n"
    )
    return stats
