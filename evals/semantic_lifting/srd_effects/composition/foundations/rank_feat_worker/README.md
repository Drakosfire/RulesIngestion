# Validate elective choices when earned

[Graph terms](../rank_feat_choices/README.md) · [RulesEngine #123](https://github.com/Drakosfire/RulesEngine/pull/123) · [Single catalog](../../../catalog.csv)

The evaluator consumes the exact local advancement schedule, the
observed branch, a fixed background, any applicable lineage award,
the prefix of selections and score observations keyed to the award.
It returns the next domain, unresolved prerequisites and earned
sources. An award ID includes the source and rank. Do not substitute
a later score for one at acquisition. One qualifying observation
settles an alternative requirement. An unknown second score can
prevent both acceptance and rejection.

Replaying through the installed Buddy transport gave identical
results on two seeds. Each of twelve classes used levels 1–20.
Develop on Human and Fighter, then use the same evaluator for
eleven other classes. Check every listed option against expectations
independent of the compiled domains. Try each option in that window
and verify the next response preserves the selection. A deterministic
prefix reaches later windows. The replay covers 669 windows including
repeats, 5,032 accepted proposals, 38 alternative selections, all 17
candidates and all 72 award occurrences. All three spell lists
occurred. Four historical requests survived installation and restart.
Thirty-three invalid inputs were refused and the changed file failed
startup. The unrelated crew test uses two other axes and a different
threshold. Neither the fixtures nor the single-class prefixes exhaust
combinations of choices.

The first attempt accounted for 71 occurrences. The test proposed
each Human selection but only counted awards already present when
opening a choice. Preserve the selected origin through the next
award and finish the sequence. That closes the coverage hole with
the evaluator unchanged. Qualification still assumes no replacements
and only the represented grants. Four conditional sources remain
held. A missing branch stops at its dependent award. Conflicting
simultaneous choices require ordering evidence. Do not use these
results to award benefits, upgrade combat rolls or validate
multiclass histories. The 64 catalog links include four explicit
holds. The catalog test removes all links and checks the previous
digest before rebuilding the current bytes.

## Reproduce

Follow the [compiler instructions](../rank_feat_choices/README.md#reproduce).
Use DungeonOverMind 3948adc6, RulesEngine 46a26a9 at E and Buddy
93eed407c40f at FTHOST. Use the existing Buddy Python environment.
Keep the actual content, binary and derived profiles local.

```bash
export FTPROGRAM="$OUT/featChoices93/program.json"
d=evals/semantic_lifting/srd_effects/composition/foundations/rank_feat_worker
for seed in 17 93
do
  PYTHONHASHSEED=$seed python -m evals.semantic_lifting.srd_effects.composition.foundations.rank_feat_worker.study "$OUT/featEngine$seed" || exit 1
  cmp "$OUT/featEngine$seed/summary.json" "$d/summary.json" || exit 1
done
cmp "$OUT/featEngine17/observed.json" "$OUT/featEngine93/observed.json"
python -m pytest -q tests/semantic_lifting/test_h4_rank*.py tests/semantic_lifting/test_h4_catalog.py
```

Receipts d48cc4fdd8a538becf366c3f and a8a77e3c4bab236ae5eb436d matched.
