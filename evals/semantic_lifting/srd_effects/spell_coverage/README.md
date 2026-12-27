# SRD 5.2.1 · mechanical coverage

[Current spell, action and ability catalog](../catalog.csv) · [Coverage, limits and update instructions](../composition/reconcile/README.md)

## Frozen research inputs

Keep the tables below for reproducing past runs. Maintain current decisions only in the catalog above.

**[Historical area snapshot](results/areas.csv)** · [Casting and area replay](../composition/areas/RESULTS.md)

75 constructed, two partial and 262 held offline. Compare previous_stop
with stop. The casting_modes column is independent of complete execution.
A timing_stop records where that component could not be proved.
Filter cohort for four development and six transfer spells. The settled,
refused and other_states counts apply to those ten. See remaining for
unresolved obligations and reviewed_obligation for earlier review text.

[Contribution snapshot](results/contributions.csv) · [Contribution replay](../composition/contributions/RESULTS.md)

65 constructed, two partial, 272 held offline. Filter cohort to separate
the 55 protected spells, eight development spells and two transfers.
The new settled and refused counts apply to development and transfer cases.
Use remaining for the obligations of held and partial roots, stop for
the first shared reader failure and all_stops for the other diagnostics.
Join the prior table by spell for historical clock and capacity fields.

[Held comparison snapshot](results/transfer.csv) · [Held transfer and follow-up](../composition/held/RESULTS.md)

The graph-only comparison left all 282 held. Filter the stop columns
separately from the inherited remaining obligations. Preserve the earlier
catalog below for execution proof and exact replay.

[Common program snapshot](results/common.csv) · [Compiler, parity and retirement](../composition/common/README.md)

One Gold revision. 339 roots. All 55 previously constructed identities
now have common programs with successful replay. Their entries are
26 saves, 17 automatic actions, 11 attacks and one attack followed
by a save. These counts describe initial entry, not every later event.
No new spells or H5 admissions.

Read common separately from status. Sunburst has one restricted component
and still lacks dispelling. Hideous Laughter has a historical lifecycle
but lacks action target binding. Both stay partial. All 282 held rows
retain their full reviewed gaps. The prior linked column is historical.
A failed request in refusals is an adjudicated negative control, never
a separate spell. Worker proposals, lifecycle traces and offline settlements
can overlap. Program and proof digests identify what was compiled.
Binding digests identify arguments consumed by the actor solvers.
Trace digests cover staged or adjudicated outputs. The worker comparison
checks every response within a run and records per-action proposal counts.

    python refresh_common.py "$U/h4-common-rebuild-17" | cmp - results/common.csv

## Historical attack comparison

**Prior cumulative H4** · [55 constructed, 2 partial, 282 held](results/actions.csv) · [Attack transfer](../composition/foundation/action_links.md)

The cumulative column combines historical proofs and subsequent offline
results. It adds Invisibility, Blindness/Deafness, Phantasmal Killer and
Vampiric Touch since the composition snapshot. Sunburst joins Hideous
Laughter as partial. Only Vampiric Touch was newly qualified by the attack
comparison. No H5 changes.

Read linked_action separately. That comparison covered nine full
creature programs and one partial component. Outside meant the prior path
has no qualified entry. The remaining column retains [closure](results/closure.csv)
and [35-candidate](../composition/remaining/catalog.csv) requirements and
updates [all ten remaining attack-coded holds](attack-gaps.psv). Those are
reviewed gaps. The first compiler refusal alone cannot establish them.

Rebuild from either private report without rescoring, from this directory.

    python refresh_actions.py "$OUT/attack17" | cmp - results/actions.csv

**Earlier H4** · [51 constructed, 1 partial, 287 held](results/composition.csv) · [Frozen transfer findings](COMPOSITION.md)

## Historical inputs

[Mechanical closure review](CLOSURE.md) · [All 292 held decisions](results/closure.csv)

**After Shield of Faith and Barkskin** · [AC baseline catalog](results/current.csv) ·
[Mechanic reach](results/mechanics.csv) · [Paired experiment](../gold_only/README.md)

Read current.csv by stable spell ID. Pages, focus, judgment, codes and
duration come from the original review below. The ten probe columns are
first rejections for that route, including irrelevant routes. A blank
paired field means untested. Conflict records which prior role destination
was retained. Constructed means an offline program exists.

[Planning needs](../gold_only/needs.txt) names the principal missing
behaviors to investigate for each hold. These editorial labels are
neither complete prerequisites nor instructions to the compiler.
Count each root once per label. Reach overlaps. Single tag counts roots
with just that label. Other tags counts roots that also need investigation
elsewhere. Companions shows up to five frequent co-occurrences. Nested
labels such as repeat-save and end-save describe one trigger at two
resolutions. A single tag can still describe a large system like world
interaction or detection. Do not sum rows or treat counts as unlocks.

### Choosing the next proof

* **Turn-end saves** remain on 10 of 21 repeated-save holds. Both
  paralysis roots transferred into the constructed set. The original
  296-row needs ledger and diagnostic probes are historical. The current
  table omits those tags on promoted roots. Blindness/Deafness still
  needs a choice and condition consequences without concentration.
  Contagion adds counters. Damage-triggered saves need another trigger.
* **AC** · Three held spells share addition. Shield needs a reaction
  window, Warding Bond needs redirection and resistance, and Haste needs
  action grants and cleanup. Mage Armor replaces a base formula and
  can terminate on an equipment change. None follows from a floor.
* **Zones** touch 32, including 13 with entry behavior. Every one has
  another label. Keep geometry outside the current scope. A supplied
  crossing event could later test entry independently of positioning.

To refresh, follow the paired experiment and [derived AC](../derived_ac/README.md), create an empty output
directory and run the command below. The scorer checks all four input
hashes. For a future baseline review the changed IDs and evidence, revise
the needs ledger and input pins, regenerate both companion tables and
review the diff. Keep the original audit immutable.

    python -m scripts.hold_catalog "$FIRST" "$G/paired-17" "$Q/ac-17" "$OUT"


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
