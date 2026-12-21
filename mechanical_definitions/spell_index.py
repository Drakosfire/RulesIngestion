"""Build a read-only inspection index from the retained assembly and local books."""
from hashlib import sha256
import json
from pathlib import Path
import re
import sys
from mechanical_definitions.spellbook import enrich

ASSEMBLY = "36fedc4b88b67fbdd4ed8223395096f57844f468d2acd08caa545550f2c91d1e"
SRD = "8974902d109d6e63672d7c490bde9ccf052410503d9cfa768237154fbc5e3d87"
PHB = "bb82d30895cd1da116dfb94d6bee210805888516be79b8247a625d16f29621ff"


def pinned(path, expected):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != expected:
        raise ValueError("Unexpected source revision")
    return raw


def key(text):
    return re.sub("[^a-z0-9]", "", text.lower())


def phb_anchors(book):
    # Never ship PHB text. Require BOTH a spell heading and the book's own index.
    index = "".join(key(book[i].get_text()) for i in range(376, 383))
    anchors = {}
    for page in range(239, 343):
        lines = book[page - 2].get_text().splitlines()
        for i, line in enumerate(lines):
            m = re.match(r"(?:Level ([1-9]) ([a-zA-Z]+)|([a-zA-Z]+) [Cc]antrip) ", line)
            if not i or not m:
                continue
            name = lines[i-1].strip().lower().replace("’", "'")
            if not name or key(name)+"spell"+str(page) not in index:
                continue
            token = sha256(name.encode()).hexdigest()
            if token in anchors:
                raise ValueError("Duplicate title")
            anchors[token] = dict(page=page, level=int(m[1] or 0))
    return anchors


def srd_entries(lines, book):
    rows = [(p, *r) for p in range(107, 176) for r in lines[str(p)]]
    # The retained assembly places the components before Arcane Lock's level.
    headings = [(p, title, locator) for i, (p, locator, kind, title) in enumerate(rows)
                if kind == "section_header" and (title == "Arcane Lock" or
                    re.match(r"Level [1-9] |[A-Za-z]+ [Cc]antrip", rows[i+1][3]))]
    remaining = {(p, key(name)): (name, locator) for p, name, locator in headings}
    if len(remaining) != len(headings):
        raise ValueError("Ambiguous heading")
    entries = []
    for page in range(107, 176):
        # Retain source order within each column. Skip the running footer.
        physical = []
        for block in book[page-1].get_text("dict", flags=0)["blocks"]:
            for line in block.get("lines", []):
                x, y, *_ = line["bbox"]
                spans = line["spans"]
                text = "".join(s["text"] for s in spans).strip()
                if y < 741 and text:
                    physical.append((x >= 300, y, x, text, round(max(s["size"] for s in spans), 1)))
        for _, y, x, text, size in sorted(physical):
            anchor = (page, key(text))
            if size == 12 and anchor in remaining:
                name, locator = remaining.pop(anchor)
                entries.append(dict(name=name, page=page, locator=locator, lines=[]))
            elif entries:
                entries[-1]["lines"].append(text)
    if remaining:
        raise ValueError("Unverified heading")
    for entry in entries:
        text = "\n".join(entry.pop("lines"))
        text = text.replace("\u00ad\n", "").replace("\u00ad", "")
        if any(text.count(term) != 1 for term in ("Casting Time:", "Range:", "Duration:")):
            raise ValueError("Check entry boundaries")
        entry["text"] = text
    return entries


def export(root):
    import pymupdf
    assembly = json.loads(pinned(root/"ingestion/3B-full-srd/assembled.json", ASSEMBLY))
    lines = assembly["lines"]
    with pymupdf.open(stream=pinned(root/"SRD_CC_v5.2.1.pdf", SRD), filetype="pdf") as book:
        spells = srd_entries(lines, book)
    with pymupdf.open(stream=pinned(root/"DnD_PHB_5.5.pdf", PHB), filetype="pdf") as book:
        anchors = phb_anchors(book)
        enrich(anchors, book)
    return dict(schema="spell-index.v2", assembly=ASSEMBLY, srd=SRD, phb=PHB,
                attribution=lines["1"][2][2].replace("/ legalcode", "/legalcode"),
                changes="Spell excerpts extracted and reflowed. Check the linked PDF for tables and layout.",
                pdf="https://media.dndbeyond.com/compendium-images/srd/5.2/SRD_CC_v5.2.1.pdf",
                spells=spells, anchors=anchors)


if __name__ == "__main__":
    print(json.dumps(export(Path(sys.argv[1])), ensure_ascii=False, sort_keys=True, separators=(",", ":")))
