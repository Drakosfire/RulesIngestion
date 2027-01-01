"""Compare the printed subtitle with a single independently cited Gold unit.

This is an offline source audit. No text processing is installed in a game.
"""

from collections import defaultdict
import re
import unicodedata

import pymupdf
from semantic_lifting.reviewed import canonical, digest, require


def norm(text):
    return "".join(
        c for c in unicodedata.normalize("NFKC", text).casefold() if c.isalnum()
    )


def columns(path, pages):
    spans = defaultdict(list)
    with pymupdf.open(path) as pdf:
        for p in sorted(pages):
            for b in pdf[p - 1].get_text("dict", flags=0)["blocks"]:
                for line in b.get("lines", []):
                    for s in line["spans"]:
                        x, y = [round(n) for n in s["bbox"][:2]]
                        if s["text"].strip():
                            spans[p, x // 300].append(
                                (y, x, s["font"], s["text"].strip())
                            )
    return {k: sorted(v) for k, v in spans.items()}


def subtitle(heading, spans):
    # Stay in the physical column. A missing line never means "no bond".
    rows = []
    y0 = heading.y
    for y, x, font, text in spans[heading.page, heading.x // 300]:
        if y <= heading.y + 5:
            continue
        if y - y0 > (14 if rows else 18):
            break
        if not rows and font.startswith("GillSans"):
            y0 = y
            continue
        if font != "Cambria-Italic":
            break
        rows.append((x, y, text))
        y0 = y
    return rows


def requirement(text):
    if not text or "," not in text or text.count("(") != text.count(")"):
        return None
    if "attun" not in text.lower():
        return ("no_header_requirement", "")
    match = re.fullmatch(
        r"(?:[^()]|\((?!Requires Attunement)[^()]*\))*\(Requires Attunement(?: by ([^()]+))?\)",
        text,
    )
    if not match:
        return None
    return ("restricted", match[1]) if match[1] else ("required", "")


def align(graph, units, key, heading, source, lines, local=()):
    witness = graph.nodes[key]["definition_witness"]
    require(
        witness
        == dict(
            family="magic item",
            page=heading.page,
            x=heading.x,
            y=heading.y,
            title=heading.label,
            source=source,
        ),
        "wrong source witness",
    )
    text = " ".join(r[-1] for r in lines)
    role = requirement(text)
    if not role:
        return None, "subtitle"
    evidence = []
    for ref in sorted(graph.links(key, "supported_by")):
        if ref not in units or graph.evidence[ref].get("pdf_page") != heading.page:
            continue
        if norm(units[ref]).startswith(norm(heading.label + text)):
            evidence.append(ref)
    # A direct PDF anchor does not make a passage independent support
    # for the whole definition. Compare a separate same-page header only.
    basis = "direct"
    if not evidence and any(
        ref.startswith(f"pdf:{source}:{heading.page}:")
        for ref in graph.links(key, "supported_by")
    ):
        basis = "header_only"
        evidence = [
            ref
            for ref in local
            if ref in units
            and graph.evidence[ref].get("pdf_page") == heading.page
            and norm(units[ref]).startswith(norm(heading.label + text))
        ]
    if len(evidence) != 1:
        return None, "source"
    return dict(
        state=role[0],
        qualifier=role[1],
        evidence=evidence[0],
        basis=basis,
        locator=digest(canonical([witness, lines])),
    ), ""
