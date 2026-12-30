# Training follows the earned level

[Goal](plan.json) · [Registration](https://github.com/Drakosfire/DungeonOverMind/pull/775) · [Engine](https://github.com/Drakosfire/RulesEngine/pull/131) · [Result](summary.json)

The first owner sets the initial skill menu. When a different track
first appears, its [joining terms](../rank_joining_training/README.md)
can add skills or tools. Subsequent levels may upgrade training.
The engine reuses the order and branch occurrences from the
[elective comparison](../rank_mixed_awards/README.md). Every award
keeps its source, earned level and elective witness. Apply grants
before upgrades at the same step. A return never grants entry twice.

## Controls and transfer

Fighter → Rogue → Fighter → Rogue gave one skill, automatic
Thieves’ Tools and two Expertise picks at two. The first new skill
was already eligible. Moving entry to three invalidated old picks.
Fighter → Bard → Fighter → Bard → Bard with Lore gave one instrument
and one skill at two, Expertise at four and branch training at five.
Removing the branch rejected stale choices. A later Ranger skill
could not supply an earlier Rogue upgrade. A separate crew fixture
used a fixed license, course and same-step upgrade with a factor of
three. The reader contains no class or skill identity checks.

After the controls the same reader compared all 240 single levels,
25,080 ordered two-class splits, 132 alternating paths, 1,320 triples
with returns and one repeated elective case. The oracle walks the
order using the printed joining domains, independent upgrade
schedule, original class menus and fixed background. It compares
each final response or the first insufficient prompt. The controls
and alternating paths also compare intermediate menus.

Of 26,775 probes, 26,294 produced full comparisons and 481 had too
few eligible skills under the chosen allocation. An insufficient
prompt supplies no totals. It doesn't establish that every allocation
for that class combination fails. The fixture observed 2,322 fixed
awards during traversal, including prefixes. All 17 negative requests
were refused. An altered program failed startup. The exact older
trace matched, including 26,235 elective triples. All 146 Rust tests
passed. Two runs matched byte for byte. The single catalog adds
29 source and seven local timing annotations only. These tests
establish training comparisons independently of legality, printed
skills, combat effects, armor or weapon proficiency.

## Reproduce

Keep the [joining terms setup](../rank_joining_training/README.md#reproduce)
and [original training host](../rank_grant_worker/README.md).
Use DungeonOverMind f8604834, RulesEngine 3810ebb and the earlier
mixed-history host at Buddy 65c43f3aebac.

```bash
export JHOST="$MYHOST" JTG="$OUT/terms93/projection.gold" JTPROGRAM="$OUT/terms93/program.json"
d=evals/semantic_lifting/srd_effects/composition/foundations/rank_joining_worker
for seed in 17 93
do
  PYTHONHASHSEED=$seed python -m evals.semantic_lifting.srd_effects.composition.foundations.rank_joining_worker.study "$OUT/joinWorker$seed" || exit 1
  cmp "$OUT/joinWorker$seed/summary.json" "$d/summary.json" || exit 1
done
cmp "$OUT/joinWorker17/observed.json" "$OUT/joinWorker93/observed.json"
python -m pytest -q tests/semantic_lifting/test_h4_rank*.py tests/semantic_lifting/test_h4_catalog.py
```

Receipts 16898d21ccb6a029ee54ddf0 and bf9126187db5c79ecc51204a.
