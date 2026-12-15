from hashlib import sha256
from types import SimpleNamespace

from scripts.docling_review_bundles import build_review_manifest


def packet(page, lines):
    text = "\n".join(line for _, line in lines) + "\n"
    return {"pdf_page": page, "source_text": text, "source_artifact_id": f"fixture:{page}",
            "source_sha256": sha256(text.encode()).hexdigest()}


def ref_map(packets):
    return {str(page): {str(i): {"pdf_pages": [page], "structural_path": scope}
                        for i, (scope, _) in enumerate(lines, 1)}
            for page, lines in packets.items()}


def native(text, locations, label="text", parent="#/body"):
    return SimpleNamespace(text=text, label=label, parent=SimpleNamespace(cref=parent), prov=[
        SimpleNamespace(page_no=page, charspan=(start, stop),
                        bbox=SimpleNamespace(l=left, b=bottom, t=top, coord_origin="BOTTOMLEFT"))
        for page, start, stop, left, bottom, top in locations
    ])


def test_cross_page_action_includes_original_suffix_and_refuses_different_column():
    owner = ["Beast", "Actions"]
    prefix = "Strike. Melee Attack Roll: +5, and the target is"
    suffix = "restrained until the end of its next turn."
    later = "Tail. Melee Attack Roll: +2, reach 5 ft. Hit: 2 damage."
    data = {
        5: [(["Beast"], "## Beast"), (["Beast"], "Large Beast, Unaligned"), (owner, "## Actions"), (owner, prefix)],
        6: [([], suffix), ([], later), (["Next"], "## Next")],
    }
    texts = [
        native("Beast", [(5, 0, 5, 12, 80, 90)], "section_header"),
        native(prefix + " " + suffix, [(5, 0, len(prefix), 12, 10, 20),
                                        (6, len(prefix)+1, len(prefix)+1+len(suffix), 12, 80, 90)]),
        native("5", [(5, 0, 1, 12, 1, 3)], "page_footer"),
        native(later, [(6, 0, len(later), 12, 65, 75)]),
    ]
    packets = [packet(page, lines) for page, lines in data.items()]
    manifest = build_review_manifest(packets, ref_map(data), texts)["pages"]
    bound, = manifest["5"]["review_bundles"]
    assert bound["kind"] == "local_action_label"
    assert (bound["context"][-1]["pdf_page"], bound["context"][-1]["line"]) == (6, 1)
    seam, carry = manifest["6"]["review_bundles"]
    assert seam["owner"] == owner and seam["context"][-1]["pdf_page"] == 5
    assert carry["kind"] == "action_owner_carry"
    texts[-1].prov[0].bbox.l = 200
    only_seam, = build_review_manifest(packets, ref_map(data), texts)["pages"]["6"]["review_bundles"]
    assert only_seam == seam


def test_quantity_span_and_antecedent_include_exact_physical_bytes():
    owner = ["Inventor"]
    prefix = "Equipment: Choose A or B: (A) Rope, 20"
    continuation = "Bolts, Tools; or (B) 50 GP"
    chain = "A ward is triggered on a 20. A creature is immune to this effect. Such a creature moves away."
    data = {3: [(owner, "## Inventor"), (owner, prefix), (owner, continuation), (owner, chain)]}
    texts = [
        native(prefix, [(3, 0, len(prefix), 12, 85, 95)]),
        native(continuation, [(3, 0, len(continuation), 14, 70, 80)]),
        native(chain, [(3, 0, len(chain), 12, 50, 60)]),
    ]
    page = packet(3, data[3])
    bundles = build_review_manifest([page], ref_map(data), texts)["pages"]["3"]["review_bundles"]
    quantity, antecedent = bundles
    assert quantity["kind"] == "quantity_continuation"
    assert quantity["primary"]["line"] == 3
    assert [span["line"] for span in quantity["context"]] == [1, 2]
    data_bytes = page["source_text"].encode()
    proof = antecedent["context"][-1]
    assert antecedent["kind"] == "same_object_antecedent"
    assert data_bytes[proof["start_byte"]:proof["end_byte"]].decode() == (
        "A ward is triggered on a 20. A creature is immune to this effect."
    )


def test_level_heading_requires_printed_class_table_and_all_intervening_pages():
    class_name = "Mage"
    clause = "As a Mage, you gain the following class features when you reach the specified Mage levels. These features are listed in the Mage Features table."
    table = ("<table><tbody><tr><th>Level</th><th>Class Features</th></tr>"
             "<tr><td>2</td><td>Sight</td></tr></tbody></table>")
    data = {1: [(["Mage Class Features"], "## Mage Class Features"), (["Mage Class Features"], clause)],
            2: [(["Mage Features"], "## Mage Features"), (["Mage Features"], table)],
            3: [(["Level 2: Sight"], "## Level 2: Sight"), (["Level 3: Sight"], "## Level 3: Sight")]}
    packets = [packet(p, lines) for p, lines in data.items()]
    rows = build_review_manifest(packets, ref_map(data), [])["pages"]["3"]["review_bundles"]
    heading, = rows
    assert heading["owner"] == [class_name, "Sight"]
    assert heading["primary"]["line"] == 1
    assert {span["pdf_page"] for span in heading["context"]} == {1, 2}
    assert not build_review_manifest([packets[0], packets[2]], ref_map(data), [])["pages"]["3"]["review_bundles"]


def test_table_feature_column_refuses_shifted_header_or_body_spans():
    from scripts.docling_review_bundles import feature_table_layout

    header = [("Level", "th", {}), ("Class Features", "th", {})]
    correct = [("1", "td", {}), ("Sight", "td", {})]
    assert feature_table_layout([header, correct]) == (0, 1, 1)

    merged_header = [("Level", "th", {"colspan": "2"}), ("Class Features", "th", {})]
    shifted = [("2", "td", {}), ("Wrong", "td", {}), ("Right", "td", {})]
    assert feature_table_layout([merged_header, shifted]) is None
    spanning_data = [("1", "td", {}), ("Sight", "td", {"rowspan": "2"})]
    assert feature_table_layout([header, spanning_data, shifted[:2]]) is None
    carried_header = [("Level", "th", {"rowspan": "2"}), ("Class Features", "th", {})]
    assert feature_table_layout([carried_header, correct]) is None


def test_class_bundle_does_not_cross_an_unrecognized_class_boundary():
    clause = "As a Mage, you gain the following class features when you reach the specified Mage levels. These features are listed in the Mage Features table."
    row = "<table><tr><th>Level</th><th>Class Features</th></tr><tr><td>4</td><td>Sight</td></tr></table>"
    for heading in ("# Fighter", "## Fighter", "### Fighter"):
        data = {1: [(["Mage Class Features"], "## Mage Class Features"), (["Mage Class Features"], clause),
                    (["Mage Features"], "## Mage Features"), (["Mage Features"], row)],
                2: [(["Fighter"], heading), (["Level 4: Sight"], "## Level 4: Sight")]}
        manifest = build_review_manifest([packet(p, lines) for p, lines in data.items()], ref_map(data), [])
        assert not manifest["pages"]["2"]["review_bundles"]


def test_prepare_cli_accepts_valid_docling_items_with_omitted_provenance(tmp_path):
    import json
    from pathlib import Path
    from subprocess import run
    import sys

    import pytest

    pytest.importorskip("docling_core")
    from docling_core.types.doc import DocItemLabel, DoclingDocument, Size

    document = DoclingDocument(name="fixture")
    document.add_page(1, Size(width=100, height=100))
    document.add_text(DocItemLabel.TEXT, "Text without provenance")
    saved = document.export_to_dict()
    saved["texts"][0].pop("prov", None)
    source = tmp_path / "docling.json"
    source.write_text(json.dumps(saved))
    pdf = tmp_path / "source.pdf"
    pdf.write_bytes(b"Input used only as an artifact identity in this fixture")
    adapter = Path(__file__).resolve().parents[1] / "scripts" / "prepare_docling_rules.py"
    run([sys.executable, str(adapter), "--docling-json", str(source), "--pdf", str(pdf),
         "--out-dir", str(tmp_path / "output")], check=True)
    assert {p.name for p in (tmp_path / "output").iterdir()} == {
        "packets.json", "citations.json", "physical-citations.json",
    }


def test_native_heading_uses_its_parent_and_physical_span():
    import pytest

    pytest.importorskip("docling_core")
    from docling_core.types.doc import BoundingBox, DoclingDocument, ProvenanceItem
    from scripts.docling_review_bundles import native_text

    document = DoclingDocument(name="fixture")
    box = BoundingBox(l=1, t=90, r=40, b=70)
    span = ProvenanceItem(page_no=2, charspan=(0, 5), bbox=box)
    heading = document.add_heading(text="Title", level=3, prov=span)
    document.add_text(label="text", text="Words", parent=heading, prov=span)
    positions, headings, seams = native_text(document.texts)
    assert headings == {(2, "Title")}
    entry, = positions[2, "Words"]
    assert entry.parent == heading.self_ref
    assert entry.box == box
    assert not seams
