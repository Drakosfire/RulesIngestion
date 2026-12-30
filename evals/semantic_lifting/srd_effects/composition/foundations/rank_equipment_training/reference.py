"""Independent expectations from core tables, later-entry paragraphs and pp. 91-92."""

import os
import re
import subprocess
from semantic_lifting.reviewed import require


def pages(a, b):
    raw = subprocess.check_output(
        ["pdftotext", "-f", str(a), "-l", str(b), "-raw", os.environ["SRD"], "-"],
        text=True,
    )
    return raw.replace("-\n", "")


def printed():
    weapons = {}
    group = None
    for line in pages(91, 91).splitlines():
        if re.fullmatch("(Simple|Martial) (Melee|Ranged) Weapons", line):
            group = line.split()[0]
        weapon = re.fullmatch(
            r"(.+?) (?:1|[12]d\d+) (?:Piercing|Slashing|Bludgeoning) (.*)", line
        )
        if weapon:
            name, text = weapon.groups()
            require(group and name not in weapons, "weapon table")
            weapons[name] = (group, text)
    armor = {}
    group = None
    for line in pages(92, 92).splitlines():
        if re.match(r"((Light|Medium|Heavy) Armor|Shield) \(", line):
            group = line.split()[0]
        elif group:
            item = re.fullmatch(r"(.+?) (?:\d\d|\+2) .*", line)
            require(item and item[1] not in armor, "armor table")
            armor[item[1]] = group
    require(len(weapons) == 38 and len(armor) == 13, "physical tables")
    return weapons, armor


def scopes():
    text = " ".join(pages(26, 81).split())
    tables = re.findall(
        r"Core (\w+) Traits Primary Ability .*?Weapon Proficiencies (.*?)(?: Tool Proficiencies .*?)? Armor Training (.*?) Starting Equipment",
        text,
    )
    later = re.findall(r"As a Multiclass Character • (.*?) •", text)
    options = re.findall(
        r"(\w+)\. Trained for battle, you gain proficiency with (Martial weapons) and training with (\w+ armor)\.",
        text,
    )
    require(
        len(tables) == len(later) == 12 and len(options) == 2,
        ("sources", len(tables), len(later), options),
    )
    groups = {}
    for name, w, a in tables:
        groups[name.lower(), "initial"] = (w, a)
    for body in later:
        owner = re.search(r"Core (\w+) Traits table", body)[1].lower()
        groups[owner, "joining"] = (
            "Martial" if "Martial weapons" in body else "",
            body.partition("training with ")[2],
        )
    for name, w, a in options:
        groups[name, "choice"] = (w, a)
    return groups


def reference():
    weapons, armor = printed()
    expected = {}
    for key, (text, training) in scopes().items():
        known = {k for k, tier in armor.items() if tier in training}
        for name, (family, tags) in weapons.items():
            if family not in text:
                continue
            if family == "Martial" and "property" in text:
                if not any(x in tags and x in text for x in ("Light", "Finesse")):
                    continue
            known.add(name)
        expected[key] = known
    require(len(expected) == 26, "complete scopes")
    return expected
