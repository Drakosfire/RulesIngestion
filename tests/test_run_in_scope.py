from extraction.run_in_scope import bind_run_in_scope
from extraction.schemas import EvidenceUnit


class Page:
    def __init__(self, lines):
        self.lines = lines

    def get_text(self, kind):
        assert kind == "dict"
        return {"blocks": [{"lines": self.lines}]}


def line(text, y, styled=True, x=0):
    return {
        "bbox": (x, y, x + 50, y + 1),
        "spans": [
            {"text": text, "font": "italic" if styled else "roman", "flags": 2 if styled else 0},
            *([{"text": " body", "font": "roman", "flags": 0}] if styled else []),
        ],
    }


def unit(title, index):
    return EvidenceUnit(
        unit_id=f"original-{index}", unit_type="prose", text=f"{title}. body",
        structural_path=[], ordering_key=index, page_fingerprint="page",
        content_hash="content", source_line_start=index, source_line_end=index,
        anomaly_flags=["no_heading_parent"], content_version="test",
    )


def test_continuing_run_in_list_has_independently_citable_source_scope():
    prior = Page([line("Prior section", 1, False), line("Alpha.", 3), line("Beta.", 5)])
    current = Page([line("Gamma.", 1), line("Sigma.", 3), line("Zeta.", 5)])
    units = [unit(title, index) for index, title in enumerate(("Gamma", "Sigma", "Zeta"), 1)]
    context = {1: [("Prior section", "#/texts/1")], 2: [], 3: [("Next section", "#/texts/2")]}
    recovered = bind_run_in_scope(units, 2, [prior, current], context)
    assert [u.structural_path for u in recovered] == [["Prior section"]] * 3
    for before, after in zip(units, recovered, strict=True):
        assert before.text == after.text and before.page_fingerprint == after.page_fingerprint
        assert before.source_line_start == after.source_line_start
        assert before.unit_id != after.unit_id
        assert after.join_metadata["run_in_scope"]["support_pdf_page"] == 1
        assert "no_heading_parent" not in after.anomaly_flags


def test_unordered_or_unprinted_labels_abstain():
    prior = Page([line("Prior section", 1, False), line("Alpha.", 3), line("Beta.", 5)])
    current = Page([line("Sigma.", 1), line("Gamma.", 3), line("Zeta.", 5)])
    units = [unit(title, index) for index, title in enumerate(("Gamma", "Sigma", "Zeta"), 1)]
    context = {1: [("Prior section", "#/texts/1")], 2: [], 3: [("Next section", "#/texts/2")]}
    assert bind_run_in_scope(units, 2, [prior, current], context) is units

    current = Page([line("Gamma.", 1), line("Sigma.", 3), line("Wrong.", 5)])
    assert bind_run_in_scope(units, 2, [prior, current], context) is units


def test_previous_heading_in_different_column_abstains():
    prior = Page([line("Other column", 1, False, x=320), line("Alpha.", 3), line("Beta.", 5)])
    current = Page([line("Gamma.", 1), line("Sigma.", 3), line("Zeta.", 5)])
    units = [unit(title, index) for index, title in enumerate(("Gamma", "Sigma", "Zeta"), 1)]
    context = {1: [("Other column", "#/texts/1")], 2: [], 3: [("Next section", "#/texts/2")]}
    assert bind_run_in_scope(units, 2, [prior, current], context) is units
