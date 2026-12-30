# Local, shared and independent slot capacity

[Registration](plan.json) · [Compiler receipt](summary.json) · [Single catalog](../../../catalog.csv)

The graph already gave us five full and two half contributions, the
switch at two Spellcasting classes, a combined table and a separate
uniform-tier resource. The compiler lacked links from each capacity
source to its local schedule. Join on the witnessed class definition.
Require a role for every track, including those that contribute nothing.
Do not count a different casting resource as another contributor.

The printed Ranger 4 plus Sorcerer 3 control uses combined rank five
and gives 4, 3 and 2 slots at the first three tiers. Each source uses
its own class level for spell preparation. The combined table cannot
authorize a new spell. A lone contributor uses its own table even
when other classes are present. Keep the Warlock schedule independent.

Direct substring matching failed for the worked example. The page 25
PDF anchor includes a hyphen and space inside a word at offset 101.
Page 26 uses a curly apostrophe at offset 132. [Verify both](example.py)
with exactly those edits and the original hashes. Keep the two extracted
units and both locator relationships. The example tests the output.
It does not provide the executable rule.

## Verification

The source comparison uses the physical table reader, an independent
transcription of the two contribution groups and the worked example.
The separate program inspector uses rational arithmetic for the
comparison only. No runtime reads either oracle.

- 240 single ranks, 25,080 ordered pairs and 28,449 generated inputs
  with three or more classes. Each larger subset appears once with
  every rank one and once per owner taking the remaining levels to 20.
  These are arithmetic probes. No legal build counts follow from them.
- Of 53,769 inputs, 14,329 use a local schedule, 28,194 combine,
  3,971 lack ordinary capacity and 7,275 have an unresolved effective
  rank. In 19,525 overlapping cases a separate schedule survives.
- The hold applies when both half progressions are odd. Compare rounding
  each contribution up with rounding after summing. If the ranks differ
  neither result is authoritative, even if the counts happen to agree.
  These generated frequencies do not estimate player prevalence.
- Early runs 3dc3dd9a96c5ec96511e2b36 and 82b1da8ec96181ff2dc1347e
  tested 33 refusals. Review found that another first-level feature
  from the same owner could substitute for a capacity source. Bind
  the source, its evidence and the actual table directly. Final runs
  bc7e6066c59485c46d30e5c0 and 87fc4a1acaca92555d640e1a include
  51 refusals. All 174 earlier program bodies and the coordinate and
  entry payloads are unchanged. The two final graphs, programs and
  receipts match byte for byte.

## Replay

Use the [entry environment](../rank_entry/README.md#replay) with
DungeonOverMind 8cc1086e and the original private SRD book and Stage B
root. Keep generated outputs outside the repository. In RulesIngestion run

```bash
export ENTRYG="$OUT/et17/projection.gold" ENTRYPROGRAM="$OUT/et17/program.json"
export PINDEX="$OUT/pools-index.csv"
git show 7c9ad06:evals/semantic_lifting/srd_effects/catalog.csv > "$PINDEX"
d=evals/semantic_lifting/srd_effects/composition/foundations/rank_pools
for s in 17 93
do
  PYTHONHASHSEED=$s python "$d/study.py" "$OUT/pool${s}b" || exit 1
  cmp "$OUT/pool${s}b/summary.json" "$d/summary.json" || exit 1
done
```

The worker, payment and live surfaces remain frozen for this comparison.
