# Gold graph to RulesEngine · Mira casts Sleep

22 December 2026 · [H4](https://github.com/Drakosfire/DungeonOverMind/blob/main/Docs/roadmaps/ROADMAP-rules-source-and-retrieval.md#h4--rulesengine-bridge) reference case. No separate delivery sequence or runtime qualification.

**Prove the reviewed rules can drive a decision first.** Pause further
automatic reconstruction experiments for this workstream. Preserve the
frozen evaluation reference. If a relationship is missing, improve a
versioned successor with source evidence and review. Do not add the
missing game rule to a fixture, a compiler branch or Buddy.

## Where to resume

Read [the original plan, Goal 3 and H4](https://github.com/Drakosfire/DungeonOverMind/blob/4a8873b8f2c84e61167283247ab5e96b456b5ee3/Docs/Plans/PLAN-rules-lawyer-graph-experiment.md)
and [2N](https://github.com/Drakosfire/DungeonOverMind/blob/1b8a5853f56651ce64d727905e2225a71aaf4c57/Docs/Research/ASSESSMENT-srd-gold-2n.md).
Goal 3 asks about source-backed reconstruction. H4 specifies a reviewed,
versioned artifact between graph and engine. This execution proof precedes
further reconstruction. [2J](https://github.com/Drakosfire/RulesIngestion/pull/43)
left execution unassessed.

Use the de2ab44 SRD 5.2.1 release pinned in [SL11](sl11.json), recovered
via [the archive guide](PRIOR-WORK.md). Keep f262116c separate. 2N reports
5,560 primary claims and 2,001 replay cases. The runners can supply logic.
The 1,800 Rule nodes with only ID, type and claim need formalization only
where an actual decision depends on them.

### Inspect these files under rules_graph in the frozen archive

| File | Data already available | Decision to inspect |
|---|---|---|
| srd-mira-gold.json, mira-semantic-audit-2026-11-27.md | Scoped starting book and preparation subset operations, progression, ability and feat-instance choices | Bind each grant to the correct list, individual selections and ability. Separate level-one scope from later levels. |
| mira-fixture-probe.py | Four cases and some graph fields | Code supplies the DC arithmetic and named spell check. Treat observed answers as scoring data only. |
| mira-spell-grants-fixture-probe.py, mira_feat_choice_check.py | The richer projection uses progression, list membership, grant usage, modifier rows and the DC base and terms | It branches on Sleep for DC applicability and requires valid preparation up front. It cannot serve unchanged as the independent-route acceptance test. |
| srd-sleep-gold.json, sleep-semantic-audit-2026-11-27.md | Sleep has_rule initial_save. That rule references saving_throw and wisdom with distinct roles. spell_save_dc provides base and additions and references saving_throw. | Sharing a concept alone cannot select a DC provider. Trace imported rules and scoped links before declaring a missing binding. Separate the target's save ability from the caster's casting ability. |
| sleep-casting-fixture-probe.py, sleep_effects.py | Gate cases and transition examples | The caller supplies accessibility facts. Python encodes transition order. Preserve these controls for later work. |

[SL10](SL10-results.md) replayed reviewed probes. [SL11](SL11-results.md)
used the reference fixture inputs and expected results but rebuilt a separate
in-memory representation from bound English and tables. Keep its negative
tests. Neither the reader nor its resolver belongs on this execution path.
Buddy's [curated definitions](../../../mechanical_definitions/README.md)
are another consumer precedent. Do not substitute PHB data for SRD rules.

## Reuse the existing reviewed reader

[SL3 loading](../../../scripts/run_srd_effects.py) verifies archive members,
edition and physical evidence. [Slice](../../../semantic_lifting/srd_program.py)
checks scoped dependencies for the two-stage effect. Its
[Program](../../../semantic_lifting/effect_program.py) consumes supplied save
outcomes. It does not establish the casting grant or derive the save DC.
Keep its 14 outcomes as regression cases beyond the first save request.
The PHB staged definition takes the DC from a sheet and cannot stand in
for SRD derivation.

## Existing bridge work

All four were open drafts at inspection. Recheck heads, dependencies,
review status and fixture equality before implementation. The two stacks
have different bases. Neither is a merged general-purpose engine.

| Draft and inspected head | Reusable boundary | Limit |
|---|---|---|
| [RI #5](https://github.com/Drakosfire/RulesIngestion/pull/5) 62d2c61 | Bounded evidence closure in semantic_lifting/graph_retrieval.py | Retrieval control only. #6 records graph_closure_used=false. |
| [RI #6](https://github.com/Drakosfire/RulesIngestion/pull/6) 6165ebb, based on #5 | formal_rule.py checks review, exact evidence and deterministic artifact identity | Compiles one occupancy restriction. |
| [RulesEngine #1](https://github.com/Drakosfire/RulesEngine/pull/1) 807f483 | Schema, validation and rejection fixtures | Pins an approved occupancy example. Verified identical fixture bytes across #6 and #2. |
| [RulesEngine #2](https://github.com/Drakosfire/RulesEngine/pull/2) 5336588, based on #1 | Rust pure evaluation over supplied facts with trace and digest | Accepts the exact embedded occupancy artifact. Preserve this restriction for v1. |

## H4 acceptance case · stop at the initial save request

1. Inventory every input to the decision as a reviewed graph field or
   relation, caller fact, or general operation. Trace imports and scopes.
   For each gap distinguish missing source support, missing formal relation
   and unsupported engine operation. Add only evidenced graph changes in
   a separately reviewed revision. Record unresolved policy explicitly.
2. Extend the existing artifact contract with a separately versioned
   casting profile. Resolve graph dependencies offline. Bind rule and
   evidence IDs, source revision, declared reads, operations and review
   to the digest. Keep the character, target and available uses outside
   the artifact. Do not introduce another Python executor.
3. In RulesEngine validate the artifact and accept explicit sheet choices,
   current resources, selected grant and one already eligible target with
   other casting gates satisfied and no automatic success. Validate
   subsets and scope, look up modifiers, apply the declared formula and
   emit the initial save request with grant ID and proof. Require explicit
   selection when both routes qualify. Unknown evidence holds dependent
   routes. An invalid class choice must leave an independent feat usable.
4. Replay all four Mira cases. For the dual case use the same target
   and artifact twice. Expect Wisdom DC 13 via Wizard INT and Wisdom
   DC 11 via feat WIS. Preserve two grant IDs even with equal DCs.
   Remove the save binding and require an unresolved decision. Compare
   with an explicitly supported no-save action. Rename display labels,
   vary the selected ability and remove one grant. Verify the engine
   follows the data, rejects tampering and reproduces identical traces
   on replay. Keep occupancy tests passing.

The proof ends before a roll, resource mutation, effect, concentration,
time advancement or Buddy integration. Follow the [ecosystem sequence](https://github.com/Drakosfire/DungeonOverMind/blob/main/Docs/roadmaps/ROADMAP-rules-source-and-retrieval.md#rules-foundation) for later reconstruction. Then require reconstructed rules to drive the same
compiler and engine with the same acceptance cases.
