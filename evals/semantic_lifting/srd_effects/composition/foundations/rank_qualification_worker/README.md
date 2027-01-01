## Recipient decisions through the shared worker

[Registered comparison](https://github.com/Drakosfire/DungeonOverMind/pull/893)
against the [compiled alternatives](../rank_qualification/README.md).

Prove the difference between a positive witness, complete negative
evidence, and an incomplete observation. Carry all matching providers
forward. Evaluate the five controls before the remaining 253 headings.
Reopen Gold, compare the prior programs and existing rank decisions,
and reject mutated bundles. The worker only qualifies the recipient.
It cannot observe that a bond exists or activate item benefits.

### Results

[RulesEngine #146](https://github.com/Drakosfire/RulesEngine/pull/146)
read the same program for all five controls and all 253 remaining
headings. The first execution (819eb1c6c29f404b454c8d94)
passed nine refusal checks. Review added a tenth for positional
arrays in place of named evidence. No policy needed retuning.

Of 789 decision checks, 118 headings omitted the prerequisite
and 119 required an unrestricted bond. Across 21 restricted items,
234 cases matched, 262 were excluded and 56 lacked enough information.
The 42 cases with competing witnesses are included in the 234.
A report of one qualifying fact is sufficient even with incomplete
coverage. A lack of known facts proves nothing until every relevant
set is complete. The controls include all twelve classes as ordinary
memberships and separately as scoped monster tags. An item-only
spell does not supply a feature or trait.

The program preserved all 174 earlier constructions and the directed
payment artifact. Twenty rank thresholds yielded the same decisions
with the new port absent and present. This comparison uses synthetic
actor facts, not a saved equipment history. The host must still supply
a trusted snapshot for the correct instant. No new item can be counted
as executable on the basis of these checks.

### Replay

Follow [the previous setup](../rank_qualification/README.md).
Use DungeonOverMind aeaf6a7a, RulesEngine f2bb1bb and the seven
unchanged attack artifacts in DungeonMindBuddy 79075ab650b3.
The gate checks the digests before executing. Keep build outputs
on Projects. From RulesIngestion run

```sh
export QWD="$OUT/qualification93" QWCI="$OUT/recipient-index.csv"
export QWBASE=07ecfbc8835ffbfb3eb6e0e4fdf5430c659fbe7f
export QWB="$B/apps/live_control_server/services/attack_bundle"
export AQR=evals/semantic_lifting/srd_effects/composition/foundations/rank_qualification
export R="$PWD"
git show ec88930:evals/semantic_lifting/srd_effects/catalog.csv > "$QWCI"
for seed in 17 93
do
  PYTHONHASHSEED=$seed python -B -m evals.semantic_lifting.srd_effects.composition.foundations.rank_qualification_worker.study "$OUT/recipient$seed" || exit 1
  cmp "$OUT/recipient$seed/summary.json" evals/semantic_lifting/srd_effects/composition/foundations/rank_qualification_worker/summary.json || exit 1
done
```

Release receipts 98aac529d407bef962aa77fb and 8be0b37e1d1b4e32a7036003
produced identical [results](summary.json). Replay 92978603a8a7551463fa0f6c
used the saved input catalog after the evidence update and matched.
The worker selects by typed source predicates. The evaluated class
names and item controls live only in the independent comparison.
