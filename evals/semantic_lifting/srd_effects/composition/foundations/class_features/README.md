# Level headings and progression occurrences

[Single catalog](../../../catalog.csv) · [Advancement controls](../advancement/README.md) · [Measured result](summary.json)

All 240 class ranks were checked. The source has 174 class headings and
58 subclass headings with explicit levels. All 232 have supporting Gold
evidence. The 258 mentions in the class tables break down as follows.

- 174 first appearances of a class heading.
- 49 subsequent mentions of an earlier heading. Preserve the full label,
  position and rank. A new use and a new selection require different rules.
- 35 later subclass placeholders. The 12 initial subclass decisions can
  also introduce multiple headings. A branch is conditional on selection.

The 380 rank-tagged records include multiple supporting clauses per
heading. Another 33 untagged rule records share physical evidence within
the boundaries. They are evidence only. 403 records matched through
existing cited units, including two Barbarian clauses that cite both
the original and improved feature. The explicit rank disambiguates them.
[Ten reviewed joins](review.json) cover land tables, forms, spellcasting
and two Patient Defense alternatives. They require matching owner, rank
and local citation. No new rules were extracted.

## Failure modes

A first pass sorted by raw vertical position. An italic name can sit two
or three points above the rest of its line. A fixed correction of two
points still missed four headings. Grouping spans on the same physical
baseline recovered all four. Restricting links to rules avoids treating
the Wizard or Wisdom concept as a class feature because it appears in a
spellcasting paragraph.

Keep occurrence and entitlement separate. Two same-named improvements
at different levels have different anchors. Repeated ability improvements
can refer to one earlier anchor. A level heading can contain mutually
exclusive alternatives. None of these joins authorizes a choice or
activates a benefit. All qualified data stays on the same Gold nodes
and edges. The offline source reader is never part of execution.

## Reproduce

Follow the [table replay](../advancement/README.md) with the pinned SRD.
Keep the private OUT and Python environment. Set M to DungeonOverMind
at 3b8ea508 and run from RulesIngestion.

```bash
export PYTHONPATH="$PWD:$M/Research/preflight:${PYTHONPATH:-}"
export DUNGEON_RESEARCH_ROOT="$M" CG="$OUT/lv17/projection.gold" CI_FILE="$OUT/ranked.csv"
git show efb0713:evals/semantic_lifting/srd_effects/catalog.csv > "$CI_FILE"
d=evals/semantic_lifting/srd_effects/composition/foundations/class_features
for seed in 17 93
do
  PYTHONHASHSEED=$seed python "$d/study.py" "$OUT/feature$seed" || exit 1
  cmp "$OUT/feature$seed/summary.json" "$d/summary.json" || exit 1
done
cmp "$OUT/feature17/projection.gold" "$OUT/feature93/projection.gold"
python -m pytest -q tests/semantic_lifting/test_h4_{class_features,advancement,components,definitions,catalog}.py
```

Filter the single catalog by `feature_owner` for the character class or
specific subclass. Group by `feature_anchor` for unique printed headings.
`feature_ranks` records table mentions. The same feature can change at
other levels through its body text. No extra use is presumed. The
[shared renderer](../../linked/README.md#refresh-the-shared-catalog)
consumes the pinned graph after the table controls.

Both runs reproduced the same projection and measurements. No runtime,
character sheet or action admission changed.
