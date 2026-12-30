# Joining the menu and grant graph

[Single catalog](../../../catalog.csv) · [Measured differences](comparison.json)

**Do not publish this graph.** Independent reconstructions on the item
transfer parent reproduce both installed files byte for byte. Reapplying
both overlays together on the locator graph recovers 12 roots, 24 forms,
eight sources and 18 payment options. The menu and funding program
differ from installed bodies only in proof. The enclosing funding digest
changes too. Keep the original proof and bundle intact.

Compiling all relationships on that same graph loses the attack offer.
Its reader requires unique roles on every outgoing non-citation edge.
Several ordinary menu providers can legitimately share one role.
The first strict run stopped on program drift. The diagnostic records
the refusal and writes no deployable graph. The 37 removal checks and
the twelve-actor and 71-test installed controls passed. Those controls
exercise the frozen host and cannot establish joint execution.

There is a second, earlier discontinuity. Of 165 catalogued constructed
spells on the parent, only 150 reconstruct on the locator graph, before
either overlay is added. Seven retained records change. Six keep the
same executable hash. Color Spray changes its program and loses an
initiative witness. The 174, 159 and 158 totals include non-spells.
Compare the intervening graph stages before changing these claims.

## Replay

Use the [provider replay](../action_host/README.md#replay) environment and
the item transfer GOLD from [binding](../binding/README.md), DungeonOverMind
at bf0009fe and RulesIngestion at the merge of this study. Freeze the compiler
there when reproducing the refusal. Keep outputs in a new private directory.

```bash
export GI="$OUT/grant-reconciliation.csv" GOLD
git show cd5c954:evals/semantic_lifting/srd_effects/catalog.csv > "$GI"
d=evals/semantic_lifting/srd_effects/composition/foundations/grant_reconciliation
for seed in 17 93
do
  PYTHONHASHSEED=$seed python "$d/study.py" "$OUT/gr$seed" || exit 1
  cmp "$OUT/gr$seed/comparison.json" "$d/comparison.json" || exit 1
done
python -m pytest -q tests/semantic_lifting/test_h4_grant_reconciliation.py
```

Both seeds matched. The release boundary stays closed.
