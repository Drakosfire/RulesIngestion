"""Pin original physical pages and qualify their existing concept edges."""

import json
import os
from pathlib import Path
from semantic_lifting.physical_bindings import verify_units
from semantic_lifting.reviewed import require, digest

MANIFEST = Path(__file__).with_name("pages.json")


def paths(record):
    stem = f"SRD_CC_v5.2.1_p{record['page'] - 1}"
    folder = Path(os.environ["PAGES"]) / stem
    return folder / (stem + ".png"), folder / "stageB.evidence_units.json"


def pins(gate):
    files = {
        "source_pdf": Path(os.environ["SRD"]),
        "entity_pages": MANIFEST,
        "entity_lift": Path(__file__),
    }
    for row in gate.load(MANIFEST)["pages"]:
        for p in paths(row):
            files[str(row["page"]) + p.name] = p
    return {k: gate.digest(p) for k, p in files.items()}


def bind(g, u, data):
    book = json.loads(MANIFEST.read_bytes())
    require(digest(Path(os.environ["SRD"]).read_bytes()) == book["pdf"], "wrong source")
    for row in book["pages"]:
        img, stage = paths(row)
        require(digest(img.read_bytes()) == row["image"], "wrong page")
        raw = stage.read_bytes()
        units = verify_units(row, raw)
        locator = f"pdf:{book['pdf']}:{row['page']}:{row['locator']}"
        edges = [
            e
            for e in g.edges
            if e["predicate"] == "supported_by" and e["object"] == locator
        ]
        require(
            len(edges) == 1 and edges[0]["subject"] == row["owner"], "unverified span"
        )
        edges[0]["predicate"] = "located_by"
        for unit in json.loads(raw)["units"]:
            k = unit["unit_id"]
            if k in units:
                require(
                    g.evidence.setdefault(k, units[k]) == units[k]
                    and u.setdefault(k, unit["text"]) == unit["text"],
                    "conflicting support",
                )
                g.edges.append(
                    dict(subject=row["owner"], predicate="supported_by", object=k)
                )
    # Keep the source discriminator in Gold. Execution sees a typed manifestation.
    for node in g.nodes.values():
        m = node.get("mechanics", {})
        if "summon_dragon" in m and "initiative_count" in m:
            require(
                m.pop("summon_dragon") is True and "summon_creature" not in m,
                "conflicting manifestation",
            )
            m["summon_creature"] = True
    for owner, extra in data.items():
        node = g.nodes[owner]
        require(
            g.links(owner, "supported_by") <= g.evidence.keys()
            and g.links(owner, "supported_by"),
            "unverified statistic",
        )
        m = node.setdefault("mechanics", {})
        require(not m.keys() & extra.keys(), "overwriting stat")
        m.update(extra)
        node.setdefault("semantics", {})["linked_fields"] = sorted(m)
