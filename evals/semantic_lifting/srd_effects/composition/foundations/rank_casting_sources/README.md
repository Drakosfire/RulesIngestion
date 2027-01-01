# Which class can supply an installed spell action?

[Registration](https://github.com/Drakosfire/DungeonOverMind/pull/875) ·
[Previous worker](../rank_casting_worker/README.md) ·
[Ranked lists](../rank_selections/README.md) ·
[Single catalog](../../../catalog.csv)

**478 eligible class levels across 20 spells lack an ordinary grant.**
The same action can work at one character level and disappear at the
next. For Druid, the added Poison Spray grant covers level one. The
class list permits the cantrip at every level. Ten such class and spell
pairs explain 190 missing levels. Another 20 pairs lack any ordinary
grant and explain the remaining 288 levels. Druid accounts for 219
of the 478. Hold Person accounts for 90 across five classes.

The opposite mismatch matters. Fireball has a Wizard and Sorcerer
grant before either local progression reaches the spell's tier.
A matching grant alone is insufficient. The test does not establish
that a particular sheet can actually spend a slot or cast early.

## Measurement

We froze Buddy, RulesEngine, the compiler and Gold. The full worker
selection trace matched the printed comparison for all 54,240
coordinates including 140 held decisions on seven disputed pairs.
The earlier worker output matched byte for byte, including the base
values. All 174 action programs retained their prior digests.

The narrower population is the 45 rows read by combat_cast.bind
from the pinned attack, save and roll grant bundles. This excludes
other casting paths such as the dedicated Sleep workflow. Start with
Sorcerer and Wizard, then use identical code for six more sources.
Each of 160 class levels supplies a selection menu and verified base
values. Compare each identity to the action body by canonical ID and
check the label. Read original grants directly as Buddy does for one
class. Where absent, ask the actual permission worker against the
installed bundle. Compare that result with the additional and limited
grants. Keep the nine independent grants separate. Mutated ability,
source and total inputs produced 2,370 refusals on the fallback path.

| Ordinary selection | Count |
| --- | ---: |
| Eligible with a grant | 1,454 |
| Eligible without a grant | 478 |
| Above local ceiling | 428 |
| Outside the class list | 4,840 |
| Total | 7,200 |

The 1,932 eligible coordinates cover 116 class and spell pairs. Of
these coordinates 342 also require collection evidence. Across 23
spells, 276 grants match outside eligibility. These are included in
the excluded counts above. See **ordinary class rank counts** in each
of the 45 catalog rows. Numbers there count levels. No status changed.

## Next decision

Use the existing selection result and source offsets to qualify the
ordinary path. Retain separate witnesses for exceptional grants.
First compare a low-level grant that stops too early, a completely
missing class, and a spell admitted by a grant before its local tier.
Use printed prepared evidence and a verified book where required.
A class list does not establish a spell occurrence, payment, an
override, multiclass eligibility or permission to spend. This experiment
measures the grant boundary only. It makes no production changes.

## Reproduction

Retain the previous replay environment and output at RulesIngestion
7e9f2bd. Use DungeonOverMind eec4c2be, RulesEngine 73c340e and an
isolated Buddy checkout at 51ad0a34f692 for COHOST. Preserve LRHOST
for historical worker checks. Use fresh directories and run serially.

```sh
export COHOST="$BUDDY_SOURCE" COT="$OUT/castingWorker93" COI="$OUT/worker-offset-index.csv"
git show 7e9f2bd:evals/semantic_lifting/srd_effects/catalog.csv > "$COI"
d=evals/semantic_lifting/srd_effects/composition/foundations/rank_casting_sources
for seed in 17 93
do
  PYTHONHASHSEED=$seed python -m evals.semantic_lifting.srd_effects.composition.foundations.rank_casting_sources.study "$OUT/castingSources$seed" || exit 1
  cmp "$OUT/castingSources$seed/summary.json" "$d/summary.json" || exit 1
done
cmp "$OUT/castingSources17/observed.json" "$OUT/castingSources93/observed.json"
python -m pytest -q tests/semantic_lifting/test_h4_rank*.py tests/semantic_lifting/test_h4_catalog.py
```

Receipts 1d8d9515a89306c984fbfbbb and 436fc70bbba96ab133ec6fff.
All 295 focused tests passed.
