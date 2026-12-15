# Inspect native section candidates

Use this diagnostic from the repository root with Python 3.13 and docling-core 2.109.0. Keep the flat packet export unchanged. No inference, conversion or tokenization is needed. Use the same verified native JSON for both level sets. Confirm the snapshot digest against the run manifest first. Native IDs alone are only unique inside that snapshot.

```python
from docling_core.types.doc import DoclingDocument
from scripts.docling_sections import section_index

doc = DoclingDocument.load_from_json(source_path)
primary = section_index(doc, bookmark_style_levels)
secondary = section_index(doc, style_levels)
review = primary.review(native_ref, secondary, publisher=verified_parent_ids)
item, headings, locations = primary.locate(native_ref, printed=verified_page_labels)
container = item.parent.resolve(doc) if item.parent else None
end = primary.stop_before[headings[-1].self_ref] if headings else None
```

Each optional levels input maps every body section header's self_ref to its positive Docling level. Use the existing heading levels by omitting the mapping on an already levelled document. For saved survey rows (ref, first physical page, level, title), verify each heading's ref, first provenance page and text against the source and reject duplicate keys before constructing the mapping. Do not mutate the indexed document.

- ancestors excludes the item itself. The last ID is the candidate direct parent. An empty path establishes no section.
- stop_before is keyed by heading ID. Its value is the exclusive closing heading in native traversal order, or None for end of document. Group and picture relationships stay on native items.
- locations retains every native provenance span with its own box and character range. The second value is a supplied verified printed label, otherwise None. Look up furniture by physical page to inspect potential labels. Never infer a printed number from the PDF offset.
- Inspect native table data, captions and footnotes on the returned object. A missing link stays missing. A paragraph with two locations proves physical continuity within that item. A heading path across a page break only suggests continued scope.
- verified_parent_ids is optional and maps a child reference to a directly verified publisher heading ID in the same snapshot. Omit ambiguous matches. The review exposes both paths and explicit observations. The direct edge is observed only with a matching witness, inferred from compatible evidence, conflicting on a disputed path, or unresolved without an enclosing heading. A boundary conflict is reported separately.
- Use review.local to inspect the common suffix below a disputed edge. An empty suffix supports no local context. For a list of disputed IDs, inspect each key in primary.ancestors for a conflicting state or boundary_conflict. Do not populate packet scope from any review state. The Goal 4B panel showed identical wrong paths across both settings.
- A disagreement flags changed paths or section ends. Both views can propagate a misclassified field, repeated heading or order error. Treat every path as a candidate, including those absent from the review set. Keep these outside authoritative packet generation.

The interface indexes references and boundaries because the hierarchical chunker supplies heading strings and omits some native objects. No chunk text, PDF layout reconstruction, copied table cells or second document tree is needed.
