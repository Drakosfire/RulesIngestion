# H4 · What can Combat construct from the whole Gold Graph?

**7 of 339 spells (2.06%) yielded a bounded interaction. All seven were
already reviewed. No additional spell became executable.** No graph,
engine or product behavior changed.

[Per-spell matrix](projection.csv) · [Goal and preflight](https://github.com/Drakosfire/DungeonOverMind/pull/267) ·
[Earlier audit](../spell_coverage/FINDINGS.md) · [Factory](../action_factory/README.md) · [Attacks](../attacks/README.md)

## Result

| Outcome | Count | What we observed |
|---|---:|---|
| Independent attacks | 3 | Eldritch Blast, Fire Bolt and Scorching Ray. One operator varies attack count, dice count and payment. |
| Damage saves | 3 | Acid Splash, Circle of Death and Inflict Wounds. The factory distinguishes a single recipient from a shared area roll. |
| Staged save | 1 | Sleep. The factory constructs selection and hands off to the lifecycle program. |
| Lifecycle only | 1 | Hideous Laughter compiles an effect but fails the factory's target choice requirement. |
| Initial only | 1 | Thunderwave derives initial decisions but cannot pass the lifecycle compiler's voluntary policy check. This does not settle movement or objects. |
| No supported entry | 312 | All three probes stopped at initial event, attack_effect or deals_damage. This is the first failed requirement of each operator, not a prescription to add those relationships to every spell. |
| Evidence hold | 18 | Root references do not all resolve as joined evidence. The earlier inventory distinguishes page anchors from joined references. Preserve both. |

The seven are interactions for reviewed circumstances, not complete spell
implementations. For example Fire Bolt against a creature does not prove
ignition of an object. Players must still supply a valid grant. The GM
adjudicates eligibility and spatial circumstances. The **Buddy attack
catalog contains three** corresponding entries. Its separate Sleep and
summon forms do not contribute to the generic attack count. The matrix
does not say a particular character can cast a spell.

## What changed in the measurement

The old audit's preparation path found three initial decisions and two
lifecycles. Both milestones still hold. Six of the 336 roots that could
not enter that path now yield interactions through other operators.
Adding those six to the one lifecycle accepted by the factory gives seven.
Do not add overlapping counts or equate this change of probe with six new
mechanics. Relative to the reviewed attack and factory controls, seven
retained, zero gained, zero lost.

**Discovery** enumerates all 339 Spell nodes on revision 12. Each root
independently tries attack lowering, save damage construction and grant
derivation. A complete derivation can proceed through effect compilation
and target selection. A failure in one path never filters another. The
[probe](../../../../scripts/projection_probe.py) has no spell keys,
release catalogs, class fixtures, regex extraction or authored crosswalk.
It indexes links by subject using the existing lookup semantics. Unknown
errors abort the run. Multiple successful families require review.

**Comparison** begins after discovery. The old CSV supplies identity
parity, historical needs, pages and baseline fields only. The hold columns
show each probe's first failure. Blank means successful or not attempted
downstream. The status column is decisive. Route fingerprints cover
generated steps and proof before downstream release addresses are attached.

**Execution** uses the existing reviewed envelopes. The runner compares
all steps, proof and edges, links the existing downstream program digests
and writes the generated rows in the approved order. Both rebuilt files
matched the original bytes. The unchanged Rust binaries reproduced 48
factory responses with 11 rejected inputs and 33 attack outcomes with
10 rejected inputs. These are transcript counts. Synthetic actor fixtures
and named replay controls are used here only. An unmatched route cannot
gain admission through this audit. Creating a new approved release still
requires review and updated pins.

## Controls and lessons

- The graph had 5,579 nodes and 7,474 evidence entries. Each of the 339
  spells received three top-level probes. A missing inventory row failed.
  Removing consumed root relationships individually caused 18 rejections,
  at least one per constructed route. This does not test every edge.
- All 339 classifications and all seven interaction shapes survived opaque
  root IDs and names. This tests spell identity within this graph. The
  graph already encodes reviewed roles and the compilers know those roles.
  It is not a blind test on unfamiliar rules.
- Two preliminary controls failed for meaningful reasons. Changing a
  name without changing class-list identity cells broke Sleep's pool
  coverage check. Comparing renamed attack steps literally failed because
  they also reference the IDs of Bless and Bane. Rename matching foreign
  keys consistently and compare modulo the same mapping. Keep source
  evidence and the canonical graph untouched.
- Of the 312 entry holds, prior human classifications mention attacks
  for 19, damage for 101 and saves for 119. These overlap. Do not treat
  them as a forecast. Poison Spray has the same high-level needs as
  Eldritch Blast. On SRD p. 153 its owned rule describes the damage
  and progression in prose. The attack compiler cannot join an
  attack_effect. The next useful test is to complete the recurring
  attack relationships in Gold, freeze the probe and rerun all 339.
  Require a new derived row without adding a spell-specific branch.
  Evaluate release eligibility separately.

## Reproduce offline

Use the [attack environment](../attacks/README.md) with RulesIngestion
base 97d5226, DungeonOverMind registration cb74f839, RulesEngine 0e3d8c7
and Buddy 158c92a. Export OM, RE, B, BP and CARGO_TARGET_DIR as in those
controls. A is the private revision 5 native archive, Z is the reviewed
fixture archive and REF is the retained attack build directory containing
the 14 frozen JSON controls. Use a fresh output directory. Keep the
private graph, inputs, generated programs and gate receipts local.

```sh
(cd "$RE" && cargo build --offline --locked --release --features controls --bins)
python -m scripts.spell_projection "$A" "$Z" "$REF"
python -m scripts.spell_projection "$A" "$Z" "$REF" --out "$OUT"
cmp "$OUT/projection.csv" evals/semantic_lifting/srd_effects/projection/projection.csv
python -m pytest -q tests/semantic_lifting/test_spell_projection.py tests/semantic_lifting/test_spell_audit.py
```

[Plan and frozen input hashes](plan.json). The final runs on 2026-12-23
UTC were 336d19031a064a648eebbb6f and 03dae510f42ea870e4e4f476 (second
with PYTHONHASHSEED=17). Wall times were 3.43 and 3.27 seconds including
controls and replay on this machine. No inference calls or service costs.
Both matrices hashed to
`0393c11b85dc734c3572ae6e021bb5a8731861e058c3feddac97b7bbeb80b143`.
The runtime response digests match the linked factory and attack reports.

Spell names and source classifications adapted from the System Reference
Document 5.2.1 by Wizards of the Coast LLC, available at
[D&D Beyond](https://www.dndbeyond.com/srd), licensed under
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
