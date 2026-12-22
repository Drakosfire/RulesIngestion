# Start here before reconstructing rules for Combat

[Rules foundation](https://github.com/Drakosfire/DungeonOverMind/blob/main/Docs/roadmaps/ROADMAP-rules-source-and-retrieval.md#rules-foundation) · [Source and research decisions](../../../Docs/Roadmaps/ROADMAP-SRD-Rules-Ingestion.md#current-decisions-for-rules-work)

**First casting example · [Gold graph to RulesEngine](GOLD-TO-RULESENGINE.md).** Prove the reviewed Mira casting path before further automatic reconstruction. Preserve the frozen benchmark.

[SL10 findings and corrected baseline](SL10-results.md) · [Offline replay](SL10.md)

22 December 2026 · Discovery record. No experiment, publication or execution authorized by this note.

**The reference graph, automatic proposals and executable behavior are different artifacts.**
Before commissioning a model pass, locate the rule in each, including the
code that supplies meaning. A working replay can hide the missing relationship
inside its evaluator. A correct citation can accompany an incorrect rule.

## Recover the right Goal 3

The [original capstone](https://github.com/Drakosfire/DungeonOverMind/blob/2c563970e0f93e4a7b3d16ee73946084e11a77ad/Docs/Plans/PLAN-rules-lawyer-graph-experiment.md#deferred-capstone--goal-3-reconstruct-the-srd-gold-graph)
asks whether saved SRD 5.2.1 evidence can recover Sleep, Mira character
validation and compound retrieval support. Its retrieval and Writer prerequisites
have no acceptance recorded there. Keep formal activation deferred.
Docling Goal 3 selects a converter configuration. Precision 3F selects a
retrieval baseline. Neither decision closes the original capstone.

The historical directory is absent from current DungeonOverMind main.
Use the [graph index][index] at 6cf84bbc and the [release record][release].
On the research host, start under `Projects/Rules/DnD5e/PHB/`. The directory
also contains another book. Use the SRD PDF and verify its source identity.

| Artifact | What to recover | Limit |
|---|---|---|
| `rules-graph-releases/srd-5.2.1-rules-graph-candidate-de2ab44.zip` | Frozen evaluation reference. SHA256 verified against its sidecar, `3764c13a7dbd59f99ac3155310779b2a437bb9600750ca03be21c1f90ab06188`. Use the adjacent qualification checksums, all-outcomes and heldout-witness receipts. | Curated, imperfect, evaluation only. The release reports 2,001 expectations, 4,441 typed vectors and 304 successful invocations. The [earlier 227 invocations][early] were a different snapshot. |
| [Post-2N candidate][candidate] · `rules-graph-releases/srd-gold-f262116c.zip` | SL3 fixture. Explicit deltas for spent Hit Dice, equipment ownership and area eligibility. | Never swap this into the frozen reference silently. [2N][audit] reports that removing one supplied targeting policy broke all three map cases. The later projection recovered the six development receipts. That did not independently qualify the repair. |
| `ingestion/2M-offline/inputs` and `ingestion/3B-full-srd` | Saved native source and automatic proposals. Inspect `assembled.json` bindings, `auto.json` links and `passages.json`. SL7 joins physical occurrences. SL8 distinguishes roles. | A mention, co-citation, listed spell or unique surviving name cannot establish a grant. Keep uncertain endpoints unresolved. |
| [Precision L][precision] | Fixed retrieval reference on reviewed inputs. | 429/440 groups and 104/113 questions use a different panel from the release's v1–v6 ledger of 97 premise groups across 19 questions. Those 97 have witnesses. The historical two-hop run retrieved 30/97 exactly and completed 2/19. Never equate availability with retrieval. |

## Inspect the behavior before asking for new extraction

All filenames below are relative to the [historical graph directory][index].
Read the gold, fixtures and implementation together on the evaluation side only.

| Consumer | Existing witness | What still comes from outside the record |
|---|---|---|
| Animal Friendship | `srd-spells-page107-gold.json` stores target, save, failed condition and duration. Page 108 stores both caster and ally as ending roles and slot scaling. | `spells-page107-replay.py` implements eligibility and explicitly requests a ruling for multi-target termination. In 3B the continuation has an unknown subject. SL8 C8 includes both spans despite incomplete proposed fields. |
| Darkvision | `spells-page122-replay.py` reads touch, willingness and sight range. `vision_projection.py` separately derives perceived light and obscuration. | Caller supplies range membership and lighting. Specific darkness can require adjudication. A 150-foot sense does not change casting range. |
| Heroism and Hex | `srd-spells-page140-gold.json` and `spells-page140-replay.py`. Heroism stores immunity, turn trigger and scaling. | The evaluator chooses the caster modifier from facts. A supplied event, active state and replacement choice drive the result. Those are distinct from proving a live subscription. |
| Sleep | [SL3 replay](README.md) and [SL4 automatic qualification](SL4.md). [Program](../../../semantic_lifting/effect_program.py) computes closure, separates external and granted conditions and tracks caster and recipients. | One two-stage profile with explicit cleanup conventions. SL4 required tuned discovery and deterministic priority composition. The 14 snapshots measure behavior within that profile. |
| Mira | `mira-probe-review.md`, `mira-fixture-probe.py`, `mira-spell-grants-fixture-probe.py` and `mira-expanded-probe.py`. | The first four-case probe assumes spell membership. Separate source-dependent casting DCs from character choices and remaining uses. |
| Compound questions | `heldout-release-retrieval-score.py` and the versioned witness ledger. | Supply only question text at retrieval time. References, answers and historical rulings stay out of construction. Treat prior panels as exposed. |

## Decisions to carry forward

- [Original typed adjudication](../../../semantic_lifting/adjudication.py) and
  [decision receipts](../../../semantic_lifting/contracts.py) already separate
  proposal from a narrow judgment. The occupancy comparison was bounded.
  [Graph closure](https://github.com/Drakosfire/RulesIngestion/pull/5) and
  [formal artifact](https://github.com/Drakosfire/RulesIngestion/pull/6) were held.
  Check [RulesEngine acceptance](https://github.com/Drakosfire/RulesEngine/pull/1)
  and [evaluator](https://github.com/Drakosfire/RulesEngine/pull/2) before proposing
  a runtime. Both were open at discovery.
- [Representation](../../../Docs/Research/Docling-SRD/REPRESENTATIONS.md)
  found 14/15 facts but only two complete directed paths. Measure field
  access separately from traversal. [2P](../../../Docs/Research/Docling-SRD/SELF-DISCOVERY.md)
  lost 134 previously independent outcomes with nested extraction. Selective
  refinement also regressed. [2Q][precision] traced 75 bundled outcomes
  and 31 missing bindings among 127 misses. Preserve flat assertions, exact
  spans, shared guards and reversible views. A missing object need not
  invalidate a group. Keep abstentions distinct from negatives.
- [SL9a](SL9a-results.md) measured proposal and audit answers on 22 distinct
  requirements, 27 with the repeat. Audits both fixed and removed supported
  links. The reviewer also missed a joined span. No score proves execution.
- [Buddy's staged cast][buddy] creates child effects from a curated
  [Sleep definition](../../../mechanical_definitions/sleep.json) identical
  at discovery to the server's staged_save.json. [Companions](../../../mechanical_definitions/README.md)
  demonstrate reviewed formulas and sheet binding. These PHB examples do
  not establish automatic SRD compilation or edition interchangeability.

For every future claim of recovery, identify the source span, automatic
assertion, resolved owner and role, supported direction, reader behavior,
caller facts, handwritten policy and any GM ruling. Keep the original
failure alongside corrections. A helper that names the desired rule or
supplies the missing premise belongs in the evaluation record.

[index]: https://github.com/Drakosfire/DungeonOverMind/tree/6cf84bbc444714343aca39483957d69ea07c02d7/Docs/Plans/RulesGraph
[release]: https://github.com/Drakosfire/DungeonOverMind/blob/6cf84bbc444714343aca39483957d69ea07c02d7/Docs/Plans/RulesGraph/srd-release-candidate.md
[early]: https://github.com/Drakosfire/DungeonOverMind/blob/6cf84bbc444714343aca39483957d69ea07c02d7/Docs/Plans/RulesGraph/outcome-replay-audit.md
[candidate]: https://github.com/Drakosfire/DungeonOverMind/blob/f262116cc135f093cff75b78e662614f3f062178/Docs/Plans/RulesGraph/srd-release-candidate.md
[audit]: https://github.com/Drakosfire/DungeonOverMind/blob/1b8a5853f56651ce64d727905e2225a71aaf4c57/Docs/Research/ASSESSMENT-srd-gold-2n.md
[precision]: https://github.com/Drakosfire/DungeonOverMind/blob/2c563970e0f93e4a7b3d16ee73946084e11a77ad/Research/preflight/srd-retrieval.md
[buddy]: https://github.com/Drakosfire/DungeonMindBuddy/blob/cbb67ab1abe/apps/live-control-ui/src/combat/stagedSave.ts
