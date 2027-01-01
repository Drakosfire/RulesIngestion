"""Offline audit. Never turn a passage or a link into an executable attack."""

from collections import Counter, defaultdict
import re
from semantic_lifting.reviewed import require
from ..components.components import labels, location


def reading_order(spans):
    # Italic labels can sit one point higher than values on the same line.
    line = []
    for item in sorted(spans, key=lambda s: (s[0], s[1] // 300, s[2], s[1])):
        p, x, y = item[:3]
        if line and (
            p != line[0][0] or x // 300 != line[0][1] // 300 or y - line[0][2] > 1
        ):
            yield from sorted(line, key=lambda s: s[1])
            line = []
        line.append(item)
    yield from sorted(line, key=lambda s: s[1])


def passages(spans, blocks):
    printed = labels(spans, blocks)
    markers = {(r["page"], r["x"], r["y"]): location(r) for r in printed}
    require(len(markers) == len(printed), "duplicate label")
    segments = {k: [] for k in markers.values()}
    current = None
    stops = {(v["page"], v["x"], v["y"]) for v in blocks.values()}
    for p, x, y, f, size, t in reading_order(spans):
        pt = p, x, y
        if pt in stops or (f == "GillSans" and size == 12):
            current = None
        if f == "Optima-BoldItalic":
            if pt in markers:
                current = markers[pt]
            continue
        if current and f.startswith("Optima"):
            segments[current].append(t)
    return printed, {
        k: re.sub(r"(?<=[a-z])[-\xad] (?=[a-z])", "", " ".join(v).replace("−", "-"))
        for k, v in segments.items()
    }


ROLL = re.compile(
    r"\b(Melee or Ranged|Melee|Ranged) Attack Roll\s*:\s*([+-]?\s*\d+)?", re.I
)
HIT = re.compile(r"\bHit\s*:\s*(\d+)\s*(?:\(([^)]*)\)\s*)?([A-Za-z]+)\s+damage\b", re.I)


def compact(value):
    return re.sub(r"\s", "", value).casefold() if isinstance(value, str) else None


def compare(fields, key, expected, convert):
    if key not in fields:
        return "absent"
    actual = convert(fields[key])
    if actual is None or expected is None:
        return "review"
    return "match" if actual == expected else "conflict"


def exact_int(n):
    return n if type(n) is int else None


def damage_value(d):
    if (
        not isinstance(d, dict)
        or not isinstance(d.get("type"), str)
        or exact_int(d.get("amount")) is None
        or "dice" not in d
        or (d["dice"] is not None and not isinstance(d["dice"], str))
    ):
        return None
    return d["amount"], compact(d["dice"]), compact(d["type"])


def geometry(text):
    # Check only direct, unambiguous numbers in the attack entry.
    reach = re.search(r"\breach\s+(\d+)\s+(?:ft\.|feet)", text, re.I)
    span = re.search(r"\brange\s+(\d+)(?:/(\d+))?\s+(?:ft\.|feet)", text, re.I)
    expected = {}
    if reach:
        expected["melee"] = [int(reach[1])]
    if span:
        expected["ranged"] = [int(n) for n in span.groups() if n]
    return expected


def distance(m, mode, text):
    expected = geometry(text)
    if set(expected) != set(mode.split("+")):
        return "review"
    if (
        sum(k in m for k in ("range", "range_ft", "range_feet", "normal_range_ft")) > 1
        or sum(k in m for k in ("reach", "reach_ft", "reach_feet")) > 1
        or sum(k in m for k in ("long", "long_range_ft")) > 1
    ):
        return "review"
    terms = {"melee": [], "ranged": []}
    for k in (
        "range",
        "range_ft",
        "range_feet",
        "normal_range_ft",
        "reach",
        "reach_ft",
        "reach_feet",
    ):
        if k in m:
            part = "melee" if k.startswith("reach") or mode == "melee" else "ranged"
            terms[part].append(m[k])
    for k in ("long", "long_range_ft"):
        if k in m:
            if not terms["ranged"]:
                return "review"
            terms["ranged"].append(m[k])
    actual = {k: v for k, v in terms.items() if v}
    if "ranges" in m:
        if actual:
            return "review"
        actual = m["ranges"]
    if not actual:
        return "absent"
    if not isinstance(actual, dict) or not all(
        isinstance(v, list) and all(exact_int(n) is not None for n in v)
        for v in actual.values()
    ):
        return "review"
    return "match" if actual == expected else "review"


def assess(text, m, shared):
    text = text.removeprefix(". ")
    roll = ROLL.search(text)
    if not roll:
        return dict(
            mode="review"
            if re.search(r"attack\s*roll\s*:|\bhit\s*:", text, re.I)
            else "other"
        )
    mode = roll[1].casefold().replace(" or ", "+")
    hit = HIT.search(text)
    source = int(compact(roll[2])) if roll[2] else None
    damage = (int(hit[1]), compact(hit[2]), compact(hit[3])) if hit else None
    prefix = text[roll.end() : hit.start()].strip() if hit else ""
    ordinary = hit and re.fullmatch(
        r" plus \d+(?: \([^)]+\))? [A-Za-z]+ damage\.", text[hit.end() :], re.I
    )
    clean = (
        hit
        and (text[hit.end() :].strip() == "." or ordinary)
        and set(geometry(prefix)) == set(mode.split("+"))
        and not text[: roll.start()].strip()
        and source is not None
        and re.fullmatch(
            r", (?:reach \d+ (?:ft\.|feet)(?: or )?)?(?:range \d+(?:/\d+)? (?:ft\.|feet))?\.?",
            prefix,
            re.I,
        )
        and re.search(r"\b(?:reach|range)\b", prefix)
    )
    return dict(
        mode=mode,
        bonus="shared" if shared else compare(m, "attack_bonus", source, exact_int),
        distance="shared" if shared else distance(m, mode, prefix),
        damage="shared"
        if shared
        else "other_event"
        if "damage_event" in m
        else compare(m, "damage", damage, damage_value),
        form=("dice" if hit[2] else "fixed") if hit else "review",
        context=("two_parts" if ordinary else "simple") if clean else "review",
    )


def reconcile(printed, segments, grouped, graph, rows):
    refs = defaultdict(set)
    for e in graph.edges:
        if e["predicate"] == "uses_concept":
            refs[e["subject"]].add(e["object"])
    positions = {location(w): (k, w) for k, ws in grouped.items() for w in ws}
    require(
        len(positions)
        == sum(map(len, grouped.values()))
        == len(printed)
        == len(segments),
        "missing physical occurrence",
    )
    require(
        grouped.keys() == {k for k, r in rows.items() if r["printed_components"]},
        "catalog population",
    )
    decisions = {}
    for r in printed:
        loc = location(r)
        k, w = positions[loc]
        require(
            loc not in decisions and all(w[a] == v for a, v in r.items()),
            "source mismatch",
        )
        owner = w["owner"]
        marker = loc + " " + w["section"] + " " + w["title"]
        require(
            rows[k]["component_owner"] == owner
            and marker in rows[k]["printed_components"].split("|"),
            "catalog occurrence",
        )
        m = graph.nodes[k].get("mechanics", {})
        require(
            segments[loc] and len(ROLL.findall(segments[loc])) <= 1,
            "unresolved passage boundary",
        )
        d = assess(segments[loc], m, len(grouped[k]) != 1)
        decisions[loc] = dict(
            key=k,
            owner=owner,
            section=w["section"],
            linked="monster_attack_notation" in refs[k],
            fields=sorted(m),
            **d,
        )
    return decisions


def report(decisions):
    rows = list(decisions.values())
    strikes = [d for d in rows if "bonus" in d]

    def both(r):
        return r["bonus"] == r["damage"] == "match"

    stats = dict(
        blocks=len({r["owner"] for r in rows}),
        labels=len(rows),
        matched=sum(n == 1 for n in Counter(r["key"] for r in rows).values()),
        attack_lines=len(strikes),
        attack_owners=len({r["owner"] for r in strikes}),
        non_attack_lines=len(rows) - len(strikes),
        attack_bonus=sum(r["bonus"] == "match" for r in strikes),
        damage=sum(r["damage"] == "match" for r in strikes),
        holds=len(strikes),
        linked=sum(r["linked"] for r in strikes),
    )
    simple = [r for r in strikes if r["context"] == "simple"]

    def signature(r):
        return "/".join([r["mode"], r["form"]])

    patterns = defaultdict(list)
    for loc, r in decisions.items():
        if "bonus" in r:
            signature_key = " ".join(
                [
                    r["mode"],
                    r["form"],
                    r["context"],
                    r["bonus"],
                    r["damage"],
                    r["distance"],
                    "linked" if r["linked"] else "unlinked",
                ]
            )
            patterns[signature_key].append(loc)
    return dict(
        groups={k: sorted(v) for k, v in patterns.items()},
        stats=stats,
        complete_fields=sum(both(r) and r["distance"] == "match" for r in simple),
        simple=Counter(signature(r) for r in simple),
        simple_owners=len({r["owner"] for r in simple}),
        mode=Counter(r["mode"] for r in rows),
        link_outside=sum(r["linked"] for r in rows if "bonus" not in r),
        both=sum(map(both, strikes)),
        simple_both=sum(both(r) and r["context"] == "simple" for r in strikes),
        fields=Counter(k for r in strikes for k in r["fields"]),
        **{
            k: Counter(r[k] for r in strikes)
            for k in ("bonus", "damage", "distance", "form", "context", "section")
        },
    )
