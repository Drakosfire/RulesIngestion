# Dated equipment benefit projection

[Registration](https://github.com/Drakosfire/DungeonOverMind/pull/935) ·
[Worker](../rank_item_worker/README.md) ·
[Single catalog](../../../catalog.csv)

### Goal

Project reviewed conditional modifiers in both inventory readers.
Freeze after the cloak and test the three additional grants, all 254
other headings, included bonuses, overlapping sources, stale views and
missing observations. A dated list does not supply use or a fresh basis.

### Findings

[Buddy reader](https://github.com/Drakosfire/DungeonMindBuddy/pull/10572)
uses identical observation tokens only within a particular reader,
actor and position. The same items at the same session yielded identical
outcomes when queried through each reader's own token.

| Synthetic case | Per reader |
| --- | --- |
| Source headings | 258 |
| Supported direct sets | 4 |
| No complete offer | 254 |
| Combinations of two and three | 10 |
| Missing use or missing basis | 28 held |
| Existing bonus included | 14 unchanged |
| Changed position or custody | 28 refused |

The dated and placed readers exercise projection, reference resolution
and active comparisons against the installed worker. Fixtures supply
the manual sheet, inventory and declared use. These checks do not
exercise HTTP, permanent storage or actual attack and save consumption.
The 174 earlier program bodies matched. No status promotion.

A minimal worker bundle had concealed a complete installation dependency.
The first Buddy run failed at startup for 24 tests because binding.json
pinned the former items.json. [Engine #151](https://github.com/Drakosfire/RulesEngine/pull/151)
admits the matching manifest and keeps the earlier release. Both correct
pairs started and both crossed pairs failed. [The revised registration](https://github.com/Drakosfire/DungeonOverMind/pull/937)
pins this complete installation before either comparison. Include the
complete binding manifest when changing any installed program it pins.

### Reproduce

Use [the worker setup](../rank_item_worker/README.md) with the worker
rebuilt at 6a98b279. Set PBENGINE to that full Git revision. Use Buddy
878ac9ab, DungeonOverMind e990d759 and the catalog from 94e1ced1 as PBI.
PBINPUT points to the worker output, PWF to rank_item_worker and FCR to
the matching Buddy tree. Keep the Buddy environment at
`$ZZ/copy-venv` and IVF pointing to the frozen rank_active_items fixture.

```sh
for seed in 17 93
do
  PYTHONHASHSEED=$seed python3 -B -m evals.semantic_lifting.srd_effects.composition.foundations.rank_item_projection.study "$ZZ/itemProjectionA$seed" || exit 1
  cmp "$ZZ/itemProjectionA$seed/summary.json" "$F/rank_item_projection/summary.json" || exit 1
done
```

Receipts 5d46c80ba0f91137ef2a236c and 183940d94f13c978a349c037.
No inference. Each run froze the reader after the cloak. The second
reversed transfer order.
