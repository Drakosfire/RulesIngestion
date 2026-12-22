"""Source adapter for the bounded English level-one spellbook profile."""

import re
from collections import defaultdict

from extraction.native_evidence import construct
from semantic_lifting.occurrences import Registry
from scripts.sl10_score import native_view
import json


def names(value):
    return tuple(x.strip() for x in re.split(r", (?:or )?", value))


def build(f, state):
    def read(name):
        return json.loads(f[name + ".json"].read_bytes())

    structure = read("structure")
    native = construct(f["doc.json"], **read("document"), structure=structure)
    reg = Registry(
        native, read("assembled")["records"], read("auto"), read("passages"), structure
    )
    _, rows = native_view(reg)
    edges = defaultdict(list)
    for rid, locs in reg.bound.items():
        quotes = [e["quote"] for e in reg.records[rid]["evidence"]]
        s = " ".join(quotes)

        def emit(key, value):
            edges[key].append((value, rid, locs))

        m = re.search(
            r"Spell save DC = (\d+) \+ (?:your )?spellcasting ability modifier \+ (?:your )?Proficiency Bonus",
            s,
        )
        if m:
            emit(("dc",), int(m[1]))
        if (
            quotes[:3] == ["Ability Modifiers", "Score", "Modifier"]
            and len(quotes) == 5
        ):
            limits = list(map(int, re.split("[-–]", quotes[3])))
            for score in range(limits[0], limits[-1] + 1):
                emit(("modifier", score), int(quotes[4]))
        m = re.match(r"^(\w+) Feat: (.+?) \((\w+)\)", s)
        if m:
            emit(("background", m[1].lower()), (m[2], m[3]))
        m = re.search(r"(\w+) is your spellcasting ability for your (\w+) spells\.", s)
        if m:
            emit(("class_ability", m[2]), m[1][:3].upper())
        m = re.search(
            r"You learn two cantrips of your choice from the (.+?) spell list\.", s
        )
        if m:
            emit(("cantrips", quotes[0]), names(m[1]))
        m = re.search(
            r"(\w+, \w+, or \w+) is your spellcasting ability for this feat's spells", s
        )
        if m:
            emit(("choices", quotes[0]), tuple(x[:3].upper() for x in names(m[1])))
        if (
            "Choose a level 1 spell from the same list you selected for this feat's cantrips. You always have that spell prepared."
            in s
        ):
            emit(("always", quotes[0]), 1)
        if (
            "a spell that you always have prepared doesn't count against the number of spells on that list"
            in s
        ):
            emit(("separate",), True)
        m = re.search(r"It starts with six level 1 (\w+) spells of your choice", s)
        if m:
            emit(("book", m[1]), 6)
        if rid in reg.witnesses:
            owner = reg.witnesses[rid]["candidate"]
            if (
                "choose four spells from your spellbook" in s
                and "for which you have spell slots" in s
            ):
                emit(("requires_book", owner), 4)
            m = re.search(r"Prepared Spells column of the (\w+) Features table", s)
            if m:
                emit(("preparation", m[1]), owner)
    claims = len(edges)
    for (base, row, col), entry in rows.items():
        heading = reg.items[entry["heading"]]["text"]
        values = entry["values"]
        labels = [x[-1] for x in entry["headers"]]
        m = re.search(r"Level (\d+) (\w+) Spells\)?$", heading)
        if m and labels[0] == "Spell":
            key = ("list", m[2], int(m[1]), values[0])
            value = (base, row, col)
        elif (
            heading.endswith(" Features")
            and labels[0] == "Level"
            and values[0] == "1"
            and "Prepared Spells" in labels
            and "Proficiency Bonus" in labels
            and "1" in labels
        ):
            key = ("progress", heading.removesuffix(" Features"))
            value = tuple(
                int(values[labels.index(k)])
                for k in ("Proficiency Bonus", "Prepared Spells", "1")
            )
        else:
            continue
        edges[key].append((value, heading, entry["locators"]))
    state.update(edges=dict(edges))
    return dict(
        records=len(reg.bound),
        rows=len(rows),
        claims=claims,
        tables=len(edges) - claims,
    )
