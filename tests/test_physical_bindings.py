import json

import blake3
import pytest

from extraction.unit_identity import compute_evidence_unit_id
from semantic_lifting.physical_bindings import bind, verify_units
from semantic_lifting.reviewed import Review, digest
from semantic_lifting.srd_program import Slice


def inputs():
    units = []
    for i, text in enumerate(["header — terms", "effect", "other"]):
        fields = {
            "text": text,
            "structural_path": ["chapter"],
            "page_fingerprint": "page",
            "source_line_start": i,
            "source_line_end": i,
            "unit_type": "prose",
        }
        units.append(
            dict(
                **fields,
                unit_id=compute_evidence_unit_id(**fields),
                content_hash=blake3.blake3(text.encode()).hexdigest(),
            )
        )
    raw = json.dumps({"units": units, "gates_passed": True}).encode()
    record = {
        "page": 2,
        "stage_b": digest(raw),
        "image": digest(b"png"),
        "fingerprint": "page",
        "units": [u["unit_id"] for u in units[:2]],
        "anchor": digest(b"header terms effect"),
    }
    return record, raw


def test_isolated_binding(tmp_path):
    record, raw = inputs()
    folder = tmp_path / "SRD_CC_v5.2.1_p1"
    folder.mkdir()
    (folder / "stageB.evidence_units.json").write_bytes(raw)
    image = folder / "SRD_CC_v5.2.1_p1.png"
    image.write_bytes(b"png")
    anchor = "pdf:edition:2:" + record["anchor"]
    graph = Slice(
        {},
        [
            {"subject": "a", "predicate": "supported_by", "object": k}
            for k in (anchor, "unverified", "joined")
        ],
        {"joined": {}},
    )

    def run(records, edition="edition"):
        return bind(
            graph,
            {"pdf": edition},
            {"edition": "edition", "bindings": records},
            tmp_path,
        )

    result = run([record])
    assert result.links("a", "located_by") == {anchor}
    assert result.links("a", "supported_by") == set(record["units"]) | {
        "unverified",
        "joined",
    }
    assert result.links("a", "supported_by") - result.evidence.keys() == {"unverified"}
    assert graph.evidence == {"joined": {}} and anchor in graph.links(
        "a", "supported_by"
    )
    with pytest.raises(Review, match="edition"):
        run([record], "other")
    with pytest.raises(Review, match="duplicate"):
        run([record, record])
    image.write_bytes(b"changed")
    with pytest.raises(Review, match="render"):
        run([record])


@pytest.mark.parametrize(
    "fault",
    [
        "order",
        "gap",
        "content_hash",
        "text",
        "unit_id",
        "fingerprint",
        "gate",
        "anchor",
        "stage_b",
    ],
)
def test_missing_or_corrupt_support(fault):
    record, raw = inputs()
    page = json.loads(raw)
    if fault == "order":
        record["units"].reverse()
    elif fault == "gap":
        record["units"][1] = page["units"][2]["unit_id"]
    elif fault == "gate":
        page["gates_passed"] = False
    elif fault in record:
        record[fault] = "changed"
    else:
        page["units"][0][fault] = "changed"
    raw = json.dumps(page).encode()
    if fault != "stage_b":
        record["stage_b"] = digest(raw)
    with pytest.raises(Review):
        verify_units(record, raw)
