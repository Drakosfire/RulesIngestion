from collections import defaultdict, Counter
import re
from semantic_lifting.reviewed import require
from evals.semantic_lifting.srd_effects.composition.foundations.definitions.source import (
    titles,
)


def pos(p, x, y):
    return p, x // 300, y, x


def norm(s):
    return re.sub("[^a-z0-9]+", "", s.casefold())


def headings(spans, graph):
    root = {}
    for k, n in graph.nodes.items():
        v = n.get("definition_witness", {})
        if v.get("family") in ("class", "subclass"):
            root[pos(v["page"], v["x"], v["y"])] = k
    heads = {}
    branches = {}
    job = owner = None
    for size, h in titles(spans):
        here = pos(h.page, h.x, h.y)
        if here in root:
            owner = root[here]
            title = graph.nodes[owner]["definition_witness"]
            if title["family"] == "class":
                job = owner
            else:
                require(
                    title["title"].split(" Subclass: ")[0].casefold() == job,
                    "class owner",
                )
                branches[job] = owner
        m = re.fullmatch(r"Level (\d+): (.+)", h.label)
        if size == 12 and m:
            require(owner and 28 <= h.page <= 82, "outside class section")
            key = f"{h.page}@{h.x},{h.y}"
            heads[key] = dict(
                owner=owner,
                job=job,
                rank=int(m[1]),
                title=m[2],
                page=h.page,
                point=here,
            )
    return heads, branches


def passages(spans, heads):
    starts = {h["point"]: k for k, h in heads.items()}
    active = None
    body = defaultdict(list)
    # Italic names may sit 2 or 3 points above the surrounding baseline.
    grouped = defaultdict(list)
    for p, x, y, f, z, t in sorted(spans, key=lambda s: pos(*s[:3])):
        col = x // 300
        if f.startswith("Cambria"):
            if not grouped[p, col] or y - grouped[p, col][-1] > 3:
                grouped[p, col].append(y)

    def reading_order(s):
        p, x, y, f, z, t = s
        if f.startswith("Cambria"):
            y = max(b for b in grouped[p, x // 300] if b <= y)
        return pos(p, x, y)

    for p, x, y, f, z, t in sorted(spans, key=reading_order):
        point = pos(p, x, y)
        if point in starts:
            active = starts[point]
        elif f == "GillSans-SemiBold" and z >= 14:
            active = None
        if (
            active
            and y < 730
            and (f.startswith("Cambria") or (f == "GillSans-SemiBold" and z == 12))
        ):
            body[active].append(t)
    return {k: norm(" ".join(v)) for k, v in body.items()}


def probe(graph, units, heads, body):
    counts = defaultdict(Counter)
    for e in graph.edges:
        if e["predicate"] != "supported_by":
            continue
        key, ref = e["subject"], e["object"]
        if (
            graph.nodes[key]["type"] != "Rule"
            or "progression_witness" in graph.nodes[key]
        ):
            continue
        text = norm(units.get(ref, ""))
        if len(text) < 10:
            continue
        p = graph.evidence[ref]["pdf_page"]
        for k, h in heads.items():
            if 0 <= p - h["page"] <= 2 and text in body.get(k, ""):
                counts[key][k] += 1
    return {k: dict(c) for k, c in counts.items() if c}
