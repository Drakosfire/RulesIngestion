# SL3 · Start here for the SRD Sleep chain

**2026-12-21 · Offline control.** The goal was exact parity with all 14
fixed actor snapshots by consuming existing graph relationships. The
original evaluator contains a caster-equals-target shortcut. The replacement
checks the maintained effect owner's active conditions after a grant.
No inference, ingestion, graph publication or production changes.

## Find the original work first

[Original Goal 3 and existing rule evaluators](PRIOR-WORK.md) · Check the frozen graph, automatic proposals and handwritten behavior before new extraction.

The directory named PHB contains **two books**. Use the SRD 5.2.1 release
below, never the PHB Docling index or SL1's fitted grammar. Keep the original
ZIP intact. The graph is reviewed candidate material with an independent
Sleep audit, not an admitted general-purpose engine. The archive is a local
input, not a file tracked in this repo.

- Archive location relative to Projects is
  `Rules/DnD5e/PHB/rules-graph-releases/srd-gold-f262116c.zip`.
  Commit `f262116cc135f093cff75b78e662614f3f062178`. [Plan](plan.json)
  pins the ZIP, original evaluator, cases and spell graph. The
  [shared gate](https://github.com/Drakosfire/DungeonOverMind/pull/182)
  registers family `srd-effect-replay`.
- Begin with `release-manifest.json`. Inside `rules_graph/`, read
  `sleep-semantic-audit-2026-11-27.md` for corrections and precedence.
  `SRD-Sleep-gold-draft.md` predates those corrections. The original
  `sleep-effects-replay.py` calls `sleep_effects.py`. Keep them for
  comparison only. `sleep-effects-replay-cases.json` contains the 14
  reviewed development cases. Casting and grid probes are different suites.
- Load `srd-sleep-gold.json`, `srd-glossary-page179-gold.json`,
  `srd-glossary-page191-gold.json`, `srd-priority-gold.json` and
  `srd-saves-gold.json`. The page 184 glossary corroborates the break
  in prose. Page 179 supplies the structured termination event.
  Follow supported_by into `source/ingestion/SRD-5.2.1-verified-owners.ZjTvoV/joins/joined.evidence_units.json`.
  Check the content hash and page fingerprint before accepting a binding.

## What is executable

[SRD adapter](../../../semantic_lifting/srd_program.py) →
[effect interpreter](../../../semantic_lifting/effect_program.py) →
[replay and scoring](../../../scripts/run_srd_effects.py).

| Join | Source and use |
| --- | --- |
| Spell → initial and repeat saves | p. 163 has_rule and failure_condition select the grant for each stage. Repeat is due at the target's next turn end. |
| Automatic success → both saves | pp. 5, 7, 163 exception_to overrides voluntary failure on either save. Eligibility is supplied. |
| Spell → duration_mode → lifecycle | p. 179 termination_condition joins the glossary end_events on the same mode. Apply it to the holder, even when another actor imposed the condition. |
| Repeat failure → entailed_condition | p. 191 cross-checks condition grants and persistent Prone against glossary mechanics. |
| Damage or legal waking → cast_target | End only the matching grant and its pending repeat. Preserve external sources. |

The candidate's cast ownership and the historical case establish the
**reviewed SRD ruling** for this slice. If the caster fails, the initial
grant interrupts maintenance and that cast's grants end immediately.
Removing the cause never restores maintenance. This is distinct from a
successful repeat. In that case Incapacitated expires, no Unconscious
grant appears, and the target's remaining spell lifecycle stays unspecified.
Do not infer that all conditions in all spells end with their parent.

The interpreter supports one maintained cast with two save stages. An adapter
recognizes the existing graph's field conventions. It does not interpret
arbitrary prose. The harness supplies the cast, selected actors, ordered
events, results, automatic eligibility and legal waking. No rolls, clock
generation, geometry, simultaneous casts, duration counting, damage checks
or slot accounting are tested. The 14 cases are development fixtures.

## Evidence and reproduction

Original fixed replay 14/14. Replacement **14/14**, including every actor
flag and phase. No lost or newly passing cases. Replacing compiled concept
identities with opaque IDs preserved 14/14. A synthetic second graph tests
the adapter independently. Removing termination_condition prevented
compilation. Changing the breaking condition delayed self-interruption until
the matching grant. [Regression tests](../../../tests/semantic_lifting/test_effect_program.py).

First construction `248cae65596f737e684d5c25` stopped before scoring on a
PDF-only rounding citation in the priority file. Exclude PDF-only refs from
the admissible index and still require every consumed citation to resolve.
Completed receipt `988fc0df36334ca1c5b1c791` verified 13 units across 11
consumed nodes. Construction and scoring took 0.056 seconds locally after
archive loading and hashing. No provider calls or charges. The report stores
individual traces, actual snapshots, unit IDs and pages. Retain it and the
shared preflight receipt locally.

Use the locked Python 3.13 environment at the RulesIngestion root. Read the
retained report first. To recheck intent only, use the following commands
with a trusted current DungeonOverMind checkout and task-owned TMPDIR.

```bash
export SRD_GRAPH="$HOME/Projects/Rules/DnD5e/PHB/rules-graph-releases/srd-gold-f262116c.zip"
export DUNGEON_RESEARCH_ROOT="$HOME/Projects/DungeonOverMind"
python -m pytest -q tests/semantic_lifting
python -m scripts.run_srd_effects "$SRD_GRAPH" "$TMPDIR/sl3-new.json" --check
```

On a checkout with prior receipts, supply a local copy of plan.json with
a meaningful repeat_reason via `--plan` even for a repeat check. For a
justified full run omit `--check`. Use a fresh output path. Do not delete
a receipt to bypass replay protection. On the original host the report is
`$HOME/Projects/.codex/sl-sleep/scratch/sl3.json` and the receipt is under
`worktrees/DungeonOverMind/Research/preflight/receipts/` in that task root.

## SL4 · Recover the joins without the reviewed input

Start under `Rules/DnD5e/PHB/ingestion/3B-full-srd/`. Inspect
`assembled.json` records 163.17–19, 179.03, 179.09 and 184.01. Pair
`auto.json` with `passages.json`. The automatic graph reached only five
local passages from `163/#/texts/4633`. The reviewed `gold.json` reaches
the condition and concentration passages `184/#/texts/5314` and
`179/#/texts/5148` in two hops each. Use gold only for scoring. Recover
identities, roles, exceptions, timing and source ownership independently.
Feed recovered relationships to the unchanged interpreter. Report missing,
ambiguous and incorrect links before measuring case parity. No manual fills.

[Precision L](https://github.com/Drakosfire/DungeonMindBuddy/blob/a75db37d8e2a2c14220ea2227fa941b025abb6bf/evals/precision/srd_condition_dependencies.py)
indexes entailed_condition and end_events. See saved
`ingestion/3F-precision/L/packets.jsonl`, question `07dacd2a7b34537b`,
for the Unconscious follow-up. The first save uses failure_condition.
L disables spell dependencies and none of its 113 questions directly asks
about Sleep. Retrieval success is not an execution score.

Based on the [System Reference Document 5.2.1](https://www.dndbeyond.com/srd)
by Wizards of the Coast LLC, under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
The graph interpretation and tests are adaptations.

## SL4 · Automatic discovery

Goal for 2026-12-21. Start from Sleep alone and recover the dependencies
of the two-save profile from automatic SRD proposals. Require cited roles,
an unchanged SL3 compiler and interpreter, all 14 original snapshots and
renamed controls. Record the first gap instead of filling missing links.
Keep graph admission and Combat execution on hold.

Use [automatic.json](automatic.json) and the
[shared registration](https://github.com/Drakosfire/DungeonOverMind/pull/183).
Point AUTO3 to Projects/Rules/DnD5e/PHB/ingestion/3B-full-srd, SRD_GRAPH
to the original ZIP above, DUNGEON_RESEARCH_ROOT to DungeonOverMind,
BUDDY_ROOT to DungeonMindBuddy. From RulesIngestion use Buddy's Python
and an existing private run directory. Run
`python -m scripts.discover_effects "$RUN" --check` before discovery.
The default requires cached object, edge and mechanics JSON. Only
--infer permits metered external calls with OPENROUTER_API_KEY.
Preserve budget.sqlite and usage.jsonl across retries. Use a local plan
copy with repeat_reason for a changed hypothesis. Never commit credentials
or raw responses. The original request is recoverable via --original.

The index joins automatic node references to accepted assembled claims
and physical passage headings, checking excerpt hashes and lengths.
Model-selected headings limit the second pass. A third pass audits it on
the same route. Aliases hide record identifiers. A matching quote hash
establishes provenance only. The model can still misread the quote.

[SL4 results, input locations, failure ledger and offline replay](SL4.md)

[SL5 blind transfer results and failure analysis](SL5-results.md)

[SL6 bounded discovery findings and replay](SL6-results.md)

[SL7 occurrence reconciliation, Animal Friendship and regressions](SL7-results.md)

[SL8 role resolution, Darkvision and the Animal Friendship regression](SL8-results.md)
