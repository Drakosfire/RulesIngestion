## Reviewed item references

[Registration](https://github.com/Drakosfire/DungeonOverMind/pull/909) ·
[Inventory comparison](../rank_inventory_identity/README.md)

### Goal

Build a cited choice of source definition from each verified heading.
Use the Gold title and physical page, matched to the exact recipient
and lifecycle evidence. Keep action permissions, possession, recipient
qualification and activation independent. Verify Amulet of Health, Staff
of Healing and Bag of Holding, freeze the projection, then compare the
remaining 255 sources with the single catalog. Reject stale evidence,
conflicting identity and missing authority. Supply the immutable result
to the shared Players and Combat inventory reader.

### Result

All 258 verified headings supplied a title, a physical PDF page and a
distinct evidence key. The 140 requirements include 21 restricted
recipients. The other 118 headings make no attunement claim. The two
replays preserved 174 programs and rejected 258 altered titles each.
The exporter uses the existing compiled contracts and source witnesses.
The catalog independently checked each locator and the requirement
population. It did not supply any runtime labels or mechanics.

Keep the reference out of the action binding list. A source choice
does not prove who carries a copy or whether a recipient qualifies.
Store the source key and evidence together. If the definition changes,
retain the observation and require review before reusing it. The
installed binding gap recorded by the prior comparison remains open
until host verification. No execution status changed.

### Replay

Start from the [inventory environment](../rank_inventory_identity/README.md)
with DungeonOverMind b07b4ab3. Restore the exported Gold projection
and frozen lifecycle bundle. Run from RulesIngestion.

```sh
export ISI="$OUT/reference-index.csv" IHF="$F/rank_inventory_identity"
git show 647fcdb:evals/semantic_lifting/srd_effects/catalog.csv > "$ISI"
for seed in 17 93
do
  PYTHONHASHSEED=$seed python -B -m evals.semantic_lifting.srd_effects.composition.foundations.rank_item_references.study "$OUT/reference$seed" || exit 1
  cmp "$OUT/reference$seed/summary.json" "$F/rank_item_references/summary.json" || exit 1
done
cmp "$OUT/reference17/item_references.json" "$OUT/reference93/item_references.json"
```

Receipts `c9913286ffe24ef777a8fcee` and `477b7a79d823295a432f46c0`
match the [summary](summary.json). The immutable output is the input to
Buddy's reference picker. It is generated, never hand maintained.
