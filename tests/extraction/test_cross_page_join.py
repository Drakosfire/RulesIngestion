from __future__ import annotations

from extraction.cross_page_join import run_join_pass
from extraction.schemas import EvidenceUnit


def _unit(
    unit_id: str,
    *,
    text: str,
    page_fp: str,
    ordering_key: int,
    unit_type: str = "prose",
    structural_path: list[str] | None = None,
) -> EvidenceUnit:
    return EvidenceUnit(
        unit_id=unit_id,
        unit_type=unit_type,  # type: ignore[arg-type]
        text=text,
        structural_path=structural_path or ["Section"],
        ordering_key=ordering_key,
        page_fingerprint=page_fp,
        content_hash=f"h-{unit_id}",
        source_line_start=ordering_key,
        source_line_end=ordering_key + 1,
        anomaly_flags=[],
    )


def test_join_pass_preserves_source_unit_ids_for_passthrough_and_merged() -> None:
    # p1 prose joins to p2 prose under same structural path.
    page1 = [_unit("u1", text="Part one", page_fp="fp1", ordering_key=0)]
    page2 = [_unit("u2", text="continues here.", page_fp="fp2", ordering_key=1)]
    joined = run_join_pass([page1, page2])
    assert len(joined) == 1
    merged = joined[0]
    assert merged.unit_id == "u1"
    assert merged.source_unit_ids == ["u1", "u2"]
    assert "cross_page_join" in merged.anomaly_flags


def test_join_pass_preserves_passthrough_source_unit_ids() -> None:
    # No join candidate: structural paths differ, both units pass through.
    page1 = [_unit("u1", text="Alpha", page_fp="fp1", ordering_key=0, structural_path=["A"])]
    page2 = [_unit("u2", text="Beta", page_fp="fp2", ordering_key=1, structural_path=["B"])]
    joined = run_join_pass([page1, page2])
    assert len(joined) == 2
    assert joined[0].source_unit_ids == ["u1"]
    assert joined[1].source_unit_ids == ["u2"]


def test_reviewed_srd_cross_page_boundaries() -> None:
    import json
    from pathlib import Path

    cases = json.loads(Path(__file__).with_name("srd_join_boundaries.json").read_text())
    for case in cases:
        left, right = [EvidenceUnit.from_dict(row) for row in case["units"]]
        joined = run_join_pass([[left], [right]])
        if case["status"] == "join":
            assert len(joined) == 1, case["pages"]
            assert joined[0].source_unit_ids == [left.unit_id, right.unit_id]
            assert joined[0].page_fingerprints == [left.page_fingerprint, right.page_fingerprint]
            assert joined[0].structural_path == ["Shield"]
        else:
            assert [unit.unit_id for unit in joined] == [left.unit_id, right.unit_id], case["pages"]


def test_join_pass_uses_substantive_boundary_and_keeps_image_placeholders() -> None:
    left = _unit("left", text="The target can move", page_fp="fp1", ordering_key=0)
    tail_image = _unit("tail-image", text="<!-- image -->", page_fp="fp1", ordering_key=1)
    head_image = _unit("head-image", text="<!-- image -->", page_fp="fp2", ordering_key=0)
    right = _unit("right", text="up to its Speed.", page_fp="fp2", ordering_key=1)

    merged, *images = run_join_pass([[left, tail_image], [head_image, right]])

    assert merged.text == "The target can move\n\nup to its Speed."
    assert merged.source_unit_ids == ["left", "right"]
    assert merged.page_fingerprints == ["fp1", "fp2"]
    assert [unit.unit_id for unit in images] == ["tail-image", "head-image"]


def test_join_pass_does_not_cross_image_only_page_or_extend_complete_prose() -> None:
    left = _unit("left", text="The target can move.", page_fp="fp1", ordering_key=0)
    image = _unit("image", text="<!-- image -->", page_fp="fp1", ordering_key=1)
    right = _unit("right", text="up to its Speed.", page_fp="fp2", ordering_key=0)

    assert [u.unit_id for u in run_join_pass([[left, image], [right]])] == [
        "left", "image", "right",
    ]
    assert [u.unit_id for u in run_join_pass([[image], [right]])] == ["image", "right"]
