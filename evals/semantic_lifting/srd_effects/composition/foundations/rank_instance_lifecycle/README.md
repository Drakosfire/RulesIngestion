## Focus and duration for one active instance

[Registration](https://github.com/Drakosfire/DungeonOverMind/pull/903)
continues the [capacity proof](../rank_instance_worker/README.md).

### Goal

Recover the three distributed ending claims from their original
two-page passage. Derive initiation from rest requirements, observed
contact, single focus and a distinct identification interval. Keep
voluntary release separate from automatic endings. Verify all 258
headings after three controls. Preserve the prior program and reader
inputs and refuse missing, changed or misdirected relationships.

This comparison compiles only. The worker still needs observed
intervals, stable instance IDs and complete ownership facts.
No live activation or new execution credit.

### Findings

The joined unit includes a heading and separator. The page-102 locator
starts with the body instead. Page 103 starts in the middle of the
replacement clause. Verify each fragment and their joined content
against the PDF before switching those four support edges to locators.
Preserve the joined source on the three rule nodes. Ignoring either
fragment can lose part of a mandatory exit.

The same eight role relationships transferred from three controls to
the remaining 255 headings. The prior 140 bindings persist. The other
118 have no general bond requirement in their headings. No inference
from silence. All 174 programs, directed payments, progression,
recipients and capacity terms stayed unchanged. The [summary](summary.json)
records 23 rejection cases. Independent tests change vocabulary,
duration, minimum and separation thresholds.

The first preflight rejected a path pointing to the new compiler
instead of the frozen capacity compiler. Correcting that path left
all registered digests unchanged. Receipts `ac3ee5f9cda9a0e182df2c01`
and `9ab30c1b3febd19275b7e268` matched.

### Worker boundary

Use a trusted observation of rest activity with one actor, item and
interval. Require separate identification, continuous contact and
single focus for initiation. A voluntary release requires focus and
a known absence of the block. A hidden curse cannot be ruled out
by ordinary identification. Do not apply voluntary constraints to
death, lost prerequisites, a different actor establishing the same
bond or continuous separation. Exactly 100 feet does not suffice.
Exactly 24 hours strictly beyond the threshold does. The host owns
distance observations, gaps and interval identity.

### Replay

Use the [previous setup](../rank_instance_worker/README.md) with
DungeonOverMind a5646344, RulesEngine ac44360, and the same pinned SRD.
Keep LWD, R, F, E, QWD, QWB, ATCTRL and SRD. From RulesIngestion run

```sh
export LTI="$OUT/lifecycle-instance-index.csv"
git show fee441b:evals/semantic_lifting/srd_effects/catalog.csv > "$LTI"
for seed in 17 93
do
  PYTHONHASHSEED=$seed python -B -m evals.semantic_lifting.srd_effects.composition.foundations.rank_instance_lifecycle.study "$OUT/bondTerms$seed" || exit 1
  cmp "$OUT/bondTerms$seed/summary.json" "$F/rank_instance_lifecycle/summary.json" || exit 1
done
python -m pytest -q tests/semantic_lifting/test_h4_rank*.py tests/semantic_lifting/test_h4_catalog.py
```
