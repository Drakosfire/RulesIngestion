# H4 · Moving area sources

[Goal](https://github.com/Drakosfire/DungeonOverMind/blob/main/Research/preflight/srd-source-motion.md) · [Previous trials](../area_composition/transfer/README.md) · [Single catalog](../../catalog.csv)

Start at Gold 91631888. The [projection](graph.py) reuses the previously
reviewed whole treatment. Never use the stationary omission as a parent.
Resolve the motion and damage owners by their native links, retain their
citations and bind both to the same source. Keep direction authority on
the motion owner. The shared movable-range policy applies after placement.
The caster chooses the direction away for Incendiary Cloud. The damage
owner binds appearance, source crossing, entry and turn end together.

Mechanical facts adapted from the System Reference Document 5.2.1 by
Wizards of the Coast LLC, available at [D&D Beyond](https://www.dndbeyond.com/srd),
licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

## Incendiary Cloud

The [control plan](control-plan.json) binds the compiler, engine, probe,
policies, both oracles and previous private evidence. The [receipt](control-receipt.json)
is 245bfa07. This control adds one program to the earlier 79. The usable
comparison starts from the executable graph. No incomplete stationary
program is imported.

The area port carries an optional motion instruction. On a later active
caster turn the first observed event must be that actor's turn start
even if the caster stands outside. Attach one motion observation with
feet, whether the move is away, the chosen direction when authorized,
ordered groups of crossed actors, and the final members with full or
partial coverage. An empty crossing list is meaningful. A retained
member has no crossing. A creature can cross and finish outside. Reject
a new member without a crossing, duplicate observations and extra answers.

Rust infers the subscription from the observation. Each simultaneous
group shares one damage roll, with separate saves. Subsequent groups
have new rolls. Crossing uses the same per-creature charge as appearance,
entry and turn end. A successful save spends the opportunity. Motion
does not spend a slot or charge actor travel. Release on expiry, wind
or focus loss prevents later instructions. Invalid replays return a hold
without publishing partial state.

The host supplies ordered actor turns, direction relative to the caster,
observed crossings, their simultaneity and final coverage. The engine
cannot detect omitted turns or unreported pass-throughs, infer geometry,
or verify a chosen bearing against a map. This is one cast in an offline
replay. Future host integration must supply those observations.
