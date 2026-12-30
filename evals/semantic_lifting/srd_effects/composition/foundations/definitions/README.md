# SRD definition and evidence boundaries

[Roadmap](../../../../../../Docs/Roadmaps/ROADMAP-SRD-Rules-Ingestion.md) · [Single catalog](../../../catalog.csv) · [Prior control](../binding/README.md) · [Summary](summary.json)

## Decision

Record which printed definitions the existing evidence describes before
assigning mechanical behavior. The population comparison found 1,186
headings and equipment table entries across 20 groups. 488 already have
a catalog identity and 698 gained an unassessed row. This is a count of definitions.
One heading can have multiple variants, benefits and independent costs.

The PDF supplies 330 statblocks in Monsters A–Z and Animals and another
six embedded in spells or items. Check titles against AC labels in the
same physical page column. The earlier creature identifier convention
misses roots such as wolf_364. Matching two concept links instead finds
334 candidates, including four overview records. Reviewing their claims
explains why those four cannot be monsters. A PDF outline alone also
overcounts groups. The split Gray Ooze heading is one title.

All 339 spell titles agree with the prior catalog. Small capitals split
Acid Splash into four spans. The 258 magic item headings include 26
leading-text collisions and three labels needing explicit correspondence.
The reviewed anchors distinguish a definition from tables, effects or
recharge text. A name comparison is a diagnostic on the pinned release.
It never selects an action during play.

The level, proficiency bonus and complete feature cell on 240 class
progression rows agree after normalizing apostrophes and dashes. Check
the remaining columns and each granted consequence separately. The
level-one worker binding stayed identical when compiled against the
reopened enriched graph, apart from the changed graph revision.

Of 1,292 prior evidence rows, 231 had no owner label. We kept 1,051
single matching contexts, reviewed 208 relationships and assigned 33
identities to themselves. This gives 292 distinct evidence owners.
A rule can be filed under a class or statblock without proving a
particular grant, requirement or lifetime. A cross-reference to a creature
does not make a spell part of its statblock. Retain prior owner associations
for provenance. Use evidence_for for this audit only.

## Review and replay

Review source.py for the edition-specific physical witnesses and table
checks, qualify.py for the candidate associations, review.json for
the disambiguations, projection.py for the graph overlay and study.py
for the registered replay. The receipts 4fadf984b3dce05620be5b51 and
7f67825f727f14db32c2f1b2 agree byte for byte on both outputs. The first
strict reverse check rejected the four guidance rows. Keep that failure
if the source set changes again.

Use the SRD 5.2.1 PDF, the [binding](../binding/README.md) projection.gold
and the installed Buddy attack_bundle from b8c9d3d0. Set SRD, RELEASE
and AB to those absolute paths. With M pointing to DungeonOverMind at
a361879a and OUT to a private directory, run from RulesIngestion with
the locked environment and PyMuPDF.

```bash
export PYTHONPATH="$PWD:$M/Research/preflight:${PYTHONPATH:-}"
export DUNGEON_RESEARCH_ROOT="$M" BASELINE="$OUT/base.csv"
git show d54093c:evals/semantic_lifting/srd_effects/catalog.csv > "$BASELINE"
d=evals/semantic_lifting/srd_effects/composition/foundations/definitions
for seed in 17 93
do
  PYTHONHASHSEED=$seed python "$d/study.py" "$OUT/$seed" || exit 1
  cmp "$OUT/$seed/summary.json" "$d/summary.json" || exit 1
done
cmp "$OUT/17/projection.gold" "$OUT/93/projection.gold"
python -m pytest -q tests/semantic_lifting/test_h4_{definitions,catalog}.py
```

To [refresh the catalog](../../linked/README.md#refresh-the-shared-catalog),
export `SRD_DEFINITION_GOLD="$OUT/17/projection.gold"` first. Filter
`source_family` for printed definitions. Follow `definition_owner` from
an evidence row, or `evidence_members` for the inverse child list. A
self-owned record is its own witness and has no self edge. The earlier
owner column remains a record of the original heuristic. The public
test reconstructs the exact prior CSV from all historical cells.

Keep source, compiled graph and raw traces private. This slice neither
executes new mechanics nor promotes any prior status. Open work includes
independent component inventories inside definitions, additional rules
outside these sections, eligible branches and costs, complete H4 replay
and H5 authorization and persistence for every definition. The earlier
twelve actors are a frozen sample only.
