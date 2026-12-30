"""Independent printed schedule and equipment eligibility. No compiler imports."""

import re
from semantic_lifting.reviewed import require
from ..rank_equipment_training.reference import pages, reference


def expectations():
    rows = {}
    source = reference()
    all_weapons = set()
    melee = set()
    family = None
    for line in pages(91, 91).splitlines():
        if re.fullmatch("(Simple|Martial) (Melee|Ranged) Weapons", line):
            family = line
        match = re.match(
            r"(.+?) (?:1|[12]d\d+) (?:Piercing|Slashing|Bludgeoning) ", line
        )
        if match:
            all_weapons.add(match[1])
            if "Melee" in family:
                melee.add(match[1])
    require(len(all_weapons) == 38 and len(melee) == 28, "printed weapons")
    for owner, page, table in [
        ("fighter", 48, 47),
        ("rogue", 62, None),
        ("barbarian", 29, 28),
        ("paladin", 54, None),
        ("ranger", 58, None),
    ]:
        raw = " ".join(
            pages(page, page + 1).split("Level 1: Weapon Mastery", 1)[1].split()
        )
        require("Whenever you finish a Long Rest" in raw, "event")
        if table:
            require("change one of those weapon choices" in raw, "one exchange")
            lines = re.findall(
                r"^(\d+) \+\d .*? (\d+)$", pages(table, table).rstrip(), re.MULTILINE
            )
            require([int(n) for n, _ in lines] == list(range(1, 21)), ("ranks", lines))
            counts = [int(n) for _, n in lines]
            changes = [1] * 20
            expanded = (
                melee if "Simple or Martial Melee weapons" in raw else all_weapons
            )
            start = expanded
        else:
            require(
                "two kinds of weapons" in raw
                and "with which you have proficiency" in raw
                and "change the kinds of weapons you chose" in raw,
                "proficient choices",
            )
            counts = changes = [2] * 20
            start = source[owner, "initial"] & all_weapons
            expanded = all_weapons
        rows[owner] = (counts, changes, start, expanded, not table)
    return rows
