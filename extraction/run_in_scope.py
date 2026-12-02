"""Recover scope for a headingless page that continues an ordered run-in list."""

from dataclasses import replace
from itertools import takewhile
import re
import unicodedata

from extraction.schemas import EvidenceUnit
from extraction.unit_identity import compute_evidence_unit_id

_RUN_IN = re.compile(r"[\w’'-]+(?: [\w’'-]+){0,6}\.")


def _key(text):
    return "".join(c for c in unicodedata.normalize("NFKC", text).casefold() if c.isalnum())


def document_heading_context(texts):
    """Keep heading references and page presence from the saved export."""
    pages = {}
    for item in texts:
        for span in item["prov"]:
            headings = pages.setdefault(span["page_no"], [])
            if item["label"] == "section_header":
                headings.append((item["text"], item["self_ref"]))
    return pages


def _lines(page):
    return [line for block in page.get_text("dict")["blocks"] for line in block.get("lines", [])]


def _line_text(line):
    return "".join(span["text"] for span in line["spans"])


def _labels(lines):
    labels = []
    for line in lines:
        spans = line["spans"]
        if not spans or not spans[0]["flags"] & (2 | 16):
            continue
        font = spans[0]["font"]
        leading = list(takewhile(lambda span: span["font"] == font, spans))
        label = "".join(span["text"] for span in leading).strip()
        if len(leading) < len(spans) and _RUN_IN.fullmatch(label):
            labels.append((_key(label), font))
    return labels


def _strictly_ordered(values):
    return all(a < b for a, b in zip(values, values[1:]))


def bind_run_in_scope(units: list[EvidenceUnit], page: int, pdf, context) -> list[EvidenceUnit]:
    """Assign only section scope and preserve each unit's physical page evidence."""
    if (not units or any(unit.structural_path or unit.unit_type != "prose" for unit in units)
            or context.get(page) != [] or not context.get(page - 1) or not context.get(page + 1)):
        return units
    heading, heading_ref = context[page - 1][-1]
    previous_lines = _lines(pdf[page - 2])
    headings = [line for line in previous_lines if _key(_line_text(line)) == _key(heading)]
    if len(headings) != 1:
        return units
    heading_x, _, _, heading_bottom = headings[0]["bbox"]
    previous = _labels(
        line for line in previous_lines
        if line["bbox"][1] > heading_bottom and abs(line["bbox"][0] - heading_x) <= 32
    )
    current_lines = _lines(pdf[page - 1])
    current = _labels(current_lines)
    titles = [_key(unit.text.partition(".")[0]) for unit in units]
    styled = [title for title, _ in current]
    native = [_key(_line_text(line)) for line in current_lines]
    if (len(previous) < 2 or len(current) < 3
            or len({font for _, font in previous + current}) != 1
            or not _strictly_ordered([title for title, _ in previous] + titles)
            or not _strictly_ordered(styled)
            or not set(styled) <= set(titles)
            or len(styled) * 5 < len(titles) * 4
            or any(not title or sum(line.startswith(title) for line in native) != 1 for title in titles)):
        return units
    return [
        replace(
            unit,
            structural_path=[heading],
            unit_id=compute_evidence_unit_id(
                text=unit.text, structural_path=[heading], page_fingerprint=unit.page_fingerprint,
                source_line_start=unit.source_line_start, source_line_end=unit.source_line_end,
                unit_type=unit.unit_type,
            ),
            anomaly_flags=[flag for flag in unit.anomaly_flags if flag != "no_heading_parent"],
            join_metadata={
                **(unit.join_metadata or {}),
                "run_in_scope": {
                    "support_pdf_page": page - 1, "heading_ref": heading_ref,
                    "original_unit_id": unit.unit_id,
                },
            },
        )
        for unit in units
    ]
