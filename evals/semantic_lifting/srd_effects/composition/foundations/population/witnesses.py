"""Exhaust independent axes. Intersect dynamic domains with real strict witnesses."""

from collections import Counter
from itertools import permutations, product
from semantic_lifting.reviewed import require, canonical, digest
from semantic_lifting.selections import Illegal


def axes(pr):
    s = pr.s
    rules = s.scores
    budgets = Counter()
    for base in product(sorted(rules.costs), repeat=len(rules.array)):
        cost = sum(rules.costs[v] for v in base)
        try:
            rules.check("budget", base)
        except Illegal:
            require(cost > rules.budget, "false rejection")
        else:
            require(cost <= rules.budget, "over budget")
            budgets[cost] += 1
    outcomes = Counter()
    for dice in product(range(1, rules.sides + 1), repeat=rules.dice):
        (v,) = set(rules.roll([dice] * len(rules.array)))
        require(v == sum(dice) - min(dice), "roll")
        outcomes[v] += 1
    require(sorted(outcomes) == list(range(3, 19)), "roll range")
    totals = {}
    for bg in s.origins:
        points = []
        for values in permutations(rules.array):
            rules.check("array", values)
            for delta in s.boosts[bg]:
                scores = rules.apply(values, delta)
                mods = tuple(pr.mods[v] for v in scores)
                require(
                    sum(scores) == sum(values) + 3
                    and mods == tuple((v - 10) // 2 for v in scores),
                    "assignment",
                )
                points.append(mods)
        for job, kind in product(s.jobs, s.kinds):
            die = pr.hp[job] + (
                s.n["dwarf_hp"]["additional_per_level"] if kind == "Dwarf" else 0
            )
            hp = Counter(die + m[2] for m in points)
            require(min(hp) > 0 and sum(hp.values()) == 5040, "hp")
            totals[job + "/" + kind + "/" + bg] = dict(hp)
    return dict(
        bases=len(totals),
        arrays=sum(sum(row.values()) for row in totals.values()),
        histogram=totals,
        budget=dict(budgets),
        rolled=dict(outcomes),
    )


def exercise(pr, trace, consume):
    s = pr.s
    seen = set()
    tried = set()
    expected = set()
    visits = Counter()
    witnesses = {}

    def run(
        group, job, kind, bg, choices, bag=None, method="array", base=None, rolls=None
    ):
        x, info = s.build(
            job,
            kind,
            bg,
            method,
            base or s.scores.array,
            s.boosts[bg][0],
            choices,
            bag or {},
            rolls=rolls,
            witness=True,
        )
        key = digest(canonical(x))
        visits[group] += 1
        if key not in seen:
            a = pr.actor(x)
            require(a["hp"] > 0 and a["choices"] == x["choices"], key)
            trace.observe(a)
            consume(group, key, x, a)
            seen.add(key)
        for field, (source, domain, count) in info["domains"].items():
            for v in domain:
                expected.add((source, field, v))
            for v in x["choices"][field]:
                tried.add((source, field, v))
        return x, info

    for job, k, bg in product(s.jobs, s.kinds, s.origins):
        data, info = run("base", job, k, bg, {})
        for field, (source, domain, count) in info["domains"].items():
            for v in domain:
                witnesses.setdefault((source, field, v), (data, domain, count))
        for method, values, rolls in [
            ("budget", [8] * 6, None),
            ("budget", [15] * 3 + [8] * 3, None),
            ("roll", [3] * 6, [[1] * 4] * 6),
            ("roll", [18] * 6, [[6] * 4] * 6),
        ]:
            run("extreme", job, k, bg, {}, method=method, base=values, rolls=rolls)

    # Vary dependency switches and their option sets. Recompute every child
    # when its parent changes. Coverage is over choices, not whole sheets.
    def explore(job, k, bg, p, fields, group):
        data, info = run(group, job, k, bg, p)
        for field in fields:
            if field not in info["domains"]:
                continue
            _, domain, count = info["domains"][field]
            for i in range(len(domain)):
                selected = list((domain[i:] + domain[:i])[:count])
                run(group, job, k, bg, {**p, field: selected})
        return data, info

    for job in s.jobs:
        for feat in s.n["initiate_cantrips"]["available_lists"]:
            for stat in s.n["initiate_cantrips"]["ability_choices"]:
                fixed = dict(feat=["Magic Initiate"], list=[feat], feat_ability=[stat])
                for bg in s.origins:
                    if (bg, feat) in [("Acolyte", "Cleric"), ("Sage", "Wizard")]:
                        continue
                    explore(
                        job,
                        "Human",
                        bg,
                        fixed,
                        ["feat_cantrips", "feat_spell"] if bg == "Criminal" else [],
                        "initiate",
                    )
        for bg in ("Acolyte", "Sage"):
            for stat in s.n["initiate_cantrips"]["ability_choices"]:
                explore(
                    job,
                    "Orc",
                    bg,
                    dict(origin_ability=[stat]),
                    ["origin_cantrips", "origin_spell"],
                    "origin",
                )
        for k in ("Dragonborn", "Goliath", "Elf", "Tiefling", "Gnome"):
            _, info = run("ancestry", job, k, "Soldier", {})
            for line in info["domains"]["ancestry"][1]:
                explore(
                    job,
                    k,
                    "Soldier",
                    dict(ancestry=[line]),
                    ["lineage_ability"],
                    "ancestry",
                )
        _, info = explore(
            job,
            "Human",
            "Criminal",
            dict(feat=["Skilled"]),
            ["skilled", "ancestry_skill"],
            "training",
        )
        for kit, background in product(info["domains"]["kit"][1], ("A", "B")):
            explore(
                job,
                "Elf",
                "Acolyte",
                dict(kit=[kit], background_kit=[background]),
                ["class_symbol", "origin_symbol", "instrument"],
                "kits",
            )
        for option in info["domains"].get("order", (None, [None]))[1]:
            explore(
                job,
                "Orc",
                "Soldier",
                dict(order=[option]) if option else {},
                ["cantrips", "book", "prepared", "mastery", "style", "invocation"],
                "class",
            )
    for bg in s.origins:
        explore(
            "Rogue",
            "Human",
            bg,
            {},
            ["feat", "skills", "expertise", "languages", "language"],
            "skills",
        )
    for skill in s.skills:
        explore(
            "Rogue",
            "Human",
            "Criminal",
            dict(ancestry_skill=[skill]),
            ["expertise"],
            "expertise",
        )
    # Rotate all Wizard selections across both sides of preparation.
    spells = list(s.spells["Wizard", 1])
    for i in range(len(spells)):
        book = (spells[i:] + spells[:i])[: s.n["starting_book"]["count"]]
        run(
            "book",
            "Wizard",
            "Dwarf",
            "Soldier",
            dict(book=book, prepared=book[-s.counts("Wizard")[1] :]),
        )
    # Vary exclusion sets on both sides of the Tome.
    for end in (0, -1):
        p = dict(invocation=["invocation_pact_tome"], tome=["conjured"])
        for tier, field in enumerate(("cantrips", "prepared")):
            p[field] = list(s.spells["Warlock", tier])[:: 1 if end == 0 else -1][
                : s.counts("Warlock")[tier]
            ]
        explore(
            "Warlock", "Dwarf", "Soldier", p, ["tome_cantrip", "tome_ritual"], "tome"
        )
    for (source, field, v), (data, domain, count) in sorted(witnesses.items()):
        if (source, field, v) in tried:
            continue
        j, k, bg = data["job"], data["kind"], data["bg"]
        i = domain.index(v)
        run("other", j, k, bg, {field: list((domain[i:] + domain[:i])[:count])})
    # Select a high-cash package by its actual available balance.
    options = []
    for j in s.jobs:
        _, info = run("cash", j, "Orc", "Criminal", {})
        for kit in info["domains"]["kit"][1]:
            p = dict(kit=[kit], background_kit=["B"])
            _, facts = run("cash", j, "Orc", "Criminal", p)
            options.append((facts["remaining"], j, kit))
    money, j, kit = max(options)
    beyond = []
    for key, cost in s.prices.items():
        p = dict(kit=[kit], background_kit=["B"])
        if cost > money:
            beyond.append(key)
            try:
                run("over", j, "Orc", "Criminal", p, {key: 1})
            except Illegal:
                continue
            raise ValueError(key)
        _, info = run("purchase", j, "Orc", "Criminal", p, {key: 1})
        for field, (_, domain, _) in info["domains"].items():
            if field.startswith("scroll_"):
                for v in domain:
                    run(
                        "scroll",
                        j,
                        "Orc",
                        "Criminal",
                        dict(p, **{field: [v]}),
                        {key: 1},
                    )
    require(tried == expected, str(sorted(expected - tried)))
    visited = len(seen)
    return dict(
        unique=visited,
        visits=dict(visits),
        covered=len(tried),
        unseen=sorted(expected - tried),
        unaffordable=sorted(beyond),
        max_cash=money,
    )
