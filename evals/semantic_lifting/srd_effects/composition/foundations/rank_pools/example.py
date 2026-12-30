"""Recover two locator variants while preserving the actual extracted units."""

from evals.semantic_lifting.srd_effects.composition.foundations.rank_entry.physical import (
    bind_verified,
)
from semantic_lifting.reviewed import digest, require


def verify(row, text):
    offset = row["offset"]
    before, after = row["unit_text"], row["printed"]
    require((before, after) in (("", "- "), ("'", "’")), "unreviewed substitution")
    require(
        type(offset) is int
        and 0 < offset < len(text)
        and text.startswith(before, offset),
        "wrong offset",
    )
    original = text[:offset] + after + text[offset + len(before) :]
    require(digest(original.encode()) == row["locator"], "locator mismatch")


def bind(g, units, example, book, pages):
    refs = g.links(example, "supported_by")
    require(
        len(refs) == 3
        and len(refs & g.evidence.keys()) == 1
        and [r["page"] for r in pages] == [25, 26],
        "example support",
    )
    bind_verified(g, units, example, book, pages, verify)
