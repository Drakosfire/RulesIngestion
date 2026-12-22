# SRD 5.2.1 · mechanical coverage

[Findings and next proof](FINDINGS.md) · [339-spell matrix](results/spells.csv) · [Marginal counts](results/sequence.csv)

**Goal within H4.** Account for every reviewed spell identity once. Identify its effect dependencies, source and representation risks, the first real compiler hold, the boundary of Rust support and the next reusable proof. A successful audit must reproduce its tables, preserve the difference between overlap and incremental coverage, and leave gameplay unchanged.

## Review and reproduction

The existing header, rule ownership and class list audits address inventory. The [initial decision](../H4.md) and [lifecycle qualification](../README.md#rust-lifecycle-qualification) address bounded execution. This comparison connects those views without adding an evaluator, training data, extraction calls or game behavior.

1. Read [review.txt](review.txt) by spell level, then alphabetically. Each line has a spell name, distinct uppercase codes, a short focus and optionally a pipe followed by a likely GM decision. These are authored planning judgments, subject to correction. They do not generate behavior. Concentration comes from the duration header.
2. [families.txt](families.txt) gives code, family, reusable operation to qualify and a diagnostic regular expression, in scenario order. The final field includes all remaining pipes. Match top-level attributes, first-level mechanics keys and direct uses_concept object IDs on the root and has_rule children. Never route by name or trust such matches as equivalent semantics. Values, nested fields, prose and transitive paths can carry further facts. Check the actual node and cited passage.
3. [Runner](../../../../scripts/spell_audit.py) verifies [plan](plan.json), archive, source references, identities and negative control through the registered gate. It calls the existing derive on every root and compile_effect when both grants pass, then compares full lifecycle hashes with the Rust allowlist. Its baseline assertions apply to this frozen comparison only. [Tests](../../../../tests/semantic_lifting/test_spell_audit.py) exercise review, inventory and accounting independently of the private archive.

Use this checkout with the locked RulesIngestion environment. Set OM to DungeonOverMind at f814a7cf, RE to RulesEngine at 2b5cc2dd74aa90a2eee4cfa633c271e669a441e3 and ARCHIVE to the approved revision 5 native.zip named by the plan. Compiler source baseline is RulesIngestion 2f791cc655ea0a1f036f799f2c1f272a13f15f7d. Keep outputs outside the source tree. The gate writes local receipts. Use fresh directories.

```sh
python -m scripts.spell_audit "$ARCHIVE"
python -m scripts.spell_audit "$ARCHIVE" --out "$SCRATCH/first"
python -m scripts.spell_audit "$ARCHIVE" --out "$SCRATCH/second"
diff -qr "$SCRATCH/first" "$SCRATCH/second"
```

## Counting contract

Model effects after a legal cast. Assume general grants, resources, basic targeting, range, area selection, supplied event and roll facts, base durations, typed graph normalization, source repair, host integration and independent qualification. These assumptions are outstanding work. Include named special consequences, ongoing areas, extra actions, repeated events, slot or character tier changes, and explicit ties to other spells. Do not recursively expand summoned statblocks or copy the entire condition library into each row. T covers subscriptions beyond normal expiry. B includes defenses and roll adjustments. O flags special choices, distributions or random paths beyond ordinary selections. J separates checks from saves. A modifier to a roll does not by itself request that roll.

The ledger is a first-pass engineering decomposition. Focus text highlights a consequence, not a complete rules specification. For example, a hit rider assumes a supplied hit. Situational clauses, exemptions, secondary effects, tier changes and possible rulings need fresh source review before implementation. Blank judgment means no distinct open ruling flagged at this granularity. It never licenses automation.

Start with zero universally qualified families. For each code count distinct spells touching it, those requiring other families, and those with that code alone excluding flagged rulings. Add it to the cumulative set. Credit a spell only when its entire recorded set first fits. The alternate column supplies every flagged judgment. Reorder families to test sensitivity. Pair counts overlap. Nothing in these estimates measures runtime readiness.

Names and mechanical categorizations adapted from the System Reference Document 5.2.1 by Wizards of the Coast LLC, available at [D&D Beyond](https://www.dndbeyond.com/srd), licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Classifications and commentary are project work.
