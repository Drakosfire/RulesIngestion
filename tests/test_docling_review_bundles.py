from hashlib import sha256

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
    return {"text": text, "label": label, "parent": {"$ref": parent}, "prov": [
        {"page_no": page, "charspan": [start, stop],
         "bbox": {"l": left, "b": bottom, "t": top, "coord_origin": "BOTTOMLEFT"}}
        for page, start, stop, left, bottom, top in locations
    ]}


def test_cross_page_action_includes_original_suffix_and_refuses_different_column():
    owner = ["Beast", "Actions"]
    prefix = "Strike. Melee Attack Roll: +5, and the target is"
    suffix = "restrained until the end of its next turn."
    later = "Tail. Melee Attack Roll: +2, reach 5 ft. Hit: 2 damage."
    data = {
        5: [(["Beast"], "## Beast"), (["Beast"], "Large Beast, Unaligned"), (owner, "## Actions"), (owner, prefix)],
        6: [([], suffix), ([], later), (["Next"], "## Next")],
    }
    doc = {"texts": [
        native("Beast", [(5, 0, 5, 12, 80, 90)], "section_header"),
        native(prefix + " " + suffix, [(5, 0, len(prefix), 12, 10, 20),
                                        (6, len(prefix)+1, len(prefix)+1+len(suffix), 12, 80, 90)]),
        native("5", [(5, 0, 1, 12, 1, 3)], "page_footer"),
        native(later, [(6, 0, len(later), 12, 65, 75)]),
    ]}
    packets = [packet(page, lines) for page, lines in data.items()]
    manifest = build_review_manifest(packets, ref_map(data), doc)["pages"]
    bound, = manifest["5"]["review_bundles"]
    assert bound["kind"] == "local_action_label"
    assert (bound["context"][-1]["pdf_page"], bound["context"][-1]["line"]) == (6, 1)
    seam, carry = manifest["6"]["review_bundles"]
    assert seam["owner"] == owner and seam["context"][-1]["pdf_page"] == 5
    assert carry["kind"] == "action_owner_carry"
    doc["texts"][-1]["prov"][0]["bbox"]["l"] = 200
    only_seam, = build_review_manifest(packets, ref_map(data), doc)["pages"]["6"]["review_bundles"]
    assert only_seam == seam


def test_quantity_span_and_antecedent_include_exact_physical_bytes():
    owner = ["Inventor"]
    prefix = "Equipment: Choose A or B: (A) Rope, 20"
    continuation = "Bolts, Tools; or (B) 50 GP"
    chain = "A ward is triggered on a 20. A creature is immune to this effect. Such a creature moves away."
    data = {3: [(owner, "## Inventor"), (owner, prefix), (owner, continuation), (owner, chain)]}
    doc = {"texts": [
        native(prefix, [(3, 0, len(prefix), 12, 85, 95)]),
        native(continuation, [(3, 0, len(continuation), 14, 70, 80)]),
        native(chain, [(3, 0, len(chain), 12, 50, 60)]),
    ]}
    page = packet(3, data[3])
    bundles = build_review_manifest([page], ref_map(data), doc)["pages"]["3"]["review_bundles"]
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
    rows = build_review_manifest(packets, ref_map(data), {"texts": []})["pages"]["3"]["review_bundles"]
    heading, = rows
    assert heading["owner"] == [class_name, "Sight"]
    assert heading["primary"]["line"] == 1
    assert {span["pdf_page"] for span in heading["context"]} == {1, 2}
    assert not build_review_manifest([packets[0], packets[2]], ref_map(data), {"texts": []})["pages"]["3"]["review_bundles"]
