"""Derive separately qualified contributions of earned alternatives from witnessed Gold."""

from .common_program import SCHEMA
from .progression import compile_ranks
from .rank_alternatives import compile_alternatives
from .rank_collections import positive, proof
from .rank_skills import compile_skills, sole
from .reviewed import canonical, digest, require


def benefits(m, track, links, ranks, skills):
    """Read typed SRD attributes here. Consumers receive only bound keys and quantities."""
    result = {}
    count = f"extra_{track}_cantrips"
    fields = set()
    if any(k.startswith("extra_") and k.endswith("_cantrips") for k in m):
        require(count in m and track in links, "unresolved local allowance")
        profile = ranks["selection"]["sources"].get(track)
        require(profile and profile.get("cantrips"), "no local counter")
        amount = positive(m[count])
        limit = profile["cantrips"]
        domain = sum(t == 0 for t in profile["options"].values())
        rows = ranks["tracks"][track]["rows"]
        require(
            rows
            and all(
                isinstance(row.get(limit), str)
                and row[limit].isdecimal()
                and int(row[limit]) + amount <= domain
                for row in rows
            ),
            "incomplete local domain",
        )
        fields.add(count)
        result["allowance"] = dict(column=limit, amount=amount)
    if {"bonus_modifier", "minimum_bonus"} & m.keys():
        axes = ranks["training"]["axes"]
        tests = m.get("skills")
        require(
            type(tests) is list
            and tests
            and all(type(t) is str for t in tests)
            and len(set(tests)) == len(tests),
            "qualified skills",
        )
        keys = sorted(
            sole([k for k, v in skills.items() if v["label"] == t], "skill identity")
            for t in tests
        )
        require(set(keys) == links & skills.keys(), "different skill references")
        compared = sole(
            [a for a in axes if a.title() == m.get("ability")], "check axis"
        )
        from_axis = sole(
            [a for a in axes if a + "_modifier" == m.get("bonus_modifier")],
            "bonus axis",
        )
        result["check"] = dict(
            axis=compared,
            skills=keys,
            modifier=from_axis,
            minimum=positive(m.get("minimum_bonus")),
        )
        fields.update({"bonus_modifier", "minimum_bonus", "ability", "skills"})
    if result:
        require(fields == m.keys(), "unresolved option terms")
    return result


def derive(g, ranks, groups, skills, tracks=None):
    effects = {}
    for group, menu in sorted(groups.items()):
        track = menu["track"]
        if tracks is not None and track not in tracks:
            continue
        for key in sorted(menu["options"]):
            links = g.links(key, "uses_concept")
            parts = benefits(
                g.nodes[key].get("mechanics", {}), track, links, ranks, skills
            )
            if parts:
                require(group in links and key not in effects, "unbound option")
                effects[key] = dict(group=group, track=track, **parts)
    require(effects, "missing contributions")
    return effects


def compile_contributions(g, units):
    ranks = compile_ranks(g)
    alternatives = compile_alternatives(g, units)
    training = compile_skills(g)
    effects = derive(
        g,
        ranks["ports"]["progression"],
        alternatives["ports"]["alternatives"]["groups"],
        training["ports"]["skills"]["skills"],
    )
    port = dict(
        effects=effects,
        progression=digest(canonical(ranks)),
        alternatives=digest(canonical(alternatives)),
        skills=digest(canonical(training)),
    )
    return dict(
        schema=SCHEMA,
        held=[],
        proof=digest(canonical([proof(g, effects), port])),
        ports=dict(option_contributions=port),
    )
