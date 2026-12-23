"""Resolve reviewed PDF locators to original Stage B units on a copy of Gold."""

import json
from pathlib import Path

import blake3

from extraction.unit_identity import compute_evidence_unit_id
from semantic_lifting.reviewed import digest, require
from semantic_lifting.srd_program import Slice


def verify_units(record, raw):
    require(digest(raw) == record["stage_b"], "stage B revision")
    page = json.loads(raw)
    require(page["gates_passed"] is True, "stage B gate")
    ordered = page["units"]
    ids = record["units"]
    positions = [i for i, u in enumerate(ordered) if u["unit_id"] in ids]
    require(
        positions and positions == list(range(positions[0], positions[0] + len(ids))),
        "unit span",
    )
    span = [ordered[i] for i in positions]
    require(
        [u["unit_id"] for u in span] == ids and len(set(ids)) == len(ids), "unit order"
    )
    result = {}
    for unit in span:
        identity = compute_evidence_unit_id(
            **{
                k: unit[k]
                for k in (
                    "text",
                    "structural_path",
                    "page_fingerprint",
                    "source_line_start",
                    "source_line_end",
                    "unit_type",
                )
            }
        )
        require(
            identity == unit["unit_id"]
            and unit["page_fingerprint"] == record["fingerprint"]
            and blake3.blake3(unit["text"].encode()).hexdigest()
            == unit["content_hash"],
            "physical evidence",
        )
        result[identity] = {
            "pdf_page": record["page"],
            "page_fingerprint": unit["page_fingerprint"],
            "content_hash": unit["content_hash"],
        }
    text = " ".join(
        [span[0]["text"].replace(" — ", " ", 1), *(u["text"] for u in span[1:])]
    )
    require(digest(text.encode()) == record["anchor"], "locator text")
    return result


def bind(graph, metadata, manifest, directory: Path):
    """Require a frozen manifest. Never read a page path from the graph."""
    edition = manifest["edition"]
    require(edition == metadata["pdf"], "edition")
    evidence = graph.evidence.copy()
    mapping = {}
    for record in manifest["bindings"]:
        page = record["page"]
        require(type(page) is int and page > 0, "physical page")
        stem = f"SRD_CC_v5.2.1_p{page - 1}"
        folder = directory / stem
        require(
            digest((folder / (stem + ".png")).read_bytes()) == record["image"], "render"
        )
        units = verify_units(
            record, (folder / "stageB.evidence_units.json").read_bytes()
        )
        locator = f"pdf:{edition}:{page}:" + record["anchor"]
        require(locator not in mapping and locator not in evidence, "duplicate locator")
        mapping[locator] = list(units)
        for key, value in units.items():
            require(evidence.setdefault(key, value) == value, "conflicting evidence")
    edges = []
    used = set()
    for edge in graph.edges:
        locator = edge["object"]
        if edge["predicate"] != "supported_by" or locator not in mapping:
            edges.append(edge)
            continue
        used.add(locator)
        edges.append(dict(edge, predicate="located_by"))
        edges.extend(dict(edge, object=unit) for unit in mapping[locator])
    require(used and used == mapping.keys(), "unused locator")
    return Slice(graph.nodes, edges, evidence)
