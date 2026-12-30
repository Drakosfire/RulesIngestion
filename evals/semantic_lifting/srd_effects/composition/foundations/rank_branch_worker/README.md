# Conditional milestones in the worker

[Plan](plan.json) · [Receipt](summary.json) · [Compiler](../rank_branches/README.md)

Keep the class and branch as separate identities even when their
features share a name. A local rank can make a choice due. Only an
explicit observation selects an option. The response returns ordered
occurrences, including repeats, with their original owner and anchor.
These are eligible features, not executable benefits or acquisition
history. A missing selection must never default to the only printed
subclass. Multiple alternatives per source remain outside this proof.

## Comparison

The worker reproduced the printed trace on both runs. Fighter and
Wizard were controls and ten sources transferred. Of 240 ranks, 216
had both selected and unresolved readings. 24 premature and 60 other
malformed, duplicate or foreign observations failed. Every one of
25,080 ordered splits matched the corresponding single-source results.
The mixed lookup does not verify entry legality. Restart gave the same
answer. The prior program declined the new request. Earlier change,
selection, capacity, entry and coordinate results all matched, including
11,188 leveled list coordinates. No new completed actions.

## Reproduce

Use the [compiler procedure](../rank_branches/README.md#reproduce)
with DungeonOverMind 584f10a1, clean RulesEngine 7b7e151 and a clean
Buddy checkout at 717605df6571 for BRHOST. Preserve CPROGRAM,
SPROGRAM, POOLPROGRAM, ENTRYPROGRAM and CHWINDOWS from the
[change replay](../rank_change_worker/README.md#reproduce).
The pinned host carries CPROGRAM. Reuse the prior change harness with
SPROGRAM as its separate refusal control. Receipts were
6439a9835b3e865edeba130c and 2fc0592f5f13c09b3a224515.
Both runs used the same Cargo target directory.

```bash
export BRPROGRAM="$OUT/branches93/program.json" BRG="$OUT/branches93/projection.gold"
d=evals/semantic_lifting/srd_effects/composition/foundations/rank_branch_worker
for seed in 17 93
do
  PYTHONHASHSEED=$seed python "$d/study.py" "$OUT/brw$seed" || exit 1
  cmp "$OUT/brw$seed/summary.json" "$d/summary.json" || exit 1
done
cmp "$OUT/brw17/observed.json" "$OUT/brw93/observed.json"
```
