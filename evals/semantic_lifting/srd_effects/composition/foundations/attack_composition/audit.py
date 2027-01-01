"""Offline dependency screen. Neither strings nor graph references grant an action."""

from collections import Counter, defaultdict
import re
from semantic_lifting.reviewed import require, canonical, digest

# Match the entire sentence. Keep qualifications, replacements and extra actions
# outside the simple shapes, even when the first clause would match.
LABEL = r"[A-Za-z’'\-]+(?: [A-Za-z’'\-]+)*"
COUNT = r"(?:two|three|four|five|six)"
PATTERNS = {
    "repeat": rf"{COUNT} ({LABEL}) attacks",
    "choice": rf"{COUNT} attacks, using (?:its )?({LABEL}) (?:and|or) ({LABEL}) in any combination",
    "choice3": rf"{COUNT} attacks, using ({LABEL}), ({LABEL}), or ({LABEL}) in any combination",
    "two_one": rf"{COUNT} ({LABEL}) attacks and one ({LABEL}) attack",
    "three_terms": rf"one ({LABEL}) attack, {COUNT} ({LABEL}) attacks, and one ({LABEL}) attack",
    "pair": rf"one ({LABEL}) attack and one ({LABEL}) attack",
    "mixed": rf"(?:one|{COUNT}) ({LABEL}) attacks? and {COUNT} ({LABEL}) attacks",
}


def shape(text):
    match = re.fullmatch(r"The [^.,;:]+? makes ([^.]+)\.", text)
    if match:
        for kind, pattern in PATTERNS.items():
            found = re.fullmatch(pattern, match[1])
            if found and not any(
                re.search(r"\b(?:or|and|if|other|then|using)\b", label)
                for label in found.groups()
            ):
                return kind, found.groups()
    return "review", ()


def impact(text, title):
    patterns = {
        "save": r"saving throw",
        "condition": r"condition\b",
        "qualified": r"\b(?:if|unless|while|when|instead|only|or more)\b",
        "grapple": r"grappled|escape DC",
        "ongoing": r"\b(?:until|each|start of|end of)\b",
        "movement": r"push(?:ed|es)|pull(?:ed|s)|moved|knocked",
        "alternative": r" or \d+ ",
        "healing": r"regains?|temporary hit points",
    }
    patterns.update(
        derived=r"spell attack modifier|spell’s level|spellcasting ability",
        automatic=r"automatic hit",
        maximum=r"hit point maximum",
        exception=r"doesn’t grant Resistance",
        selected_type=r"type chosen",
        return_rule=r"hit or miss",
        notation=r"\+\d+ to hit,",
    )
    found = [k for k, v in patterns.items() if re.search(v, text, re.I)]
    if "Form Only" in title:
        found.append("form")
    if "Recharge" in title:
        found.append("recharge")
    return sorted(found) or ["other"]


def membership(roster, catalog, occurrences):
    actions = {}
    for owner, card in roster["actors"].items():
        require(card["actions"], "empty grant")
        for key, item in card["actions"].items():
            witness = occurrences.get(item["at"])
            require(
                witness
                and witness["key"] == key
                and witness["owner"] == owner
                and witness["mode"] != "other"
                and key not in actions
                and catalog[key]["component_owner"] == owner,
                "foreign action",
            )
            program = roster["programs"][key]
            require(
                program["ports"]["offer"]["profile"]["owner"] == owner
                and not program["held"]
                and digest(canonical(program)) == item["sha256"],
                "changed program",
            )
            actions[key] = owner
    expected = {
        k
        for k, row in catalog.items()
        if row["related_capability"].endswith(" | Combat service hit, debit and Undo")
    }
    require(actions.keys() == roster["programs"].keys() == expected, "changed grants")
    return actions


def dependency(labels, owner, local, grants, references):
    children = []
    for label in labels:
        matches = local.get((owner, label), [])
        if len(matches) != 1:
            return "unresolved", []
        children.append(matches[0])
    if any(grants.get(child) != owner for child in children):
        return "held_child", children
    return ("referenced" if set(children) <= references else "candidate"), children


def compare(occurrences, segments, titles, shared, grants, references):
    local = defaultdict(list)
    held = {}
    for place, r in occurrences.items():
        if r["mode"] == "other":
            continue
        if place not in shared:
            local[r["owner"], titles[place].removesuffix(".")].append(r["key"])
        if place in shared or r["key"] not in grants:
            held[place] = impact(segments[place], titles[place])
    sequences = {}
    for place, r in occurrences.items():
        if not titles[place].startswith("Multiattack"):
            continue
        text = segments[place]
        kind, labels = shape(text)
        if place in shared or r["section"] != "Actions":
            kind, labels = "bundled", ()
        state, children = ("review", [])
        if labels:
            state, children = dependency(
                labels, r["owner"], local, grants, references.get(r["key"], set())
            )
        sequences[place] = dict(
            key=r["key"],
            owner=r["owner"],
            shape=kind,
            state=state,
            children=children,
            replace=bool(re.search(r"\breplace", text, re.I)),
        )
    return dict(sequences=sequences, held=held)


def report(data):
    seq = data["sequences"]
    return dict(
        partition=dict(Counter(r["shape"] + "." + r["state"] for r in seq.values())),
        counts=dict(Counter(r["state"] for r in seq.values())),
        replacements=sum(r["replace"] for r in seq.values()),
        impact=dict(Counter(i for kinds in data["held"].values() for i in kinds)),
        signatures=dict(Counter("+".join(kinds) for kinds in data["held"].values())),
    )


def repeat_evidence(row, text, terms):
    """Compare existing authoring shapes. No program is emitted by this audit."""
    (child,) = row["children"]
    count = ("one", "two", "three", "four", "five", "six").index(
        text.split(" makes ", 1)[1].split()[0]
    ) + 1
    if not terms:
        return "missing"
    if set(terms) == {"multiattack"} and isinstance(terms["multiattack"], dict):
        nested = terms["multiattack"]
        keys = [key for key in nested if key + "_count" in nested]
        if len(keys) != 1 or len(nested) != 2:
            return "review"
        label = keys[0]
        terms = dict(attack=nested[label], count=nested[label + "_count"])
    if set(terms) == {"attack", "count"}:
        return (
            "match"
            if canonical(terms) == canonical(dict(attack=child, count=count))
            else "conflict"
        )
    if set(terms) == {"owner", "options"}:
        return (
            "match"
            if terms == dict(owner=row["owner"], options=[[child] * count])
            else "conflict"
        )
    return "review"
