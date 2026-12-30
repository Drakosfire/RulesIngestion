# Additional training and upgrades

The existing rank anchors already identify the class, subclass and each
occurrence. Use them again. A single Rogue feature has awards at ranks
1 and 6. Bard has two awards at 2 and 9. The Ranger gains one through a
different feature before its rank 9 award. The College of Lore grant
belongs to the selected branch. Wizard narrows an upgrade to six skills.
An actor's total level cannot identify any of those awards.

The manual Gold annotation in roles.json links each observed source to
its choice fields and resolves the meanings of the grants. Two short
claims need counts, the glossary needs a factor, and two equipment
families need named variants. The prior builder's market parser is an
independent comparison. It expands 25 source definitions into 37 named
tools. Keep those separate from the 18 skills. The Skilled domain spans
both. A recommended selection such as Skilled on Human does not prove
the player took it. Require separate evidence of entitlement.

Two replays matched. The Human and Rogue control domains and each of
eight additional source domains compiled with the same code. This
replays subsets of reviewed data with known expected results. It is
not a blind discovery trial. The transfer uses one frozen graph reader
with all tools present, adding one grant at a time. Across ten grants
we found twelve occurrences. All 35 altered relationship payloads were
rejected. The previous skill port and 174 action projections survived.
Check the previous single catalog for every source and owner. Do not
add a separate catalog for choices or claim complete execution here.

The mixed tool list only supports selecting a proficiency. It does not
resolve tool use. These are award domains, before intersecting with
a character's training at the relevant occurrence. Preserve separate
choices for successive or repeated awards. Check duplicate upgrades,
source ordering, branch eligibility and resulting values separately.
General feat eligibility, later entry grants, situational modifiers
and the rest of each feature remain open.

## Reproduce

Use [the skill replay](../rank_skill_worker/README.md#reproduce),
DungeonOverMind 54e47e1e and the catalog at RulesIngestion e61fce7.
Keep local Gold and source inputs private.

```bash
export GKG="$OUT/skills93/projection.gold" GKI="$OUT/skills-491.csv"
git show e61fce7:evals/semantic_lifting/srd_effects/catalog.csv > "$GKI"
d=evals/semantic_lifting/srd_effects/composition/foundations/rank_grant_choices
for seed in 17 93
do
  PYTHONHASHSEED=$seed python -m evals.semantic_lifting.srd_effects.composition.foundations.rank_grant_choices.study "$OUT/grantChoices$seed" || exit 1
  cmp "$OUT/grantChoices$seed/summary.json" "$d/summary.json" || exit 1
done
for f in projection.gold program.json
do
  cmp "$OUT/grantChoices17/$f" "$OUT/grantChoices93/$f" || exit 1
done
python -m pytest -q tests/semantic_lifting/test_h4_rank*.py tests/semantic_lifting/test_h4_catalog.py
```

Receipts 648e8244d4efa99f540e7fb0 and 9719e141739f510fd97a38c1.
