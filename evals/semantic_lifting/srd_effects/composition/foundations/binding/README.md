# Automatic capability binding

Run through the registered h4-actor-binding gate. Set AB to the installed
attack_bundle, GOLD to the reviewed equipment transfer release, F to the
twelve character evidence directory, BASELINE to the pre-change single
catalog and ALL to the frozen population experiment root. From the repository
with Research/preflight on PYTHONPATH run python study.py OUTPUT using this
directory's script and a new private output path. Keep projection.gold and
sheet traces private. Compare binding.json across seeds before installation.

The overlay links first-level list entries to class and ability evidence
and level-one progression to selection domains. Two legacy Ranger PDF
locators retain their location and gain text witnesses. Compile only after
reopening Gold. Require exact item property agreement across 38 definitions.
Removing an ability rule, list witness or mastery edge must invalidate the
projection. A list permits an independent sheet occurrence. Preparation,
selection, training, current balances and action readiness remain separate.

Seeds 5 and 93 yielded identical bindings
`ef49270c898c081657ea60248096e6e34a1e6e3d58153b9b1a30f1f1aab98e85`.
Ten additional permission pairs cover the six previous class holds. The
eleven selections fit the five domains. These are construction checks only.

Review reproduced a level-one cast from a ninth-level slot. Version two
therefore links the class progression table to every supplemental grant.
Check proficiency and the entire slot header set against this release.
Keep Pact payment separate from ordinary slots. Equipment choices also
carry proficiency. Install only `11588529ca2c037db5d64da8b8a92f0da01ad51856d42bbfb3e5a5d1a81b8f63`.

## Frozen replay

Use RulesIngestion a626d264 for the baseline catalog, RulesEngine c286e794
for the worker, and Buddy b8c9d3d0 for the application, installed bundles
and test fixtures. Use Buddy's Python environment with the RulesIngestion
dependencies. Export U as the absolute Buddy root and BUDDY_ATTACK_WORKER as
the executable. Keep the other inputs above. ALL must contain proof17/combat.json
and F must contain characters.json and trace.csv. Example from RulesIngestion
with M set to the DungeonOverMind checkout and OUT a private scratch directory
on the project volume.

```bash
export AB="$U/apps/live_control_server/services/attack_bundle"
export BASELINE="$OUT/original.csv"
export PYTHONPATH="$PWD:$M/Research/preflight:${PYTHONPATH:-}"
d=evals/semantic_lifting/srd_effects/composition/foundations/binding
git show a626d264:evals/semantic_lifting/srd_effects/catalog.csv > "$BASELINE"
for seed in 17 93
do
  PYTHONHASHSEED=$seed python "$d/study.py" "$OUT/run$seed" || exit 1
  cmp "$OUT/run$seed/binding.json" "$AB/binding.json" || exit 1
  cmp "$OUT/run$seed/transfer.json" "$d/receipt.json" || exit 1
done
```

Registered runs b95033c3687290444e3651f5 and 44235f7920c1a4ee21e5e4ec
produced the same aggregate receipt and ordered row digest. The receipt
indexes 33 spell definitions and four weapons. Only the binding_proof
column in the [catalog](../../../catalog.csv) changes. Filtering that column
for /class or /funded/ finds usable routes in this sample. A repeated name
can have different outcomes for different sources.

**Measured** · All 12 builds replayed on frozen code. Of 64 spell occurrences,
26 bind through class permission, including all six previous class holds, and
15 match funded grants. Another 15 remain inspection only, six lack a complete
Gold program and two are book entries. All 11 chosen weapon masteries resolved
in isolated strike tests. We carried 913 other verdicts forward. The single
catalog links these observations without promoting any spell.

The six recovered entries are Druid Poison Spray, Healing Word, Cure Wounds
and Longstrider, plus Paladin Bless and Cure Wounds. Compare the separate
Buddy permission tests for payment, duplicates, Undo and rejection. The
party replay checks ordinary action roots, Dash, printed equipment, selected
strikes, class projection parity and grant availability. Spell entries are
occurrences, not a count of transactions. The installed print templates
supply positive spell attack lines. Host fixtures supply sheet stats and
inventory separately from the synthetic accepted evidence. This does not
prove automatic extraction from arbitrary layouts or completeness of a class.

A class list cannot establish preparation. Require explicit positive preparation
for supplemental leveled routes, the matching ability and progress table,
and an accepted revision. Avoid substituting a normal slot for Pact funding.
Treat the chosen weapon property and current item as separate facts. A
cached permission does not establish ownership, stock or remaining actions.
Nick requires a different Light weapon. Vex follows the attacker and target
until the next qualifying attack or its deadline. Sap follows the target.
The turn checkpoint must survive saving and revisiting a turn. The initial
implementation lost an expiry boundary during a batched turn change and
could charge a second ordinary action for Nick. The Buddy regression tests
cover both failures. Unsupported masteries and incomplete evidence stay held.
