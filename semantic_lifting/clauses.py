"""Bounded, English clause proposals. No access to a scenario or answer key."""
from dataclasses import dataclass
import json
import re
from typing import Literal

import blake3

from extraction.schemas import EvidenceUnit, SurfaceAST, SurfaceASTNode
from extraction.stage_b import run_stage_b
from semantic_lifting.occupancy import SemanticCandidate


def unit_from_lines(lines: list[str], start: int, fingerprint: str, version: str) -> EvidenceUnit:
    """As in the occupancy pilot, supply explicit heading and paragraph boundaries."""
    heading, *body = lines
    paragraph = SurfaceASTNode(node_type="paragraph", level=0, text="\n".join(body),
                               source_line_start=start + 1, source_line_end=start + len(lines))
    section = SurfaceASTNode(node_type="heading", level=4, text=heading.strip(),
                             source_line_start=start, source_line_end=start + 1, children=[paragraph])
    root = SurfaceASTNode(node_type="root", level=0, text="", children=[section])
    raw = json.dumps(root.to_dict(), sort_keys=True, ensure_ascii=False).encode()
    ast = SurfaceAST(page_fingerprint=fingerprint, content_hash=blake3.blake3(raw).hexdigest(),
                     root=root, node_count=3, table_count=0)
    unit, = run_stage_b(ast, content_version=version).units
    if unit.unit_type != "prose" or unit.anomaly_flags:
        raise ValueError("Review evidence boundaries")
    return unit


Relation = Literal["requires", "failed-save", "breaks", "loss-ends", "instances", "duration"]
Role = Literal["holder", "creator", "target"]


@dataclass(frozen=True)
class Claim:
    page: int
    subject: str
    relation: Relation
    value: str
    role: Role
    qualifier: str
    unit_id: str
    span: tuple[int, int]

    def key(self):
        return self.page, self.subject, self.relation, self.value, self.role, self.qualifier

    def candidate(self, unit: EvidenceUnit) -> SemanticCandidate:
        if self not in propose(self.page, unit):
            raise ValueError("Claim or citation drift")
        return SemanticCandidate.from_proposal(dict(
            kind="definition" if self.relation in ("duration", "instances") else "consequence",
            subject=self.subject, predicate=self.relation, value=self.value,
            evidence_unit_ids=[self.unit_id]), evidence_ids={unit.unit_id}, origin="clause-grammar")


def normalized(unit: EvidenceUnit) -> str:
    return " ".join(re.sub(r"\xad\s*", "", unit.text).replace("’", "'").split())


def propose(page: int, unit: EvidenceUnit) -> list[Claim]:
    """Return observations, never automatic admissions. Offsets address normalized text."""
    text = normalized(unit)
    heading = unit.structural_path[-1]
    out = []

    def emit(match, subject, relation, value, role, qualifier=""):
        out.append(Claim(page, subject, relation, value, role, qualifier, unit.unit_id, match.span()))

    term = r"([A-Z][a-z]+)"
    if m := re.search(r"Duration: " + term + r", (up to \d+ \w+)\b", text):
        emit(m, heading, "requires", m[1], "creator", m[2])
    if m := re.search(r"must succeed on a " + term + r" saving throw or have the " + term
                      + r" condition until the end of its next turn, at which point it must repeat the save\.", text):
        if "automatically succeed on saves against this spell" in text:
            emit(m, heading, "failed-save", m[2], "target",
                 f"{m[1]} / end of next turn / repeat / automatic successes")
    if m := re.search(r"If the effect's creator loses " + term + r", the effect ends\.", text):
        if heading == m[1]:
            emit(m, heading, "loss-ends", "maintained effect", "creator")
    if m := re.search(r"Your " + term + r" ends if you have the " + term + r" condition or you die\.", text):
        if heading == m[1]:
            emit(m, m[2], "breaks", m[1], "holder")
    if heading.endswith(" [Condition]"):
        if m := re.search(r"Your " + term + r" is broken\.", text):
            emit(m, heading.removesuffix(" [Condition]"), "breaks", m[1], "holder")
    if m := re.search(r"A condition lasts either for a duration specified by the effect that imposed "
                      r"the condition or until the condition is countered", text):
        emit(m, "condition", "duration", "imposing effect", "holder", "specified or countered")
    if m := re.search(r"each instance of the condition has its own duration, [^.]+\. [^.]+\. The "
                      + term + r" condition is an exception", text):
        emit(m, "condition", "instances", "separate", "holder", f"{m[1]} exception")
    return out


def compare(claims: list[Claim], expected: list[list]) -> dict:
    from collections import Counter
    observed, reference = Counter(c.key() for c in claims), Counter(map(tuple, expected))
    return dict(matched=sum((observed & reference).values()),
                missing=sorted((reference - observed).elements()),
                extra=sorted((observed - reference).elements()))
