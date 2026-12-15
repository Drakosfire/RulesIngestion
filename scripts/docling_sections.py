"""Inspect candidate heading intervals without rendering, moving nodes or assigning owners.

Pass a levelled DoclingDocument or a complete mapping of body heading IDs to
levels for that snapshot. Keep the document unchanged while its index is in use.
"""

from collections.abc import Mapping
from dataclasses import dataclass, field
from typing import Literal

from docling_core.types.doc import ContentLayer, DoclingDocument, RefItem, SectionHeaderItem, TitleItem


@dataclass(frozen=True)
class PathReview:
    """A path diagnostic, never an authorization to inherit a rule."""

    state: Literal["observed", "inferred", "conflicting", "unresolved"]
    local: tuple[str, ...]
    candidate: tuple[str, ...]
    alternate: tuple[str, ...]
    observations: tuple[tuple[str, str], ...]
    boundary_conflict: bool


@dataclass(frozen=True)
class SectionIndex:
    document: DoclingDocument = field(repr=False)
    # Each path excludes the item itself. Empty means no enclosing body heading.
    ancestors: dict[str, tuple[str, ...]]
    # First heading outside each section, or None at end of document.
    stop_before: dict[str, str | None]
    # Observed furniture references by physical page, never assumed printed numbers.
    furniture: dict[int, tuple[str, ...]]

    def locate(self, ref: str, *, printed: Mapping[int, str] | None = None):
        """Return native item, candidate headings and (physical span, verified label) pairs."""
        def resolve(key):
            return RefItem(cref=key).resolve(self.document)

        path = self.ancestors[ref]
        item = resolve(ref)
        labels = printed or {}
        return (
            item,
            tuple(resolve(key) for key in path),
            tuple((span, labels.get(span.page_no)) for span in getattr(item, "prov", ())),
        )

    def review(
        self, ref: str, other: "SectionIndex", *, publisher: Mapping[str, str] | None = None
    ) -> PathReview:
        """Report the direct edge and retain the suffix below a disputed ancestor.

        Publisher maps child ID to explicitly verified parent ID. An observed
        direct edge cannot certify inferred ancestors or the closing boundary.
        """
        if other.document is not self.document:
            raise ValueError("Compare levels on the same native document")
        path, alternate = self.ancestors[ref], other.ancestors[ref]
        common = 0
        for left, right in zip(reversed(path), reversed(alternate)):
            if left != right:
                break
            common += 1

        observed = []
        publisher = publisher or {}
        conflict = path != alternate
        for i, child in enumerate((*path, ref)):
            if child not in publisher:
                continue
            parent = publisher[child]
            if parent not in self.stop_before or parent == child:
                raise ValueError("Expected a distinct publisher heading from the same document")
            observed.append((parent, child))
            if i == 0 or path[i - 1] != parent:
                conflict = True
                common = min(common, len(path) - i)

        local = path[len(path) - common:]
        if conflict:
            state = "conflicting"
        elif not path:
            state = "unresolved"
        elif ref in publisher:
            state = "observed"
        else:
            state = "inferred"
        return PathReview(
            state, local, path, alternate, tuple(observed),
            self.stop_before.get(ref) != other.stop_before.get(ref),
        )


def section_index(doc: DoclingDocument, levels: Mapping[str, int] | None = None) -> SectionIndex:
    """Index native references and exclusive ends, including items omitted by text chunking."""
    ancestors = {}
    stop_before = {}
    furniture = {}
    active = []
    used = set()
    for item, _ in doc.iterate_items(
        with_groups=True, traverse_pictures=True, included_content_layers=set(ContentLayer)
    ):
        ref = item.self_ref
        if ref in ancestors:
            raise ValueError(f"Repeated native reference {ref}")
        if item.content_layer != ContentLayer.BODY:
            ancestors[ref] = ()
            if item.content_layer == ContentLayer.FURNITURE:
                for span in getattr(item, "prov", ()):
                    furniture.setdefault(span.page_no, []).append(ref)
            continue
        level = None
        if isinstance(item, TitleItem):
            level = 0
        elif isinstance(item, SectionHeaderItem):
            level = item.level if levels is None else levels.get(ref)
            if type(level) is not int or not 1 <= level <= 100:
                raise ValueError(f"Missing or invalid level for {ref}")
            used.add(ref)
        if level is not None:
            while active and active[-1][0] >= level:
                _, closed = active.pop()
                stop_before[closed] = ref
        ancestors[ref] = tuple(key for _, key in active)
        if level is not None:
            active.append((level, ref))
            stop_before[ref] = None
    if levels is not None and levels.keys() - used:
        raise ValueError("Unexpected headings outside the body heading set")
    return SectionIndex(doc, ancestors, stop_before, {k: tuple(v) for k, v in furniture.items()})
