"""Project native Markdown into citation-bearing page packets."""
import argparse
import hashlib
import json
from pathlib import Path
import re

from docling_core.types.doc import DoclingDocument
from docling_core.transforms.serializer.html import HTMLTableSerializer
from docling_core.transforms.serializer.markdown import MarkdownDocSerializer, MarkdownParams

from docling_review_bundles import build_review_manifest

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--docling-json", type=Path, required=True)
    parser.add_argument("--pdf", type=Path, required=True)
    parser.add_argument("--out-dir", type=Path, required=True)
    parser.add_argument("--pages", nargs="+", type=int)
    args = parser.parse_args()
    saved = json.loads(args.docling_json.read_text())
    doc = DoclingDocument.model_validate(saved)
    pdf_sha256 = hashlib.sha256(args.pdf.read_bytes()).hexdigest()
    pages = sorted(set(args.pages or doc.pages))
    if not pages or any(page not in doc.pages for page in pages):
        parser.error("Each requested physical page must exist in the Docling document")
    out = args.out_dir
    out.mkdir(parents=True, exist_ok=True)
    packets, citations = [], {}
    for page in pages:
        # Docling assigns a multi-page text item to its first page at serialization.
        # Give each serialized page only its own slice of those items.
        changed = []
        leading = []
        for item in doc.texts:
            if len({p.page_no for p in item.prov}) < 2:
                continue
            slices = [item.text[slice(*p.charspan)] for p in item.prov if p.page_no == page]
            if not slices:
                continue
            if item.prov[0].page_no == page:
                changed.append((item, item.text))
                item.text = " ".join(slices)
            else:
                leading.extend(slices)
        text = MarkdownDocSerializer(
            doc=doc, table_serializer=HTMLTableSerializer(),
            params=MarkdownParams(pages={page}, traverse_pictures=True),
        ).serialize().text
        for item, original in changed:
            item.text = original
        # A leading stat-block section may belong to the final creature on the preceding page.
        stat = re.compile(r"(?s)\b(?:Tiny|Small|Medium|Large|Huge|Gargantuan)\b.{0,100}\bAC \d+.{0,100}\bHP \d+")
        section = r"Traits|Actions|Bonus Actions|Reactions|Legendary Actions"
        carried_heading = None
        if page - 1 in doc.pages and re.match(rf"^## (?:{section})\n", text):
            previous = doc.export_to_markdown(page_no=page - 1, traverse_pictures=True)
            headings = list(re.finditer(rf"(?m)^## (?!({section})$)(.+)$", previous))
            if headings and stat.search(previous[headings[-1].end():]):
                carried_heading = headings[-1][0]
                text = carried_heading + "\n\n" + text
        # Promote an embedded stat-block name when a code block begins with name and statistics.
        text = re.sub(
            r"(?m)^```\n([^\n]+?) ((?:Tiny|Small|Medium|Large|Huge|Gargantuan) [^\n]+?\bAC \d+[^\n]*\bHP \d+[^\n]*)$",
            lambda m: f"## {m[1]}\n\n```\n{m[2]}",
            text,
        )
        if leading:
            text = "\n\n".join(leading) + "\n\n" + text
        # Bind opening continuations to a preceding spell with explicit casting metadata.
        if page - 1 in doc.pages and carried_heading is None and (leading or re.match(r"^[a-z]", text)):
            previous = doc.export_to_markdown(page_no=page - 1, traverse_pictures=True)
            headings = list(re.finditer(r"(?m)^## .+$", previous))
            if (headings and "Casting Time:" in previous[headings[-1].end():]
                    and (leading or not re.search(r"[.!?]$", previous.rstrip()))):
                carried_heading = headings[-1][0]
                text = carried_heading + "\n\n" + text
        text = text.rstrip() + "\n"
        digest = hashlib.sha256(text.encode()).hexdigest()
        packets.append(dict(pdf_page=page, source_text=text, source_sha256=digest,
                            source_artifact_id=f"docling:{pdf_sha256[:12]}:pdf:{page}:{digest[:12]}",
                            source_domain="rules", document_class="rulebook_page",
                            source_uri=f"urn:sha256:{pdf_sha256}#page={page}"))
        refs = {}
        scope = []
        owner = None
        carried_pending = carried_heading is not None
        for number, line in enumerate(text.splitlines(), 1):
            if line.startswith("## "):
                title = line[3:]
                if re.fullmatch(section, title) and owner:
                    scope = [owner, title]
                else:
                    owner = title if not re.fullmatch(section, title) else None
                    scope = [title]
            if line.strip():
                identity = f"native:{page}:{number}:{digest[:12]}"
                physical = page - 1 if carried_pending and line == carried_heading else page
                if physical != page:
                    carried_pending = False
                refs[str(number)] = dict(unit_id=identity, pdf_pages=[physical],
                                         source_unit_ids=[identity], structural_path=scope)
        citations[str(page)] = refs

    manifest = build_review_manifest(packets, citations, saved)
    for name, value in [("packets.json", packets), ("citations.json", citations),
                        ("physical-citations.json", manifest)]:
        (out / name).write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n")


if __name__ == "__main__":
    main()
