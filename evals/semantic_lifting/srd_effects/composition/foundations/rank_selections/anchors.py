"""Recover only unambiguous contiguous Stage B spans at their pinned page."""

import json
from evals.semantic_lifting.srd_effects.composition.foundations.rank_entry.physical import (
    files,
)
from semantic_lifting.physical_bindings import verify_units
from semantic_lifting.reviewed import digest, require

PAGES = (115, 146, 147, 157, 158, 162)


def anchored(units, expected):
    hits = []
    for i, u in enumerate(units):
        body = u["text"].replace(" — ", " ", 1)
        for end in range(i + 1, len(units) + 1):
            if end > i + 1:
                body += " " + units[end - 1]["text"]
            # Only a full digest match qualifies. Never rewrite the stored text.
            for printed in {
                body,
                body.replace("\n", " "),
                body.replace(" — ", " ").replace("'", "’"),
            }:
                if digest(printed.encode()) == expected:
                    hits.append((i, end, digest(body.encode())))
    require(len(hits) == 1, "ambiguous or absent physical span")
    return hits[0]


def attach(g, texts, frozen):
    count = 0
    for edge in list(g.edges):
        key = edge["subject"]
        if (
            edge["predicate"] != "supported_by"
            or not edge["object"].startswith("pdf:")
            or g.nodes[key].get("kind") != "Spell"
        ):
            continue
        _, book, p, anchor = edge["object"].split(":")
        page = int(p)
        require(page in PAGES and frozen["book"] == book, "unregistered page")
        stage = f"stage{page}"
        data = files(page)[stage].read_bytes()
        require(
            digest(data) == frozen[stage]
            and digest(files(page)[f"image{page}"].read_bytes())
            == frozen[f"image{page}"],
            "page changed",
        )
        items = json.loads(data)["units"]
        start, end, raw = anchored(items, anchor)
        picked = items[start:end]
        proof = verify_units(
            dict(
                stage_b=frozen[stage],
                page=page,
                fingerprint=picked[0]["page_fingerprint"],
                units=[u["unit_id"] for u in picked],
                anchor=raw,
            ),
            data,
        )
        edge["predicate"] = "located_by"
        prior = g.links(key, "supported_by")
        for u in picked:
            unit = u["unit_id"]
            require(
                texts.setdefault(unit, u["text"]) == u["text"]
                and g.evidence.setdefault(unit, proof[unit]) == proof[unit],
                "unit conflict",
            )
            if unit not in prior:
                g.edges.append(dict(subject=key, predicate="supported_by", object=unit))
        count += 1
    require(count == 7, "physical scope")
    return count
