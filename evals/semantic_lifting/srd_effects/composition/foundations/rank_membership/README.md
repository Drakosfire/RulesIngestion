# Qualify one observed member by source

[Registration](https://github.com/Drakosfire/DungeonOverMind/pull/877) ·
[Baseline](../rank_casting_sources/README.md) ·
[RulesEngine](https://github.com/Drakosfire/RulesEngine/pull/143) ·
[Catalog](../../../catalog.csv)

A grant table that enumerates spell and class pairs missed legal
class levels and matched levels below the real minimum. The existing
Gold program already contains the local list, ceiling, collection rule,
score axis, total proficiency and capacity. No graph edits, compiler
changes or additional action registrations were necessary.

The new request combines those terms using the same selection predicate
as the menu. Supply ranks, total and membership under rank_lookup.
Membership contains source, option, selected, collected and scores.
The two observations apply to this source, member and revision only.
The host must establish them independently. An absent ability score
holds that choice. On success the worker returns one profile and the
pool structure. A qualified choice never approves a balance, current
turn, slot, override or exceptional grant.

## Measured result

Both runs reproduced the previous permission and menu traces. All
174 prior programs matched. The 339 definitions at 160 class levels
gave 54,240 results. Providing positive observations qualified 12,508.
Removing selection and removing the relevant score each held all
12,508. Omitting collection evidence held all 2,758 book choices.
The seven disputed membership pairs stayed held at every level.

Within the 45 installed actions, all 1,932 eligible coordinates matched
and all 5,268 others were refused. The previous 1,454 matches and 478
gaps are both covered. The excluded set includes all 276 previous
matches outside eligibility. These counts come from comparing every
result with the same menu and checking the number of eligible ranks
for each historical source. They measure membership only.

Druid and Wizard ran first. On the frozen worker the remaining six
sources passed without changes. The 1,064 mixed cases compare one
eligible option at each local rank from 1 through 19 with each other
source filling the remainder to 20, in both orders. These cases check
local selection with aggregate attributes. They do not establish legal
entry, payment or every mixed choice. An unrelated Rust fixture uses
other labels, attributes and outputs. No extra spell execution credit.

## Reproduce

Keep the prior run environment and its worker output. Use RulesIngestion
57dcc93 for that baseline, Buddy 51ad0a34f692 for COHOST, DungeonOverMind
7735aa7f and RulesEngine 0d95ee1 with full history. Preserve the earlier
LRHOST and COT inputs. Run serially into new paths.

```sh
export RMT="$OUT/castingSources93" RMI="$OUT/source-offset-index.csv"
git show 57dcc93:evals/semantic_lifting/srd_effects/catalog.csv > "$RMI"
d=evals/semantic_lifting/srd_effects/composition/foundations/rank_membership
for seed in 17 93
do
  PYTHONHASHSEED=$seed python -m evals.semantic_lifting.srd_effects.composition.foundations.rank_membership.study "$OUT/membership$seed" || exit 1
  cmp "$OUT/membership$seed/summary.json" "$d/summary.json" || exit 1
done
cmp "$OUT/membership17/observed.json" "$OUT/membership93/observed.json"
python -m pytest -q tests/semantic_lifting/test_h4_rank*.py tests/semantic_lifting/test_h4_catalog.py
```

Receipts b8718adfd6ea6831aea31d4b and 718b0d84fa0299cb623c2df9.
All 296 focused tests and 161 Rust tests passed. Next verify the
accepted occurrence and resource boundary in Buddy before live use.
