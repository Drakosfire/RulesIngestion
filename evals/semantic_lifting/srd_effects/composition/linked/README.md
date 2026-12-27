# H4 · Composable combat mechanics

[Goal and decision gates](https://github.com/Drakosfire/DungeonOverMind/blob/main/Research/preflight/srd-linked-effects.md) · [Single catalog](../../catalog.csv) · [Baseline](../clouds/README.md)

## Hit discovery

Start from d4292ebe. The prior [timing study](../areas/RESULTS.md)
recognized an immediate hit as eligibility for a Bonus Action.
The [attack comparison](../common/README.md) and contribution observers
already handle attack rolls, short grants, release and incoming damage.
The missing relationship ties additional damage to the same observed
attack. Bind attack ownership, target, timing and critical dice separately.
Do not reroll an observed hit or respend a slot on a later event.

Include incoming attacks, misses and conditional roll contexts in the
transfer screen. A first refusal need not identify the final missing
rule. Keep each review in the maintained catalog. Freeze the compiler,
engine, tests and projection before adding the transfer population.
