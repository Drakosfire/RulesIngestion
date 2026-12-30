# First-level character construction

[Goal](../../../../../../Docs/Roadmaps/ROADMAP-SRD-Rules-Ingestion.md) · [Single catalog](../../../catalog.csv) · [Prior grant replay](../capabilities/README.md)

`semantic_lifting.selections` owns finite subsets, point budgets, score
observations and adjustments. Its independent fixture uses two scores,
three dice and a different cost function. `semantic_lifting.first_level`
binds these operations to the pinned SRD Gold nodes. The SRD-specific
join reads the class overview, first progression row, core traits, skill
identities, background and species tables, spell lists, feats and equipment.
It retains the package and the purchase ledger separately. Prices are
copper per printed unit or bundle, including ammunition.

Call `Space(graph.nodes).build(job,kind,bg,method,base,delta,choices,basket)`.
Base and delta use STR DEX CON INT WIS CHA order. Methods are array,
budget or roll. The optional rolls argument checks six groups of four
dice before assignment. A score alone cannot prove a die was rolled.
The SRD does not require spending all 27 points. Background adjustment
allows seven assignments including one point to all three. Increases
cannot raise a score above 20.

The result contains the validated selection and the source, options and
cardinality for each applicable question. A missing answer, unknown key,
duplicate within a subset or overdraw raises Illegal. Only the research
generator passes witness=True to fill unanswered questions. Never default
a player's decisions from a witness. Revalidate every generated witness
without that flag. The source does not prescribe a replacement procedure
for all overlapping proficiencies. Keep both sources, apply proficiency
once and surface the overlap. An evil alignment requires a GM check.

The ruleset still supplies reviewed names and constraints for prose-only
choices, including the available origin and fighting style feats, giant
ancestry and first-level invocations. A prepared spell and a book entry
are different. A conjured Tome is conditional, a list never grants its
entire contents, and a second Magic Initiate requires another list. Adventuring
gear variants, class kit descriptions and shopping units retain their
Gold identities. Ownership alone does not imply that armor is worn, a
weapon is wielded, a scroll can be used or a focus is accessible.

[Boundary cases](boundaries.py) run in the population comparison. No
complete-character credit follows from domain validation. The population
is restricted to the published SRD without optional non-SRD backgrounds,
GM custom grants or later advancement.

This work includes material from the System Reference Document 5.2.1 (“SRD 5.2.1”) by Wizards of the Coast LLC, available at https://www.dndbeyond.com/srd. The SRD 5.2.1 is licensed under the Creative Commons Attribution 4.0 International License, available at https://creativecommons.org/licenses/by/4.0/legalcode.

## Composition checks

`Projection(space).actor(validated_input)` revalidates without filling
missing choices. It returns actor facts and per-occurrence access paths.
A list member, book-only entry, prepared spell and conditional Tome grant
are distinct. A free use belongs to one grant. A slot belongs to its
progression. Pact and ordinary recovery are different. Do not deduct
costs here. Only an admitted runtime and a fresh Combat turn can do that.
The projection does not treat possession as proof of an equipped state.

[Prior comparison](prior.py) adapts the original choices and compares
the twelve sets of scores, HP, possible selected AC, initiative, speed,
sight, purchase balances, saves, skills and spell occurrences including
book-only entries, effective ability, attack and DC. Exact equipment
identities matter. A suffix search for Leather Armor also matched Studded
Leather Armor. Match the full slug under its equipment category and
require one result. Keep arrow bundles distinct from their contents.

[Composition checks](boundaries.py) include the same spell from two
sources, two feat instances with no slots, two with a shared Pact slot,
Tome access, conditional ritual access, order-specific training and
lineage overrides. Reviewed configuration still supplies some prose
qualifiers. These are research projections, not an accepted sheet.
