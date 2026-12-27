"""Local fixed-layout replay, never a decision in a live World."""

import subprocess
import sys
import os

sys.path.append(os.environ["BU"])
import re
from datetime import datetime, timezone
from semantic_lifting.reviewed import digest, require
from apps.live_control_server.services.character_evidence import (
    ReviewedRegion,
    Region,
    Source,
    VisualReview,
    extract_evidence,
)
from apps.live_control_server.services.character_review import History, Original, accept
from apps.live_control_server.services.character_structure import interpret
from apps.live_control_server.services.character_weapons import project


def read(path, key):
    pdf = path.read_bytes()
    pages = (
        subprocess.check_output(["pdftotext", "-layout", "-", "-"], input=pdf)
        .decode()
        .rstrip("\n\f")
        .split("\f")
    )
    src = Source(
        managed_world="offline",
        native_world="offline",
        pc=key,
        revision=1,
        sha256=digest(pdf),
    )
    regions = tuple(
        ReviewedRegion(
            page=i,
            path=("Layout",),
            text=text,
            locator=Region(rectangle=(0.0, 0.0, 1.0, 1.0)),
        )
        for i, text in enumerate(pages, 1)
    )
    extraction = extract_evidence(
        pdf, src, review=VisualReview(source=src, regions=regions)
    )
    require(not extraction.unresolved, "page evidence")
    draft = Original.from_draft(interpret(extraction))
    history, reading = accept(
        History(original=draft),
        author="fixture",
        when=datetime(2026, 12, 1, tzinfo=timezone.utc),
        expected=None,
        base=draft.base,
        changes=(),
    )
    result = project(history, src, reading.interpretation.version)
    extra = [
        int(m[1])
        for page in pages
        for m in re.finditer(r"reach for it is (\d+) ft. greater than normal", page)
        if "melee attack on your turn" in page
    ]
    require(len(extra) <= 1, "ambiguous reach")
    result["own_melee_bonus"] = sum(extra)
    return result
