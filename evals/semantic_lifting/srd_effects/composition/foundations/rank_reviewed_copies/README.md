## Reviewed copies through both inventory readers

[Registration](https://github.com/Drakosfire/DungeonOverMind/pull/914) ·
[Cited references](../rank_item_references/README.md)

### Goal

Check that the deployed review code preserves the same individual across
Players, Combat placement and a change of custody. Replay Amulet of Health,
Staff of Healing and Bag of Holding before the remaining 255 sources.
Compare the worker against independent recipient expectations across
all twelve classes. Require unknown when the sheet cannot decide.
Hold all benefit claims and do not write to a World.

### Result

[Buddy #10528](https://github.com/Drakosfire/DungeonMindBuddy/pull/10528)
replaced the previous hypothetical declaration with an explicit
observation. The probe calls the actual record and projection functions
on in-memory World assertions. Both readers preserved the same token
on all 258 handoffs after a fresh review. They distinguished 516
individuals despite paired identical names. All 3,354 negative checks
passed. The first fixture incorrectly looked for current sheet lines
in a historical view. Query the latest inventory for that negative
control and use the historical view to check temporal custody.

| Observations from twelve single-class profiles | Responses |
| --- | ---: |
| No requirement in heading | 1,416 |
| Required without additional prerequisites | 1,428 |
| Positive class witness | 40 |
| Insufficient evidence | 212 |

The 40 positive pairs come from 13 of 21 restricted definitions.
Staff of Healing matched three classes. Lack of a match cannot establish
a complete negative. Seven items need an independent spell source
and one needs species or another active bond. These profiles use
the host rank reader with synthetic level-one labels. They do not
constitute twelve saved or accepted sheets. Each profile is paired
with each reviewed token as an independent worker input. The worker
verified rank and source identity. Active items were deliberately
incomplete, so capacity remained unknown on every required definition.
No authority to start a bond, grant an action or infer a benefit follows.

Two processes reversed the order of the 255 transfer inputs. The reader
and worker results agreed and the same 174 previous programs survived.
Only the evidence on the 258 corresponding catalog rows changed.
No statuses changed. Carry the prerequisite decision separately from
custody, current equipment, time and active benefits into Buddy.

### Replay

Follow [the inventory comparison](../rank_inventory_identity/README.md)
for the Gold projection, worker bundle and engine checkout. Use
DungeonOverMind c186b466 and Buddy a0746d8fba0c. Set FCR to this
clean Buddy checkout. From Buddy run uv sync --locked with
UV_PROJECT_ENVIRONMENT="$OUT/copy-venv". From RulesIngestion run

```sh
export ZZ="$OUT" IHI="$OUT/reviewed-index.csv" AQR="$F/rank_qualification"
export IHB=a0746d8fba0ccd2cf6eacce9a131469e8771bcaf
git show ee49681:evals/semantic_lifting/srd_effects/catalog.csv > "$IHI"
for seed in 17 93
do
  PYTHONHASHSEED=$seed python -B -m evals.semantic_lifting.srd_effects.composition.foundations.rank_reviewed_copies.study "$OUT/reviewed$seed" || exit 1
  cmp "$OUT/reviewed$seed/summary.json" "$F/rank_reviewed_copies/summary.json" || exit 1
done
```

Receipts `dc672099522a18c478532119` and `05be97259175d5b0d9e40fcc`
match the [summary](summary.json). No database, live writes, inference
or extra catalog are required.
