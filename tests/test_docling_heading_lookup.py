from scripts.docling_review_bundles import Page


def test_nearest_prior_match_requires_local_origin_full_path_and_exact_text():
    lines = ["## Same", "## Same", "## Same", "## Same", "## Other", "body"]
    packet = {"pdf_page": 3, "source_text": "\r\n".join(lines)}
    refs = {str(n): {"structural_path": ["A", "Same"], "pdf_pages": [3]} for n in range(1, 7)}
    refs["3"]["structural_path"] = ["B", "Same"]
    refs["4"]["pdf_pages"] = [2]
    page = Page(packet, refs)
    assert page.heading(1, ["A", "Same"]) is None
    assert page.heading(2, ["A", "Same"])["line"] == 1
    assert page.heading(6, ["A", "Same"])["line"] == 2
    assert page.heading(6, ["B", "Same"])["line"] == 3
    assert page.heading(6, ["Same"]) is None
