# Which creature actions can reuse existing strikes?

[Registration](https://github.com/Drakosfire/DungeonOverMind/pull/963) ·
[Maintained catalog](../../../catalog.csv) · [Aggregate findings](summary.json)

### Decision

Start with a paid parent action that grants a bounded number of uses of
one existing child attack. There are 48 such candidates. Use the existing
owner, child program digest, range, critical, damage and defense paths.
Keep a distinct target, roll and result per use. The engine must validate
the parent, actor, remaining count and opportunity index on every use.
The existing character attack ledger already checks a parent and index.
It does not grant a creature that entitlement. The deployed creature
service charges each strike individually. Retain it for standalone use.

Use a scalar and a mixed damage child as controls. Verify independent
targets, misses, interruption, prevention of stale and duplicate payment,
reload and Undo. Later permit alternatives and required combinations.
No sequence is credited as executable here.

### What the evidence supports

Reopening Gold and checking every catalog occurrence reproduced 1,336
headings. The 265 service attacks belong to 234 owners. All 265 attempted
owner substitutions failed. The other 164 printed attacks remain held.

| Required strikes | All children referenced and installed | At least one held |
| --- | ---: | ---: |
| Repeated strike | 48 | 14 |
| Free combination | 14 | 13 |
| Required mix | 2 | 13 |
| Total | 64 | 42 |

The remaining 75 of 181 sequences require review. This includes the
bundled action and clauses with replacement, extra actions or calculated
counts. 45 mention replacement. Source labels alone never grant a child.
The first screen missed the word “and” in an explicit free combination
and wrongly treated “A or B” as one name. The final screen requires the
whole clause and leaves the bare alternative unresolved.

Of the 48 repeats, 35 require two uses, 12 require three and one requires
four. Three count and attack pairs, eight explicit option lists and 15
nested count records matched the exact child and quantity. The other
22 have a reference but lack the structured count. Treat all three
authoring shapes as evidence. Do not interpret names at runtime.

Overlapping clues on held hits include 91 condition mentions, 31 grapple
markers, 26 movement markers and 13 saves. The broad qualifier screen
matched 118 lines. None is an unlock count. One otherwise interesting
line uses a bonus followed by “to hit”. Review the source before changing
the earlier notation check. Include headings when auditing form and
recharge. Inspect the [comparison receipt](comparison.json) by physical
location. The bundled record carries two distinct observations.

### Reproduce

Use [the verified roster](../component_roster/README.md) for MVOUT and
[the printed audit](../printed_attacks/README.md) for NSA. Both are private
output directories. Use the earlier environment with RulesIngestion R,
DungeonOverMind M at 390efffd or later, RulesEngine E, Buddy FCR and a
private Projects output directory ZZ. Use a fresh output path per run.

```sh
export F=evals/semantic_lifting/srd_effects/composition/foundations
export MTENGINE=778a8b4d5fc7336b0d5b447e70af5328c65bfdc3
export MVMERGE=4914e0a854f410cd2fc3e7c161ef6bddfb3016a9
export MSI="$ZZ/before-attack-composition.csv"
git show d78f6994:evals/semantic_lifting/srd_effects/catalog.csv > "$MSI"
for seed in 17 93
do
  PYTHONHASHSEED=$seed python3 -B -m evals.semantic_lifting.srd_effects.composition.foundations.attack_composition.study "$ZZ/sequence$seed" || exit 1
  for name in summary.json comparison.json
  do
    cmp "$ZZ/sequence$seed/$name" "$F/attack_composition/$name" || exit 1
  done
done
```

Receipts 532cfd64e416e8a8147e58df and 76ac4fbddcf2724bd05eb6c9
produced identical bytes with reversed traversal. No model or serving
request participates in this comparison. The offline text screen is
specific to the audited source and is never an execution input.
