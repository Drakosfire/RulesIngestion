"""Connect explicit source spans for review without changing serialized page text."""

from bisect import bisect_left
from collections import Counter, defaultdict
from dataclasses import dataclass
from hashlib import sha256
import json
import re
from xml.etree import ElementTree as ET


MARKDOWN_HEADING = re.compile(r"^ {0,3}#{1,6} +")
SECTIONS = {"Traits", "Actions", "Bonus Actions", "Reactions", "Legendary Actions"}
CREATURE = re.compile(
    r"^(?:Tiny|Small|Medium|Large|Huge|Gargantuan)(?: or (?:Smaller|Larger|Tiny|Small|Medium|Large|Huge|Gargantuan))? "
    r".+?, (?:Unaligned|Any Alignment|(?:(?:Lawful|Neutral|Chaotic) )?(?:Good|Neutral|Evil))\b"
)
ACTION = re.compile(r"(?P<name>[A-Z][\w +'’()/–-]{1,73})\. (?=[^.]{0,45}(?:Attack Roll|Saving Throw):)")
ACTION_START = re.compile(r"^[A-Z][\w ’'()/+-]{1,73}\.(?: |$)")
ATTACK_MECHANICS = re.compile(r"\b(?:Attack Roll:|Saving Throw:|Recharge )")
SENTENCE = re.compile(r"\S.*?(?:[.!?](?=\s|$)|$)")
ANTECEDENT = re.compile(r"Such (?:a|an) ([A-Za-z]+)\b", re.I)
EARLIER_REFERENCE = re.compile(r"\b(?:this|that|the same) (?:effect|benefit|rule)\b", re.I)
CLASS_RULE = re.compile(
    r"As a (\w+), you gain the following class features when you reach the specified \1 levels\. "
    r"These features are listed in the \1 Features table\."
)
LEVEL_HEADING = re.compile(r"## Level (\d+): (.+)")
ROW = re.compile(r"<tr(?:\s[^>]*)?>.*?</tr>", re.I)
EQUIPMENT = re.compile(r"^(?:\*\*)?Equipment(?::\*\*|:) +Choose\b.*(?:, |\([A-Z]\) )\d+$")
ITEM_START = re.compile(r"[A-Za-z][A-Za-z'’ -]{0,59}(?=,|\s*;|\s*\(|$)")


class Page:
    def __init__(self, packet, refs):
        self.number = packet["pdf_page"]
        self.refs = refs
        self.lines = packet["source_text"].splitlines(keepends=True)
        self.offsets = [0]
        self._headings = defaultdict(list)
        for number, text in enumerate(self.lines, 1):
            self.offsets.append(self.offsets[-1] + len(text.encode()))
            if text.startswith("## "):
                path = self.scope(number)
                if path and text.rstrip("\r\n") == f"## {path[-1]}":
                    self._headings[tuple(path)].append(number)

    def visible(self):
        return [(i, line) for i, raw in enumerate(self.lines, 1)
                if (line := raw.rstrip("\r\n")) and line.strip() not in {"", "<!-- image -->", "```"}]

    def scope(self, line):
        reference = self.refs.get(str(line), {})
        return reference["structural_path"] if reference.get("pdf_pages") == [self.number] else None

    def heading(self, line, path):
        matches = self._headings.get(tuple(path), ())
        end = bisect_left(matches, line)
        return self.span(matches[end - 1], "physical_owner_heading") if end else None

    def span(self, line, role, columns=None):
        if self.scope(line) is None:
            raise ValueError(f"Span does not belong to physical page {self.number}, line {line}")
        text = self.lines[line - 1].rstrip("\r\n")
        left, right = columns or (0, len(text))
        start = self.offsets[line - 1] + len(text[:left].encode())
        raw = text[left:right].encode()
        return dict(pdf_page=self.number, line=line, role=role, start_byte=start,
                    end_byte=start + len(raw), sha256=sha256(raw).hexdigest())


@dataclass(frozen=True)
class NativeText:
    sequence: int
    parent: str
    box: dict


def native_text(doc):
    positions = defaultdict(list)
    headings = set()
    seams = []
    positions_by_page = Counter()
    for obj in doc["texts"]:
        label, spans, text = obj["label"], obj["prov"], obj["text"]
        parent = (obj.get("parent") or {}).get("$ref")
        if label in {"page_header", "page_footer"}:
            continue
        for span in spans:
            page, (left, right) = span["page_no"], span["charspan"]
            positions_by_page[page] += 1
            if label == "text" and parent:
                positions[page, text[left:right]].append(
                    NativeText(positions_by_page[page], parent, span["bbox"])
                )
            if label == "section_header" and left == 0 and right == len(text):
                headings.add((page, text))
        if label == "text" and parent and len(spans) == 2:
            a, b = spans
            first, last = a["charspan"], b["charspan"]
            if (b["page_no"] == a["page_no"] + 1 and first[0] == 0
                    and 0 < first[1] <= last[0] < last[1] == len(text)
                    and not text[first[1]:last[0]].strip()):
                seams.append((a["page_no"], text[:first[1]], text[last[0]:]))
    return positions, headings, seams


def adjacent(before, after):
    a, b = before.box, after.box
    return (after.sequence == before.sequence + 1 and after.parent == before.parent
            and a["coord_origin"] == b["coord_origin"] == "BOTTOMLEFT"
            and abs(a["l"] - b["l"]) <= 12 and 0 <= a["b"] - b["t"] <= 24)


def bundle(kind, owner, primary, context):
    selectors = {span_key(span): span for span in context if span_key(span) != span_key(primary)}
    identity = sha256(json.dumps([kind, owner, span_key(primary)]).encode()).hexdigest()[:20]
    return dict(id=identity, kind=kind, owner=owner, primary=primary, context=list(selectors.values()))


def span_key(span):
    return span["pdf_page"], span["start_byte"], span["end_byte"], span["sha256"]


def continuation_bundles(pages, positions, seams):
    for number, before, after in seams:
        previous, page = pages.get(number), pages.get(number + 1)
        if previous is None or page is None:
            continue
        earlier, later = previous.visible(), page.visible()
        if not earlier or not later or earlier[-1][1] != before:
            continue
        first = earlier[-1][0]
        owner = previous.scope(first)
        if not owner:
            continue
        leading, text = later[0]
        if page.scope(leading) is None:
            copied = page.refs.get(str(leading), {})
            path = copied.get("structural_path", [])
            if not (copied.get("pdf_pages") == [number] and path and owner[:len(path)] == path
                    and text == f"## {path[-1]}"):
                continue
            later = later[1:]
        if not later or later[0][1] != after:
            continue
        second = later[0][0]
        if (page.scope(second) not in ([], owner)
                or before.endswith((".", "!", "?", ":")) or not after or not after[0].islower()):
            continue
        owners = [previous.heading(first, owner[:end]) for end in range(1, len(owner) + 1)]
        if any(heading is None for heading in owners):
            continue
        prefix = previous.span(first, "native_paragraph_prefix")
        suffix = page.span(second, "native_paragraph_suffix")
        yield bundle("paragraph_seam", owner, suffix, [*owners, prefix])
        if len(owner) != 2 or owner[-1] not in SECTIONS:
            continue
        for (a, left), (b, right) in zip(later, later[1:]):
            if (page.scope(b) != [] or not ACTION_START.match(right) or not ATTACK_MECHANICS.search(right)
                    or any(line.strip() for line in page.lines[a:b-1])):
                break
            old, new = positions[page.number, left], positions[page.number, right]
            if len(old) != 1 or len(new) != 1 or not adjacent(old[0], new[0]):
                break
            yield bundle("action_owner_carry", owner, page.span(b, "carried_action"),
                         [*owners, prefix, suffix])


def feature_table_layout(cells):
    """Allow normal and two-line headers, refusing layouts that shift feature cells."""
    headers = [(i, values.index("Class Features")) for i, row in enumerate(cells[:2])
               if (values := [value for value, _, _ in row]) and values[0] == "Level"
               and values.count("Class Features") == 1]
    if len(headers) != 1:
        return None
    header, column = headers[0]
    if any(attrs.get("colspan", "1") != "1" for _, _, attrs in cells[header][:column+1]):
        return None
    first_data = next((i for i, row in enumerate(cells)
                       if row and row[0][1] == "td" and row[0][0].isdecimal()), None)
    if first_data is None or first_data <= header:
        return None
    for i, row in enumerate(cells[:first_data]):
        for _, _, attrs in row:
            rowspan = attrs.get("rowspan", "1")
            if not rowspan.isdecimal() or not 1 <= int(rowspan) <= first_data-i:
                return None
            if i < header and rowspan != "1":
                return None
    width = len(cells[first_data])
    levels = set()
    for row in cells[first_data:]:
        if (len(row) != width or len(row) <= column or not row[0][0].isdecimal()
                or any(tag != "td" or attrs.get("colspan", "1") != "1" or attrs.get("rowspan", "1") != "1"
                       for _, tag, attrs in row)):
            return None
        level = int(row[0][0])
        if level in levels:
            return None
        levels.add(level)
    return header, column, first_data


def exact_grants(pages):
    """Index named class feature columns and rows, leaving unsupported tables alone."""
    available = defaultdict(list)
    anchors = {}
    for number, page in pages.items():
        for n, line in page.visible():
            if (declared := CLASS_RULE.fullmatch(line)) and page.scope(n) == [f"{declared[1]} Class Features"]:
                anchors.setdefault(declared[1], []).append(page.span(n, "class_level_governing_text"))
            if not line.startswith("<table") or "Class Features" not in line:
                continue
            owner = page.scope(n)
            if not owner or len(owner) != 1 or not owner[0].endswith(" Features"):
                continue
            parts = list(ROW.finditer(line))
            try:
                cells = [[(" ".join("".join(cell.itertext()).split()), cell.tag, cell.attrib)
                          for cell in ET.fromstring(row[0])] for row in parts]
            except ET.ParseError:
                continue
            layout = feature_table_layout(cells)
            if layout is None:
                continue
            header, column, first_data = layout
            owner_proof = page.heading(n, owner)
            if owner_proof is None:
                continue
            for position in range(first_data, len(cells)):
                row = cells[position]
                level = int(row[0][0])
                for feature in row[column][0].split(", "):
                    if feature:
                        available[owner[0].removesuffix(" Features"), level, feature].append(
                            (number, [owner_proof, page.span(n, "printed_feature_column", parts[header].span()),
                                      page.span(n, "printed_feature_level_row", parts[position].span())])
                        )
    return available, anchors


def same_class_region(pages, clause, name, end_page, end_line):
    # A new heading unrelated to the verified table closes this class region.
    allowed = {f"## {name} Features", f"## {name} Class Features"}
    first = clause["pdf_page"]
    for page in range(first, end_page+1):
        if page not in pages:
            return False
        for line, text in pages[page].visible():
            if ((first, clause["line"]) < (page, line) < (end_page, end_line)
                    and MARKDOWN_HEADING.match(text) and text not in allowed
                    and not LEVEL_HEADING.fullmatch(text)):
                return False
    return True


def local_bundles(page, positions, native_headings, tails, class_rows, class_clauses, page_numbers):
    rows = page.visible()
    creatures = set()
    for index, (n, line) in enumerate(rows):
        scope = page.scope(n)
        if scope is None:
            continue
        owner = scope[0] if scope else None
        prior_n, prior_line = rows[index-1] if index else (0, "")
        head = page.heading(n, [owner]) if owner else None
        if (owner and prior_line == f"## {owner}" and page.scope(prior_n) == [owner]
                and (page.number, owner) in native_headings and CREATURE.match(line)):
            creatures.add(owner)
            if CREATURE.fullmatch(line) and positions[page.number, line]:
                yield bundle("creature_classification", scope, page.span(n, "printed_creature_classification"),
                             [page.span(prior_n, "physical_owner_heading")])
        if owner in creatures and head and (action := ACTION.match(line)):
            tail = tails.get((page.number, n))
            kind = "local_action_label" if tail or line.endswith((".", "?", "!")) else "local_action_context_unresolved"
            yield bundle(kind, [*scope, action["name"]], page.span(n, "printed_action_with_label"),
                         [head, tail] if tail else [head])
        if head and positions[page.number, line]:
            pieces = list(SENTENCE.finditer(line))
            for before, after in zip(pieces, pieces[1:]):
                cue = ANTECEDENT.match(after[0])
                if not cue or not re.search(rf"\b{re.escape(cue[1])}(?:s|es)?\b", before[0], re.I):
                    continue
                full = EARLIER_REFERENCE.search(before[0])
                premise = page.span(n, "native_antecedent_prefix" if full else "native_antecedent_sentence",
                                    (0, before.end()) if full else before.span())
                yield bundle("same_object_antecedent", scope,
                             page.span(n, "dependent_qualifier_sentence", after.span()), [head, premise])
        if head and EQUIPMENT.match(line) and index + 1 < len(rows):
            follow_n, next_line = rows[index+1]
            before, after = positions[page.number, line], positions[page.number, next_line]
            if (scope == page.scope(follow_n) and ITEM_START.match(next_line) and len(before) == len(after) == 1
                    and adjacent(before[0], after[0]) and not any(x.strip() for x in page.lines[n:follow_n-1])):
                yield bundle("quantity_continuation", scope, page.span(follow_n, "quantity_unit_continuation"),
                             [head, page.span(n, "quantity_with_option_context")])
        if match := LEVEL_HEADING.fullmatch(line):
            level, feature = int(match[1]), match[2]
            prior = [(span["pdf_page"], span["line"], name, span)
                     for name, spans in class_clauses.items() for span in spans
                     if (span["pdf_page"], span["line"]) < (page.number, n)]
            if not prior:
                continue
            class_page, _, name, clause = max(prior)
            if page.number - class_page > 7 or not same_class_region(page_numbers, clause, name, page.number, n):
                continue
            candidates = [(p, proofs) for p, proofs in class_rows[name, level, feature]
                          if class_page-1 <= p <= page.number]
            if len(candidates) == 1:
                yield bundle("class_feature_heading", [name, feature], page.span(n, "printed_level_requirement"),
                             [clause, *candidates[0][1]])


def build_review_manifest(packets, citations, doc):
    pages = {packet["pdf_page"]: Page(packet, citations[str(packet["pdf_page"])]) for packet in packets}
    positions, headings, seams = native_text(doc)
    carried = list(continuation_bundles(pages, positions, seams))
    tails = {(p["pdf_page"], p["line"]): entry["primary"] for entry in carried if entry["kind"] == "paragraph_seam"
             for p in entry["context"] if p["role"] == "native_paragraph_prefix"}
    class_rows, class_clauses = exact_grants(pages)
    by_page = defaultdict(dict)
    for entry in [*carried, *(bundle for page in pages.values()
                              for bundle in local_bundles(page, positions, headings, tails, class_rows, class_clauses, pages))]:
        by_page[entry["primary"]["pdf_page"]][entry["id"]] = entry

    entries = {}
    for packet in packets:
        page = packet["pdf_page"]
        refs = {number: dict(ref) for number, ref in citations[str(page)].items()}
        for number, ref in refs.items():
            if ref["pdf_pages"] == [page] or len(ref["pdf_pages"]) != 1:
                continue
            origin_page = ref["pdf_pages"][0]
            path = ref["structural_path"]
            previous = pages.get(origin_page)
            if previous is not None and path:
                origin = previous.heading(len(previous.lines)+1, path)
                if origin:
                    ref["owner_origin"] = {"pdf_page": origin_page, "line": origin["line"]}
        entries[str(page)] = dict(source_artifact_id=packet["source_artifact_id"],
                                  source_sha256=packet["source_sha256"], lines=refs,
                                  review_bundles=list(by_page[page].values()))
    return dict(schema="buddy_rules_physical_citations_v1", pages=entries)
