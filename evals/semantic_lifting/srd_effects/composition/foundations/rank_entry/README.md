# Checking a new track against current tracks

[Coordinate baseline](../rank_runtime/README.md) · [Single catalog](../../../catalog.csv)

A total level cannot resolve eligibility to enter a new class. The
overview has the primary ability text. The prerequisite points to
the overview and has a numeric minimum and scope. Only two individual
entry rules linked directly to the prerequisite. Keep that evidence.
The other ten can use the common rule through the same typed relationships.

The [first comparison](plan.json) stopped on the rule's two PDF anchors.
Both were correct, but neither supplied a verified unit to the reader.
Use [the revised freeze](grounded.json) and keep both locators. The page
24 anchor spans 130 characters inside a longer paragraph. Page 25 is
the continuation. Verify both images, Stage B records, unit identities,
content hashes and offsets before changing either relationship.

Review map

- physical.py restores evidence only. source.py reads independent core
  tables at the physical class headings and checks the printed boundary.
- link.py binds the overview to the class, core traits and attribute
  concepts. The original SRD import uses normalized labels and a suffix
  for source discovery. Those conventions stop at the authoring boundary.
- semantic_lifting/rank_entry.py verifies links and lowers the groups.
  The existing rank policy declares the extension so an older compiler
  fails closed. The new compiler also accepts the original release unchanged.
- study.py first checks a Fighter and Monk subset and then adds each
  of the other tracks to it independently. Compare all compiled groups
  with the printed controls and preserve the 174 earlier program bodies.
  The bit vectors are expected answers for the separate worker replay.

No character is advanced. Never use a present score to infer past
eligibility. Existing tracks, onboarding, level cap, levels per track
and new track qualification remain separate decisions.

## Replay

Start with the [previous worker environment](../rank_runtime/README.md#replay).
Use DungeonOverMind 8559f674, RulesIngestion 0295e32 or later and the
existing Stage B directory containing the page folders. The two pages
are pinned by the [revised gate](grounded.json).

```bash
export STGB="$(dirname "$SRD")/ingestion/SRD-5.2.1-mark3/SRD_CC_v5.2.1"
d=evals/semantic_lifting/srd_effects/composition/foundations/rank_entry
for seed in 17 93
do
  PYTHONHASHSEED=$seed python "$d/study.py" "$OUT/et$seed" || exit 1
  cmp "$OUT/et$seed/summary.json" "$d/summary.json" || exit 1
done
export SRD_ENTRY_GOLD="$OUT/et17/projection.gold"
```

The first gate retained its refusal. The corrected release matched
byte for byte across the two hash seeds, including the reopened graph,
program and [receipt](summary.json). All 12 requirement groups matched
the individual core tables at 12, 13 and 14 across five relevant scores.
Removing or duplicating any entry relationship, losing either source
unit or corrupting typed bindings produced 113 refusals. The earlier
coordinates and all 174 program bodies matched.

Each proposed class has 2,047 nonempty subsets of other classes.
The 24,564 directed cases include 132 ordered pairs. The five relevant
scores give 32 binary boundary assignments, hence 786,048 expected
answers. The order of classes within a held set is immaterial here.
We have not enumerated histories or complete legal characters.

The single catalog marks 12 groups, 12 entry sources, 12 trait tables,
the overview and the prerequisite under related_capability. Both
catalog rebuilds agreed across 5,605 entries. Earlier source references
describe the original release. The new verified units and their PDF
locators travel with the reopened graph. No execution counts changed.
