"""Read local source slices for an admitted diagnostic. Never export book text."""
import blake3
import pymupdf

from semantic_lifting.clauses import unit_from_lines


def read_entries(book: bytes, edition: str, entries: list[dict]):
    units = {}
    with pymupdf.open(stream=book, filetype="pdf") as pdf:
        for spec in entries:
            printed = spec["page"]
            if printed in units:
                raise ValueError("Expected one entry per page")
            page = pdf[printed - 2]  # Printed p. 2 is physical PDF page 1.
            lines = page.get_text(clip=spec.get("box")).splitlines()
            start, stop = spec.get("lines", (0, len(lines)))
            if not 0 <= start < stop <= len(lines):
                raise ValueError("Invalid page slice")
            pixels = page.get_pixmap(dpi=200, alpha=False).tobytes("png")
            units[printed] = unit_from_lines(lines[start:stop], start,
                                             blake3.blake3(pixels).hexdigest(), edition)
    return units
