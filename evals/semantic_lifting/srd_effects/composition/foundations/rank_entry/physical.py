"""Rebind only verified PDF anchors to their frozen Stage B units."""

from pathlib import Path
import json
import os
from semantic_lifting.physical_bindings import verify_units
from semantic_lifting.reviewed import digest, require


def files(page):
    stem = f"SRD_CC_v5.2.1_p{page - 1}"
    base = Path(os.environ["STGB"]) / stem
    return {
        f"stage{page}": base / "stageB.evidence_units.json",
        f"image{page}": base / (stem + ".png"),
    }


def original_span(row, text):
    start, n = row["start"], row["length"]
    require(
        type(start) is int
        and type(n) is int
        and start >= 0
        and n > 0
        and start + n <= len(text),
        "bounds",
    )
    passage = text[start : start + n]
    require(
        text.count(passage) == 1 and digest(passage.encode()) == row["locator"],
        "span",
    )


def bind(g, u, policy, book, pages):
    original = g.links(policy, "supported_by")
    require(len(original) == 2 and [r["page"] for r in pages] == [24, 25], "span scope")
    bind_verified(g, u, policy, book, pages, original_span)


def bind_verified(g, u, policy, book, pages, verify):
    staged = []
    for row in pages:
        p = row["page"]
        paths = files(p)
        require(
            digest(paths[f"image{p}"].read_bytes()) == row["image"], "page revision"
        )
        raw = paths[f"stage{p}"].read_bytes()
        verified = verify_units(row, raw)
        (key,) = verified
        (unit,) = [item for item in json.loads(raw)["units"] if item["unit_id"] == key]
        text = unit["text"]
        verify(row, text)
        locator = f"pdf:{book}:{p}:" + row["locator"]
        matches = [
            e
            for e in g.edges
            if e["subject"] == policy
            and e["predicate"] == "supported_by"
            and e["object"] == locator
        ]
        require(
            len(matches) == 1
            and (key not in u or u[key] == text)
            and (key not in g.evidence or g.evidence[key] == verified[key]),
            "conflicting span",
        )
        staged.append((matches[0], key, text, verified[key]))
    for edge, key, text, proof in staged:
        edge["predicate"] = "located_by"
        u[key] = text
        g.evidence[key] = proof
        g.edges.append(dict(subject=policy, predicate="supported_by", object=key))
