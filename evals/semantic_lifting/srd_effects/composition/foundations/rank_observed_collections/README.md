# A spellbook outlives a preparation

[Earned gains](../rank_collection_worker/README.md) describe possible
additions. The observed book records positive evidence. Preparation
selects a subset of that book. Neither a choice window nor a shared
slot establishes which spells a character has collected.

The worker already implements this distinction. Buddy required the
two sets to match, so a valid larger observation could never reach
it. The compatible reader now checks membership against the source
at the local rank, checks the worker result and exposes the extra
spells separately on request. Ship that reader first so a rollback
can show saved evidence. It refuses editing larger sets until the
writer is deployed.

## Results

- The printed windows matched the eligible domain at every Wizard
  level. Filling a synthetic book with the entire eligible domain
  covered 2,758 spell and level pairs. One preparation per level
  left 2,464 pairs outside the prepared sets. Those counts measure
  coverage of the input space. They establish no acquisition history.
- At each of 20 ranks, a Long Rest comparison replaced the entire
  preparation while preserving the same book. Both orders of all
  19 Wizard and Cleric splits at total level 20 used local limits.
- The 160 prior observations still worked. There were 296 refusals,
  including collections on all 140 other source levels, missing or
  duplicate entries, held identities, wrong tiers and cantrips.
- The compiler and RulesEngine were unchanged. All 174 prior
  programs survived. Four existing catalog rows gained supporting
  evidence. No new execution or action status follows from this.
- Unreported entries, physical access, copying, cost, duration,
  ritual eligibility and authority to cast remain separate questions.
  A replacement comparison does not enact a rest.

## Reproduce

Use [the existing setup](../rank_collection_worker/README.md#reproduce)
through the collection worker with its pinned inputs. Then use
DungeonOverMind 15594014 and RulesEngine 522efef. Set OBU to an
absolute Buddy checkout at 72fb58d123b2 from PR 10348. Install its
locked dependencies in an isolated virtual environment. From
RulesIngestion with full history and a fresh output path per run, execute the following commands.

```bash
export OBI="$OUT/collection-index.csv" OBPY="$OBU/.venv/bin/python"
git show e640694:evals/semantic_lifting/srd_effects/catalog.csv > "$OBI"
d=evals/semantic_lifting/srd_effects/composition/foundations/rank_observed_collections
for seed in 17 93
do
  PYTHONHASHSEED=$seed python -m evals.semantic_lifting.srd_effects.composition.foundations.rank_observed_collections.study "$OUT/observed$seed" || exit 1
  cmp "$OUT/observed$seed/summary.json" "$d/summary.json" || exit 1
done
python -m pytest -q tests/semantic_lifting/test_h4_rank*.py tests/semantic_lifting/test_h4_catalog.py
```

Receipts 7e98e7487e26783ffb5f4ab1 and e3f57cef9e8ecb95687eaf7b
matched on summary, reader digests and observed trace.
