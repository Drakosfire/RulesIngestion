# Independent account identity from ranked sources

[Registration](https://github.com/Drakosfire/DungeonOverMind/pull/878) ·
[Prior decision](../rank_membership/README.md) ·
[Capacity oracle](../rank_pools/README.md) · [Catalog](../../../catalog.csv)

The 45 installed actions include four paid spells available through an
independent source. The earlier sheet comparison could not fund 64
otherwise eligible occurrences. The existing pool compiler checked the
source identity but returned only the two column names. The same Gold
node already records the resource and its restoration events.

Follow the independent edge, confirm the owning feature, local schedule,
tier and count columns, and lower the resource and full recovery terms.
Bind this port to the exact progression digest. The earlier funding
account corroborates the first local rank. Its legacy tier address is
insufficient to distinguish independent and shared balances. Preserve
historical receipts. Never infer current uses from capacity.

## Evidence

The printed comparison reproduced all 53,769 original capacity checks.
19,525 included an independent source, 17,935 of them alongside a shared
schedule or a held calculation. These include 39,050 full restoration
terms. This counts scheduled terms only. The worker still has to apply
them. Nine destructive evidence mutations failed closed. All 174 prior
action programs retained their digests. A synthetic pair has distinct
owners and different refresh events.

The Bane control covers 20 eligible local ranks. After freezing the
compiler the same account covers Hold Person at 18, Blight at 14 and
Hold Monster at 12. All 64 belong to the same real source. This tests
reuse across actions. It cannot prove transfer to another real resource
or authorize mixed payment. No balance or execution status changed.

## Reproduction

Use the prior replay environment, including GMGRAPH, SRD and RCPROGRAM.
Keep the first membership output as PAT. Use DungeonOverMind 0dc16623
and RulesIngestion 7980416 for the earlier catalog. From RulesIngestion
with BUDDY pointing to Buddy and OUT to a fresh work directory run

```sh
export PAT="$OUT/membership93" PAHOST="$OUT/account-baseline-10486" PAI="$OUT/membership-index.csv"
s=apps/live_control_server/services
mkdir "$PAHOST"
git -C "$BUDDY" archive 8d52b254f219 "$s/attack_bundle" "$s/combat_cast.py" "$s/class_occurrence.py" "$s/paid_slots.py" "$s/funding.py" "$s/attack_worker.py" tests/test_class_occurrences.py | tar -x -C "$PAHOST"
git show 7980416:evals/semantic_lifting/srd_effects/catalog.csv > "$PAI"
for seed in 17 93
do
  PYTHONHASHSEED=$seed python -m evals.semantic_lifting.srd_effects.composition.foundations.rank_accounts.study "$OUT/accounts$seed" || exit 1
  cmp "$OUT/accounts$seed/summary.json" evals/semantic_lifting/srd_effects/composition/foundations/rank_accounts/summary.json || exit 1
done
cmp "$OUT/accounts17/program.json" "$OUT/accounts93/program.json"
python -m pytest -q tests/semantic_lifting/test_h4_rank*.py tests/semantic_lifting/test_h4_catalog.py
```

Receipts 8ad9c49862f17c3bb6ac30cb and e14d2f965c047291ac6bcd4c
matched byte for byte on program and summary. All 304 focused tests
passed. Next compare the sealed worker against the same oracle, then
check receipt ownership, recovery and Undo on the accepted sheet.
