# Recovering source locators

[Containment baseline](../source_scope/README.md) · [Single catalog](../../../catalog.csv) · [Receipt](summary.json)

Follow the original release's pdf_evidence.py contract. Verify the pinned
book, extract one page in raw order, collapse whitespace, match the
anchor digest and require exactly one occurrence on the specified page.
Require the exact original subject and evidence pair. A page number alone
does not qualify. Reuse the located_by predicate from physical_bindings.
It preserves a route to the printed passage without granting independent
decision evidence.

The 14 missing PDF references all verified. The 14 references previously
stored as locators also verified. Of the original 7,729 support pairs,
7,699 are direct, 28 now have locators and two are attached to different
subjects. The two successors are the Cloudkill save and the Water Walk
metadata continuation. Their review remains distinct from locator recovery.
No historical claim or instruction was recreated and no existing value
was overwritten. Review the [changed fields](../source_scope/summary.json)
separately before concluding behavioral parity.

After reopening, removing only the appended edges and overlay yields the
exact previous bytes. The existing twelve-character capability bindings
were recompiled against the reopened projection and matched. This result
covers the previous binding sample. It adds no new live capability.

## Reproduce

Follow the [containment replay](../source_scope/README.md). Retain its
private OUT, SRD, ARCH, CLAIMS, SG and SI. Keep AB set to the sealed
Buddy attack bundle used by [definition coverage](../definitions/README.md).
Use pdftotext and set M to DungeonOverMind at 93957dbf. Run from
RulesIngestion in the locked environment.

```bash
export PYTHONPATH="$PWD:$M/Research/preflight:${PYTHONPATH:-}"
export DUNGEON_RESEARCH_ROOT="$M" AB SRD
d=evals/semantic_lifting/srd_effects/composition/foundations/source_locators
for seed in 17 93
do
  PYTHONHASHSEED=$seed python "$d/study.py" "$OUT/sl$seed" || exit 1
  cmp "$OUT/sl$seed/summary.json" "$d/summary.json" || exit 1
done
cmp "$OUT/sl17/projection.gold" "$OUT/sl93/projection.gold"
python -m pytest -q tests/semantic_lifting/test_h4_{source_scope,source_locators}.py
```

The [catalog renderer](../../linked/README.md#refresh-the-shared-catalog)
uses the locator projection for the `locator_refs` column. Only 12
records change. The [short rebuild](../components/README.md#reproduce)
checks all stages from the historical CSV.

Both replays produced the same bytes. Keep the book, anchors and raw
projection in the private output location.
