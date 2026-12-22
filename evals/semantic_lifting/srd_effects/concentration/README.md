# H4 · concentration after damage

[Plan](plan.json) · [Revision 8](https://github.com/Drakosfire/DungeonOverMind/pull/240)

The compiler connects the holder’s maintenance source to the page 179
check and the pinned allocation policy. Recipient subscriptions follow
the stop and repeat rules already compiled for the maintained effect.
No new timer or roll generator. No model calls or live admission.

Use DungeonOverMind 23258c7c as OM, RulesEngine as RE, the private
revision 5 native.zip as ARCHIVE and the reviewed de2ab44 SRD archive
as FIXTURES. Export OM and RE. From the locked RulesIngestion environment
run these commands with a fresh private output directory.

```sh
python -m scripts.concentration_build "$ARCHIVE" "$FIXTURES"
python -m scripts.concentration_build "$ARCHIVE" "$FIXTURES" --out "$SCRATCH/subscriptions"
```
