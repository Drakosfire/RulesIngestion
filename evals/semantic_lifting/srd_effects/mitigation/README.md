# H4 · mitigation and HP allocation

[Plan](plan.json) · [Revision 7](https://github.com/Drakosfire/DungeonOverMind/pull/236)

Set OM to DungeonOverMind at 716cb133 and RE to RulesEngine with the
original damage pins. ARCHIVE is the private revision 5 native.zip and
FIXTURES the reviewed de2ab44 SRD candidate archive. Run from RulesIngestion
with its locked environment and a fresh private output directory.

```sh
python -m scripts.mitigation_build "$ARCHIVE" "$FIXTURES"
python -m scripts.mitigation_build "$ARCHIVE" "$FIXTURES" --out "$SCRATCH/allocation"
```

The gate verifies the inputs. Revision 6 must reproduce the original
three pinned programs. Revision 7 follows their common roll to one
allocation policy with 24 source units. Evidence and stage controls
must pass before output. No fixture enters the compiler.
