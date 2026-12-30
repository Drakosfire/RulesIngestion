# Printed creature components in SRD 5.2.1

[Single catalog](../../../catalog.csv) · [Source boundaries](../definitions/README.md) · [Aggregate receipt](summary.json)

## What this establishes

Of the 336 independently located blocks, 335 have named action or trait
lines. Giant Fly in the figurine entry has none. Count the printed labels
by section and physical occurrence, including repeats.

| Section | Labels |
| --- | ---: |
| Traits | 333 |
| Actions | 817 |
| Bonus actions | 80 |
| Reactions | 24 |
| Legendary actions | 82 |
| Total | 1,336 |

The 817 here is a coincidence. The prior catalog's 817 evidence records
combined several kinds of content. There were 1,332 distinct Gold records
supporting the 1,336 labels. 524 of those records had no previous index
entry. 1,330 labels have individual anchors. Three Draconic Spirit actions
and three Mummy Lord legendary options have only two bundled records.
Preserve all six occurrences. The former needs separate attack, breath and
sequence relationships. The latter needs independent option, prerequisite,
reuse and cost relationships to the shared pool.

These numbers measure headings and supporting evidence only. An individual
anchor can omit a continuation, refer to a spell, depend on a form or require
other clauses. No execution, H5 admission or new behavior was tested here.

## Why the first comparison failed

The first pass checked incoming references and direct rules against
normalized claim prefixes. 894 labels had one candidate, with two collisions
even among those. Short names can start longer titles. Some creature links
are outbound only. Others pass through a legendary pool. The graph uses
both page locators and hashed evidence. Some labels wrap. The final check
uses ordered page columns, validates AC and section boundaries, joins both
citation forms and checks token boundaries. This edition-specific evidence
audit uses identifier fragments as clues. No runtime loader reads them.

[Review](review.json) records the 43 physical decisions that needed
disambiguation. Each must still be a candidate linked to the right creature
and page. Only the two listed bundles may share a record. On page 331,
Incubus Form belongs to Succubus. Its Incubus target is a different
statblock. The earlier context test picked the transformation target.
The new projection records the prior owner, repairs the evidence edge and
requires agreement with the printed component owner.

2,570 of the 2,573 prior index identities occur among the 5,602 graph
nodes. Preserve the three other controls. Another 3,032 nodes were outside
the index, including the 524 previously unindexed component records.
Graph nodes include references, guidance and fragments. Their count cannot
serve as the number of playable definitions.

## Reproduce

Replay [definition coverage](../definitions/README.md) first. Set M to
DungeonOverMind at 9c39f021, SRD to the pinned book and OUT to that
replay directory. Use the same Python environment and a new private
directory for each run. From RulesIngestion run

```bash
export PYTHONPATH="$PWD:$M/Research/preflight:${PYTHONPATH:-}"
export DUNGEON_RESEARCH_ROOT="$M" DG="$OUT/17/projection.gold" IDX="$OUT/defs.csv"
git show 4a9be13:evals/semantic_lifting/srd_effects/catalog.csv > "$IDX"
d=evals/semantic_lifting/srd_effects/composition/foundations/components
for seed in 17 93
do
  PYTHONHASHSEED=$seed python "$d/study.py" "$OUT/cc$seed" || exit 1
  cmp "$OUT/cc$seed/summary.json" "$d/summary.json" || exit 1
done
cmp "$OUT/cc17/projection.gold" "$OUT/cc93/projection.gold"
python -m pytest -q tests/semantic_lifting/test_h4_{components,definitions,catalog}.py
```

For the [shared renderer](../../linked/README.md#refresh-the-shared-catalog)
set `SRD_COMPONENT_GOLD="$OUT/cc17/projection.gold"` and export it
alongside the preceding definitions projection. To verify both stages
after [locator recovery](../source_locators/README.md), run from the repository root

```bash
export OUT
python - <<'PY'
from pathlib import Path
from os import environ
from evals.semantic_lifting.srd_effects.composition.reconcile import catalog as c
out = Path(environ["OUT"])
rows = c.read(out / "base.csv", "id")
c.definitions(rows, out / "17/projection.gold")
c.components(rows, out / "cc17/projection.gold")
c.advancement(rows)
c.features(rows, out / "feature17/projection.gold")
c.locators(rows, out / "sl17/projection.gold")
assert c.encode(c.rank_axes(c.graph_composition(c.action_host(c.equipment_host(c.host_coverage(rows)))))).encode() == c.CATALOG.read_bytes()
PY
```

Filter by `component_owner` across all kinds. The 1,332 records
include 710 historical evidence rows, 98 action options and 524
new rows. Use `printed_components` for section and location.
`related_records` exposes graph predicates and targets, while
`concept_refs` lists mentions. Resolve qualifiers in Gold before use.
`locator_refs` keeps 14 page locators separate from node identities.
17 abstract concepts have graph references only. 99 newly indexed
records carry links to the earlier shared proof. None receives a new
execution verdict. The three prior entries outside this projection
remain visible with an empty `graph_record`.

Both replays produced identical bytes. The graph and source stay private.
RulesEngine, compiler behavior and Buddy are unchanged.
