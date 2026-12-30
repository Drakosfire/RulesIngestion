# Equipment through the installed item port

[Single catalog](../../../catalog.csv) · [Offline weapons](../../equipment/README.md) · [Item controls](../../items/README.md) · [Plan](plan.json) · [Measured outcomes](summary.json)

The reopened Gold projection reproduces Buddy's complete item bundle,
including proof hashes. The prior 40 worker checks still pass. That does
not establish the same coverage in Combat.

| Printed property | Weapons | Offline | Selected effect in isolated Buddy draft |
| --- | ---: | --- | --- |
| Vex, Sap, Nick | 8 + 6 + 4 | Constructed | 18 |
| Slow, Push, Cleave | 7 + 4 + 2 | Constructed with observations | 0 |
| Topple, Graze | 5 + 2 | Partial | 0 |

All 38 base weapons resolve. The 44 modes comprise 28 melee, 9 ammunition
and 7 thrown attacks. Prior recognition checks picked one delivery mode.
Six more became observable by following the separate delivery options.
Across five first-level training domains, place each allowed weapon in one
legal-sized selection. Reject duplicate choices. This covers 161 class and
weapon pairs, without claiming every possible selection or owner.

For every pair and supported mode, run a hit and miss. All 380 drafts
round trip through the encounter schema. Check HP, selected target, debit
identity, amount, activation and Undo. The item resolver computes the
debit. The database stock writer, concurrency, sheet approval and live
authorization are outside this proof. Nick opens the Light follow-up.
The separate [selection test](https://github.com/Drakosfire/DungeonMindBuddy/blob/19b8c104402a/tests/test_equipment_selection.py)
checks spending the extra strike. We have not tested every continuation.

The host currently restricts training to level one and projects effects
for a Light follow-up or a one-roll advantage or disadvantage. The 13
offline successes outside this shape need speed, displacement or a
secondary strike projection. No effect should be inferred from a label.

Of 82 gear definitions, the potion passes eight grade and delivery
controls, including the HP cap. Four lights have definitions and earlier
worker checks. Neither fuel nor all other uses are established by an
illumination definition. The other 77 lack an installed item port in this
sample. No changed construction statuses or production writes.

## Reproduce

Use the [host comparison environment](../host_coverage/README.md#reproduce)
with U pinned to 19b8c104402a, E to c286e794 and M with registration
[681](https://github.com/Drakosfire/DungeonOverMind/pull/681). Retain F, HG
and AB. Use the worker's locked dependencies and a new private OUT. From
RulesIngestion run

```bash
export EI="$OUT/equipment-host.csv"
export PYTHONPATH="$PWD:$M/Research/preflight:${PYTHONPATH:-}"
d=evals/semantic_lifting/srd_effects/composition/foundations/equipment_host
git show 3077613:evals/semantic_lifting/srd_effects/catalog.csv > "$EI"
for seed in 17 93
do
  PYTHONHASHSEED=$seed python "$d/study.py" "$OUT/eh$seed" || exit 1
  cmp "$OUT/eh$seed/summary.json" "$d/summary.json" || exit 1
  cmp "$OUT/eh$seed/results.json" "$d/results.json" || exit 1
done
python -m pytest -q tests/semantic_lifting/test_h4_equipment_host.py
```

The first paired run agreed on every recorded decision but disagreed on
the full trace. The save path mints fresh identifiers for effect clocks.
Inject distinct repeatable identifiers only in the isolated replay process.
The paired hashes now agree including worker requests, resolved drafts and
Undo drafts. Never strip effect identities to force equality.
