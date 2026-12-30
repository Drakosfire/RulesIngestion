"""Retain every direct PDF locator on the existing class evidence."""

import json
import os
import re
import subprocess
from semantic_lifting.reviewed import digest, require
from semantic_lifting.physical_bindings import verify_units
from evals.semantic_lifting.srd_effects.composition.foundations.source_locators.recover import (
    normalized,
)
from .inputs import files, PAGES, here

LOCATIONS = json.loads((here / "locations.json").read_bytes())


def locate(items, page, anchor):
    # Unit selection and boundaries are observations on one pinned edition.
    index, length, start = LOCATIONS[str(page)]
    arg = str(page)
    body = normalized(
        subprocess.run(
            ["pdftotext", "-f", arg, "-l", arg, "-raw", os.environ["SRD"], "-"],
            check=True,
            capture_output=True,
            text=True,
        ).stdout
    )
    found = [
        body[i : i + length]
        for i in range(len(body) - length + 1)
        if digest(body[i : i + length].encode()) == anchor
    ]
    require(len(found) == 1, f"PDF locator {page}")
    printed = found[0]
    text = items[index]["text"]
    norm = normalized(
        re.sub("<[^>]+>", " ", text).replace(" — ", " ").replace("'", "’")
    )
    if page == 62:
        require(printed[102:104] == "- ", "line wrap")
        printed = printed[:102] + printed[104:]
    if page == 46:
        # The extracted table lost the printed tier. Keep the PDF locator
        # and existing support. Do not assert that this OCR unit proves the tier.
        require(printed[76:78] == "5 ", "changed table discrepancy")
        printed = printed[:76] + printed[78:]
    require(norm[start : start + len(printed)] == printed, f"printed span {page}")
    return [items[index]], digest(text.replace(" — ", " ", 1).encode())


def attach(g, texts, frozen):
    records = {
        e["subject"] for e in g.edges if e["predicate"] == "feature_evidence_for"
    }
    seen = {}
    for edge in list(g.edges):
        key = edge["subject"]
        if (
            edge["predicate"] != "supported_by"
            or key not in records
            or not edge["object"].startswith("pdf:")
        ):
            continue
        _, book, p, anchor = edge["object"].split(":")
        page = int(p)
        require(
            page in PAGES
            and seen.setdefault(page, (key, anchor)) == (key, anchor)
            and frozen["book"] == book,
            "page scope",
        )
        paths = files(page)
        data = paths["stage" + p].read_bytes()
        require(
            digest(data) == frozen["stage" + p]
            and digest(paths["image" + p].read_bytes()) == frozen["image" + p],
            "page changed",
        )
        items = json.loads(data)["units"]
        picked, raw = locate(items, page, anchor)
        proof = verify_units(
            dict(
                stage_b=frozen["stage" + p],
                page=page,
                fingerprint=picked[0]["page_fingerprint"],
                units=[u["unit_id"] for u in picked],
                anchor=raw,
            ),
            data,
        )
        edge["predicate"] = "located_by"
        if page == 46:
            require(
                any(
                    g.evidence[u]["pdf_page"] == page
                    and digest(normalized(re.sub("<[^>]+>", " ", texts[u])).encode())
                    == anchor
                    for u in g.links(key, "supported_by") & g.evidence.keys()
                ),
                "missing original support",
            )
            continue
        for u in picked:
            unit = u["unit_id"]
            require(
                texts.setdefault(unit, u["text"]) == u["text"]
                and g.evidence.setdefault(unit, proof[unit]) == proof[unit],
                "unit conflict",
            )
            if unit not in g.links(key, "supported_by"):
                g.edges.append(dict(subject=key, predicate="supported_by", object=unit))
    require(seen.keys() == set(PAGES), "missing locator")
    return len(seen)
