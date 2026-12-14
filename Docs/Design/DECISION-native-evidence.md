# Native evidence construction

Use the saved Docling JSON as the source of physical occurrences. Keep book, version and export digest together. The printed page map is supplied by the caller and can be unknown. Native text and cell offsets are local to this particular version. A tuple is a lookup with literal evidence. Rule admission requires a separate decision.

## Capability inventory

- Keep Docling reading order, provenance, table dimensions, spans, row sections, caption and footnote links. Index the body once, including nested items. Retain multiple provenance records. Hold unsafe transformed splits.
- Replace the research HTML table parser and row hydrator with native coordinates and indexed tuples. A missing body cell, conflicting extent, unsafe heading or unresolved reference holds the grid. Preserve all available cells for inspection. A sparse header may omit positions when every column still has a printed label.
- Reuse an adjacent table's verified header only for an identical printed signature in the same page and container. A preceding title is structural evidence, never automatic semantic ownership. A printed dash stays a dash.
- Preserve the existing packet adapter for its callers. Keep retired Mark III processing out of this path. The original offline replay remains an evaluation control.

Source-only callers use `extraction.native_source.load(export_path, book, version, printed)`. Supply a mapping from physical page numbers as strings to printed labels. Omit it for unknown labels. No inference, review keys or prior graph required.

## Table candidates outside the native grid

[Paired replay, fixtures, performance and retirement record](../Research/Docling-SRD/CONSOLIDATION.md).

Keep the older fixtures as regression controls. Use the source's repeated header signatures, numbered sibling titles, provenance boxes and attested cell values to expose additional **review candidates**. Require a unique literal split for a fused final pair. Leave unclear rows in the held list. Cross-page carryover is a suggestion between adjacent, matching grids corroborated by the next numbered heading. The proposal preserves its own physical page and the heading's earlier address. These candidates never mutate grid admission or assertions.

Compare with an inventory using `python -m scripts.compare_native_tables INPUTS fixtures.json`. Each page maps to a list of tables with owner, headers and rows. Report direct, candidate, missing and unmatched rows separately. The source-only command does not read this file.
