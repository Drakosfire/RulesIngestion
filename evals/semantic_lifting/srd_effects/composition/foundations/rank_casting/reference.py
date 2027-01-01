"""Independent reference from the printed book, without graph or compiler inputs."""

import os
import re
from itertools import permutations
from semantic_lifting.reviewed import require
from ..advancement.source import controls
from ..components.study import spans
from ..rank_equipment_training.reference import pages


def printed():
    raw = " ".join(pages(28, 81).split())
    actors = re.findall(
        r"(\w+) is (?:your|the) spellcasting ability for your (\w+) spells\.", raw
    )
    axes = {cls.lower(): ability.lower() for ability, cls in actors}
    require(len(actors) == len(axes) == 8, "printed casting owners")
    sheet = " ".join(pages(23, 23).split())
    rules = " ".join(pages(106, 106).split()).replace("your ", "")
    for text, label in ((sheet, "bonus"), (rules, "modifier")):
        terms = "spellcasting ability modifier + Proficiency Bonus"
        require(
            "Spell save DC = 8 + " + terms in text
            and "Spell attack " + label + " = " + terms in text,
            "printed formula",
        )
    require(
        "each spell you prepare is associated with one of your classes, and you use the spellcasting ability of that class"
        in " ".join(pages(25, 25).lower().split()),
        "owner",
    )
    rows = controls(spans(os.environ["SRD"]))
    (table,) = [x for x in rows.values() if x["mode"] == "total"]
    classes = sorted(k for k, x in rows.items() if x["mode"] == "class")
    require(len(classes) == 12 and set(axes) <= set(classes), "class tables")
    return axes, classes, [int(row[2]) for row in table["rows"]]


def cases(classes):
    for k in classes:
        for level in range(1, 21):
            yield "ranks", [(k, level)], 14
    for a, b in permutations(classes, 2):
        for level in range(2, 21):
            for left in range(1, level):
                yield "pairs", [(a, left), (b, level - left)], 14


def expected(axes, bonuses, ranks, scores):
    total = sum(v for _, v in ranks)
    result = {}
    for owner, _ in ranks:
        if owner not in axes:
            continue
        axis = axes[owner]
        modifier = (scores[axis] - 10) // 2
        result[owner] = {
            "axis": axis,
            "attack": bonuses[total - 1] + modifier,
            "difficulty": 8 + bonuses[total - 1] + modifier,
        }
    return result
