# Ranked resource recovery in the installed worker

[Registration](https://github.com/Drakosfire/DungeonOverMind/pull/879) ·
[Compiler](../rank_accounts/README.md) ·
[Reader](https://github.com/Drakosfire/RulesEngine/pull/144) ·
[Catalog](../../../catalog.csv)

A paid action needs three separate proofs. The actor has this action
from this source. Its tier can use the offered resource. The actor has
a current balance that can be debited. This experiment covers the
first two with synthetic membership observations. It also tests which
events restore the account. It never changes a character.

## Findings

Both runs reproduced the same account trace over 53,769 configurations
and the same earlier 54,240 menu decisions and 174 programs.
19,525 configurations contained an independent account. 17,935 also
had a shared schedule or hold. The worker returned full capacity after
39,050 witnessed rest events and no restoration on 19,525 unrelated
events. Eight malformed, unavailable or tampered requests failed closed.

Bane qualified at 20 local ranks. With the reader fixed, Hold Person
qualified at 18, Blight at 14 and Hold Monster at 12. Each paid row had
to support the actual tier. These are 64 single-class cases from one
resource. Coexistence testing does not authorize mixed spending.
No additional complete action or graph-only unlock is claimed.

The first negative fixture sent the total twice and failed in Python.
Construct one request with an overridden total so the worker sees the
invalid value. The next run reproduced 63 missing grants. Bane already
had a level-one grant but no verified payment source. Counting missing
grants understated the affected population. Check every eligible paid
occurrence against its own account even if the menu already offers it.

## Reproduction

Use the [compiler environment](../rank_accounts/README.md), including
the frozen Buddy archive, membership output and earlier catalog. Use
DungeonOverMind a639537f and set E to RulesEngine c9bcc622. Follow
[the prior worker setup](../rank_membership/README.md) for COHOST,
the isolated worker build and the pinned inputs. In RulesIngestion run

```sh
export PAPROGRAM="$OUT/accounts93/program.json"
for seed in 17 93
do
  PYTHONHASHSEED=$seed python -m evals.semantic_lifting.srd_effects.composition.foundations.rank_account_worker.study "$OUT/accountWorker$seed" || exit 1
  cmp "$OUT/accountWorker$seed/summary.json" evals/semantic_lifting/srd_effects/composition/foundations/rank_account_worker/summary.json || exit 1
done
python -m pytest -q tests/semantic_lifting/test_h4_rank*.py tests/semantic_lifting/test_h4_catalog.py
```

Receipts 9636332e37410756d9da152b and 4f3212f171b7fca0dc4390a6
matched. Keep the old tier receipts intact. Buddy still needs to
isolate the current balance and prove recovery, retry and Undo.
