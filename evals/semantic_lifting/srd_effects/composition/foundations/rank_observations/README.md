# Offer the choices a character can actually make

[Goal](plan.json) · [Receipt](summary.json) · [Growth proof](../rank_growth_worker/README.md)

The previous worker could check a submitted option. Its host needed
to know the identifier first. The same sealed schedules now supply the
identifiers and labels at the local rank through a separate request.
The actor still has to select one. Keep the original occurrence request
unchanged. A missing choice is not permission to take the only one.

## Results

The printed heading owners and first branch ranks determine the expected
domains. The twelve labels come from the single catalog. Only source
keys go into the host. Fighter and Wizard run first, followed by the ten
other sources with the same compiler, worker and host. The entire original
Gold program remains unchanged. All 240 singles matched, with 24 empty
domains and 216 offers accepted by the existing lookup. All 25,080 ordered
pair menus matched the union of local results. We rejected all early
submissions and 48 malformed, mixed or foreign queries. Restart preserved
the answer. Replaying the prior harness reproduced every earlier trace
through the growth comparison.

Every selected singleton here has a shared table position. The old
base-only reader required strictly increasing positions and a class owner.
For a selected branch preserve each distinct anchor at the same position
with the proper owner. A repeat at a later level remains separate. Never
resolve by title. This release has one printed branch per class. It does
not verify competing options, saved selections, acquisition or execution.
No new completed actions.

## Reproduce

Start with the [growth worker environment](../rank_growth_worker/README.md#reproduce)
and use DungeonOverMind cfe0ad13, RulesEngine d7ce837 and the same historic
Buddy host. Retain private files locally. Receipts f008f0b062883e9f7ab96677
and 9ca8af764c06d18fc112ab45. The catalog reproduction checks the exact
prior input separately from any subsequent evidence links.

```bash
git show e57bdc1:evals/semantic_lifting/srd_effects/catalog.csv > "$OUT/observations-index.csv"
export OINDEX="$OUT/observations-index.csv"
d=evals/semantic_lifting/srd_effects/composition/foundations/rank_observations
for seed in 17 93
do
  PYTHONHASHSEED=$seed python "$d/study.py" "$OUT/obw$seed" || exit 1
  cmp "$OUT/obw$seed/summary.json" "$d/summary.json" || exit 1
done
cmp "$OUT/obw17/observed.json" "$OUT/obw93/observed.json"
```
