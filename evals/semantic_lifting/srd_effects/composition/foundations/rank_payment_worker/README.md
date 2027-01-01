# Mixed spell payment replay

[Worker change](https://github.com/Drakosfire/RulesEngine/pull/145) and
[registered comparison](https://github.com/Drakosfire/DungeonOverMind/pull/883).

The selected source establishes the spell, minimum tier and casting statistics.
The worker checks local selection and collection first. It then intersects the
installed action's supported tiers with reachable accounts from the Gold
relationships. Two tier-one options with different owners are two choices.
A larger pool cannot put an unprepared spell onto the source's menu.

Across all 25,080 ordered two-class splits and 45 installed spells we verified
1,504,800 observations. Of the 353,716 locally qualified observations, 75,240
were free, 277,638 had a supported payment and 838 lacked a usable schedule.
We reproduced the compiled alternatives for all 30 affected actions, including
22,888 observations with a choice of accounts and 12,708 with equal tiers.
Bane and the other 29 actions used identical worker logic. No action gained
completion credit. The test supplied legal selections and collection evidence.
It did not observe a remaining balance or debit a sheet.

An unavailable payment program refuses the new query. An altered program or
a missing account dependency fails installation. Removing preparation or
collection evidence also refused the corresponding options. The earlier replay
matched exactly and the 174 previous graph programs still compiled unchanged.
The next boundary is carrying the exact payment address through selection,
commit, retry, rest and Undo in Buddy. Never aggregate the remaining balances
or let same-tier options overwrite each other.

## Reproduce

Use the [payment compiler setup](../rank_payments/README.md), including
its frozen host extracts and both outputs. Keep the original RulesEngine
revision in git history for the baseline reader. For this replay point E at
RulesEngine 07ecfbc8835ffbfb3eb6e0e4fdf5430c659fbe7f and use DungeonOverMind
df3d0354. Run from RulesIngestion with a fresh pair of output directories.

```sh
export XPWT="$OUT/payments93" XPWI="$OUT/payment-index.csv"
export XPE=c9bcc62251f63ecfaff27bd19e18f47e5b746dc6
git show 2f36c02:evals/semantic_lifting/srd_effects/catalog.csv > "$XPWI"
for seed in 17 93
do
  PYTHONHASHSEED=$seed python -B -m evals.semantic_lifting.srd_effects.composition.foundations.rank_payment_worker.study "$OUT/paymentWorker$seed" || exit 1
  cmp "$OUT/paymentWorker$seed/summary.json" evals/semantic_lifting/srd_effects/composition/foundations/rank_payment_worker/summary.json || exit 1
done
cmp "$OUT/paymentWorker17/observed.json" "$OUT/paymentWorker93/observed.json"
python -m pytest -q tests/semantic_lifting/test_h4_rank*.py tests/semantic_lifting/test_h4_catalog.py
```

Receipts f5d6ad7eb78547715907f95a and 3b8c1497a0b49291468b142f.
Both runs produced identical observations and summaries. All 40 required
metrics rejected zero substitutions.
