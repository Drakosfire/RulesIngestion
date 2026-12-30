# Independent progression coordinates

[Prior comparison](../graph_composition/README.md) · [Single catalog](../../../catalog.csv) · [Configuration](roles.json)

The [earlier rank control](../../../../../../mechanical_definitions/mixed_rank.md)
proved that a character with two classes can have a proficiency bonus
from one table and spell slots from a different progression. Its caller
specializes one caster paired with two noncasting ranks. Keep that
permission boundary unchanged.

The joined graph already has the source-class progression relationships,
aggregate XP and proficiency rules and the threshold comparison. Both
aggregate rules point at the same table. Neither identifies the output
column by a typed role. The reviewed mapping binds the columns once and
associates the seven witnesses with their roles. Each class is discovered
from the source index and must point to its own verified table.

The SRD adapter compiles these facts to the existing common schema.
The progression port contains an aggregate operator, ordered aggregate
rows and independently keyed local rows. Only the aggregate row supplies
the proficiency value. Local bonuses are checked against their single
class equivalents before removal. Absent cells remain null. A local
feature label describes a coordinate. It cannot activate an ability.

Changing the title, level count or track identities does not require
another lookup algorithm. The small synthetic test uses two opaque
tracks with three ranks and a different threshold and bonus schedule.
It tests the same aggregation policy, not a second game.

This is a compiler contract. Rank eligibility, subclass choice, feature
grants, effective caster level and remaining balances are separate.
The graph flags a rounding question when multiple half progressions
combine. Never use the sum of all levels to resolve that question.

## Replay

[Receipt](summary.json) · [Graph and physical table comparison](study.py)

The two seeds produced identical graphs, programs and receipts. Every
single-class level matched the printed coordinates. For two distinct
classes, 12 × 11 ordered choices and 190 positive splits through total
level twenty give 25,080 inputs. The order distinguishes which class
comes first. It confers no starting proficiencies. All 37 splits within
the prior mixed-rank permission sample matched slots and proficiency.
Removing each of 31 required links prevented construction. The 174
previous programs and the installed binding projection remained intact.

Buddy parsed the generated class and level strings using the class names
from the twelve test characters. The check used the existing parser
directly. It did not create 25,320 accepted sheets. Four malformed or
inconsistent inputs failed. The offline lookup is a test oracle. This
run leaves RulesEngine and Buddy frozen and does not admit new ranks in
live Combat.

Use the [joint environment](../graph_composition/README.md#replay), the
original SRD PDF and DungeonOverMind at 3d60ecb9. Run in RulesIngestion.

```bash
export RG="$OUT/gc17/projection.gold" RI_INDEX="$OUT/rank-index.csv"
git show e702c1a:evals/semantic_lifting/srd_effects/catalog.csv > "$RI_INDEX"
d=evals/semantic_lifting/srd_effects/composition/foundations/rank_axes
for seed in 17 93
do
  PYTHONHASHSEED=$seed python "$d/study.py" "$OUT/ra$seed" || exit 1
  cmp "$OUT/ra$seed/summary.json" "$d/summary.json" || exit 1
done
for f in projection.gold program.json
do
  cmp "$OUT/ra17/$f" "$OUT/ra93/$f" || exit 1
done
python -m pytest -q tests/semantic_lifting/test_{progression,h4_rank_axes}.py
```

Keep the raw files private. Reuse the pinned program in the runtime
comparison. Character qualification must precede broadening permissions.
