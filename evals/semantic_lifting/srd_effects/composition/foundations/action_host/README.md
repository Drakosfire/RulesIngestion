# Installed actions and grants versus current Gold

[Single catalog](../../../catalog.csv) · [Results](summary.json) · [Witnesses](actual.json)

## A real discontinuity

The [actor binding experiment](../binding/README.md) extends the equipment
transfer release and reads the installed standard and funding programs.
It does not inherit the graph overlays that built them. A matching binding
file therefore establishes a contract with those inputs, not their origin.
The first attempt required identical funding releases and failed. Checking
the bodies independently of the proof also failed. On the locator revision
the compiler reads zero authorizing edges. The installed program has eight
sources and 18 payment choices. The menu has twelve roots but its ordinary
projection is absent from this Gold revision. Keep both results visible.

Replay the original [standard relationships](../relationships.json)
and [funding sources](../capabilities/README.md) together before adding
new progression. Verify the actual installed outputs after reopening Gold.
Keep the transfer-only grant fixtures distinct from live authorization.

## What still works on the frozen host

After accounting for spells, weapons and gear there are 25 constructed
or partial claims. Include both linked funding holds for 27 observations.
The six Buddy test modules and prior party replay gave a direct witness
for 24. A witness can be a cost or a manual grant. It does not promote
the enclosing capability.

- 18 of 24 standard forms returned a schema-valid draft, including 13
  under 11 of the 12 ordinary roots. Seven forms belong to incidental
  operations. Help lacks direct observations for attack assistance and
  first aid in these tests. Weapon and Magic use their own providers.
  See [weapons](../equipment_host/README.md) and [casts](../host_coverage/README.md).
- Both immediate grants reached the owner commit. Precision Attack
  reached a charge. Cunning Action and Evasive Footwork reached a
  draft. The reviewed Patient Defense and Guided Strike transfers are
  absent from their respective installed grant readers.
- All eight funding sources appear on in-memory funding events.
  Source alternatives can share one event. Use the distinct account
  receipts for actual debits. The two background grants point to the
  same feat. A paid Rage still leaves consequences to the table.

These checks exercise the installed worker in isolation. There is no
deployment, database proof or new authority. An unobserved form does
not imply an absent engine primitive.

## Replay

Use the [equipment comparison](../equipment_host/README.md#reproduce)
environment including HG and F. Pin DungeonOverMind to registration
[683](https://github.com/Drakosfire/DungeonOverMind/pull/683). From
RulesIngestion with a new private OUT run

```bash
export FI="$OUT/action-host.csv"
d=evals/semantic_lifting/srd_effects/composition/foundations/action_host
git show 0cb1b73:evals/semantic_lifting/srd_effects/catalog.csv > "$FI"
for seed in 17 93
do
  PYTHONHASHSEED=$seed python "$d/study.py" "$OUT/fh$seed" || exit 1
  cmp "$OUT/fh$seed/summary.json" "$d/summary.json" || exit 1
  cmp "$OUT/fh$seed/actual.json" "$d/actual.json" || exit 1
done
python -m pytest -q tests/semantic_lifting/test_h4_action_host.py
```

Both seeds matched. Keep the negative result pinned to this historical
revision. Future repairs must not silently rewrite the control.
