"""Read printed initial and joining rules independently of the projection."""

import re
import subprocess
from itertools import permutations
from semantic_lifting.reviewed import require

AXES = sorted("strength dexterity constitution intelligence wisdom charisma".split())


def printed(book):
    s = subprocess.run(
        ["pdftotext", "-f", "26", "-l", "81", "-raw", book, "-"],
        capture_output=True,
        check=True,
        text=True,
    ).stdout
    s = " ".join(s.replace("-\n", "").split())
    starts = re.findall(
        r"Core (\w+) Traits Primary Ability .{1,140}?Saving Throw Proficiencies (\w+) and (\w+) Skill Proficiencies",
        s,
    )
    entries = re.findall(r"As a Multiclass Character • (.*?) •", s)
    require(len(starts) == len(entries) == 12, "printed training population")
    values = {}
    for (key, a, b), entry in zip(starts, entries, strict=True):
        require(
            "Core " + key + " Traits table" in entry
            and "Hit Point Die" in entry
            and "sav" not in entry.lower(),
            "joining scope",
        )
        values[key.lower()] = sorted([a.lower(), b.lower()])
    require(len(values) == 12, "repeated table")
    require(
        "Level 14: Disciplined Survivor Your physical and mental discipline grant you proficiency in all saving throws."
        in s
        and "Level 15: Slippery Mind Your cunning mind is exceptionally difficult to control. You gain proficiency in Wisdom and Charisma saving throws."
        in s,
        "later gains",
    )
    return values


def reference(values, rows, scores):
    first = rows[0][0]
    ranks = dict(rows)
    bonus = 2 + (sum(ranks.values()) - 1) // 4
    out = {}
    for axis in AXES:
        earned = []
        if axis in values[first]:
            earned.append(first)
        if ranks.get("monk", 0) >= 14:
            earned.append("monk")
        if ranks.get("rogue", 0) >= 15 and axis in ("wisdom", "charisma"):
            earned.append("rogue")
        out[axis] = dict(
            owners=sorted(earned),
            value=(scores[axis] - 10) // 2 + (bonus if earned else 0),
        )
    return out


def cases(values):
    def case(kind, rows, n):
        scores = {k: 1 + (n + i) % 30 for i, k in enumerate(AXES)}
        return (
            kind,
            rows,
            dict(first=rows[0][0], scores=scores),
            reference(values, rows, scores),
        )

    for k in sorted(values):
        for n in range(1, 21):
            yield case("single", [[k, n]], n)
        for n in range(30):
            yield case("scores", [[k, 20]], n)
    for a, b in permutations(sorted(values), 2):
        for i in range(1, 20):
            for j in range(1, 21 - i):
                yield case("paired", [[a, i], [b, j]], i + 2 * j)
