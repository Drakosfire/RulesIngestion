# H4 · actor life after allocation

[Registered plan](plan.json) · [Graph delta](https://github.com/Drakosfire/DungeonOverMind/blob/main/Docs/Plans/RulesGraph/srd-death.md)

Use the [concentration environment](../concentration/README.md) with the
revision 9 checkout of DungeonOverMind. Run the following in RulesIngestion.

```sh
python -m scripts.death_build "$ARCHIVE" "$FIXTURES"
python -m scripts.death_build "$ARCHIVE" "$FIXTURES" --out "$SCRATCH/life"
```

The nested baseline reconstructs the unchanged allocation, spell and
subscription artifacts. A separate policy follows allocation and condition
roles. Every added edge must fail construction when removed. Neither
fixture answers nor character identities enter the compiler.
