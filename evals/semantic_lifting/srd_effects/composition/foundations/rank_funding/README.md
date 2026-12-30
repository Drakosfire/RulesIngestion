# Funding quantities from progression

[Registration](https://github.com/Drakosfire/DungeonOverMind/pull/740)
uses [the verified class limits](../rank_allowance_worker/README.md).
Keep account ownership, activation authority and effect quantities
separate. A number on the sheet cannot authorize spending.

The existing authorizes edges and their supporting mechanics already
supply all five variable sources. No new overlay was necessary.
The compiler seals the progression program hash inside the payment
program. The host cannot supply a substitute amount. Reuse the existing
route identifiers and first-level terms. A reader that cannot interpret
the additional operands must reject the program.

Second Wind consumes the Fighter account but adds the local Fighter
rank to the roll. Adrenaline Rush uses total proficiency for both the
account and the temporary amount. After these controls, the same
lowering recovered the class limits for Rage and Favored Enemy and the
aggregate limit for Forest Gnome. The latter two grants retain their
other routes separately. The Druidic and two background sources add
no variable non-slot quantity here. Keep slot calendars, player
selections and eligibility independent. Five accounts, two benefit
operands, zero newly admitted actions.

## Verification

All 18 routes across eight authorizations retained their serialized
first-level body. The first comparison failed on direct in-memory
equality with decoded JSON. We compared each canonical serialized
section independently and retained the checks for every account,
choice, predicate and selection. Both runs agreed byte for byte.
Ten damaged joins failed and all 174 previous common programs matched.

For each of 240 single ranks and 25,080 ordered pairs, compare against
printed advancement rows, including both source amounts independently
of the actor's actual species or selected features. These are
counterfactual quantity checks. They say nothing about which grants
coexist legally. Require worker replay before changing spending.
In particular, Tactical Shift introduces a movement decision from
Fighter 5, Rage has unresolved effects and Favored Enemy has separate
spell obligations. A maximum cannot initialize an unknown balance.

## Reproduce

Use [the allowance build](../rank_allowances/README.md#reproduce)
with DungeonOverMind 01940b1c and the same historical Buddy inputs.
Keep source, generated releases and receipts private.

```bash
export RFG="$OUT/allowances93/projection.gold"
export RCPROGRAM="$OUT/allowances93/program.json"
export RFI="$OUT/rank-funding-start.csv"
export AB="$U/apps/live_control_server/services/attack_bundle"
export RCF="$AB/funding.json"
git show 4dbb38c:evals/semantic_lifting/srd_effects/catalog.csv > "$RFI"
d=evals/semantic_lifting/srd_effects/composition/foundations/rank_funding
for seed in 17 93
do
  PYTHONHASHSEED=$seed python -m evals.semantic_lifting.srd_effects.composition.foundations.rank_funding.study "$OUT/rank-funding$seed" || exit 1
  cmp "$d/summary.json" "$OUT/rank-funding$seed/summary.json" || exit 1
done
cmp "$OUT/rank-funding17/funding.json" "$OUT/rank-funding93/funding.json"
```

Receipts 281c76e9e9fa97ee3f7c9ac1 and fe83d6c64751451aa4c740c4.
