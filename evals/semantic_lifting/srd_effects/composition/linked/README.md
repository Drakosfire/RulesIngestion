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

## Hit result

**Two controls and two graph-only transfers.** Across 339 roots there
are 84 complete spells, two partial and 253 held. The 85 programs include
restricted Sunburst. Preserve Hideous Laughter as partial. Start later work
at baeba90b with RulesEngine 7939bb8. Use RulesIngestion 9b51cba for the compiler with the study
in this directory. The [hit control](hit-plan.json) and [transfer](hit-transfer-plan.json)
freeze the same compiler, Rust, executable, policies, fixtures and projection.

The broad attack screen searched supported owner text and prior obligations
on every remaining hold. It includes attack restrictions and incoming
contexts to avoid silently excluding consumers. Of 43 candidates, 41
stayed held. These are tested dependencies and adjacent cases, not an
estimate of 43 additional damage spells. All 339 roots are recompiled.

* Divine Favor listens to weapon hits by its caster. A miss, an unarmed
  hit and another actor's attack contribute nothing. Each qualifying hit
  retains its own identity. Divine Smite consumes a qualifying prior event
  once. Type and slot dice participate in the critical pool.
* Searing Smite reused the damage pool at the start of the victim's turn
  before a save. The later damage does not inherit a critical multiplier.
  Ensnaring Strike used the shared Restrained definition, size advantage,
  per-turn damage and an assisted action against the caster's DC.
* The graph treatment identifies existing owners and binds dice and
  release policies by field meaning. The retry, save and escape terms
  and cases were anticipated before freezing. These are known transfers,
  not blind generalization. Observed attack outcomes, critical status,
  actors, type, rolls and reach are host inputs. The replay accounts for
  the additional damage only. It does not reconstruct the base attack.
* Hex and Hunter’s Mark need a transferable recipient and scoped checks.
  Shining Smite combines damage with light and Invisible suppression.
  Conjure Minor Elementals still needs observed moving membership, a
  per-attack type choice and enemy ground costs. Keep the actual first
  refusal distinct from each deeper review.

All 81 prior records, 313 older requests and 278 older graph mutations
survived. The four new programs passed 19 positive and 38 negative
requests under ordinary and opaque identities. 41 mutations failed
closed. Both seed pairs produced identical projections, reports and
compiled rows. Eight pin substitutions failed per stage. No paid calls.

The first control (7c0955822c5dcb8a587384fe / 4affd6895f41f6f751cfee9f)
took 7.64 / 7.81 s. Transfer 4e37d21e7d777e37640cd02b stopped at
Ensnaring Strike case 0 after 8.05 s. The fixture sent a turn-zero
attack after turn one. Move the observation to turn two. Both revised
arms were registered again. The first report reproduced exactly.

| Stage | Receipts for seeds 17 and 71 | Seconds | Peak KiB | Report |
|---|---|---|---|---|
| Hit | a186054a69e0a1d1f1eaef6f / 8b4d706942d69934c081f148 | 7.92 / 7.72 | 512956 | ef4b2d15 |
| Transfer | 5d0f5bf572de05d517bfead5 / 3f99ea5429c3327ba4e6257b | 8.28 / 8.17 | 515944 | 1f4a2868 |

## Replay privately

Start with the [moving area environment](../clouds/README.md#reproduce-privately)
and retain its I directory and outputs. Export R for private linked
artifacts. Keep stage outputs as the next reference. Preserve registered
source and executable hashes. Each stage uses its original study revision
and matching probe. Different builds need new registration. Build in
RulesEngine and run the rest in RulesIngestion with DungeonOverMind
registrations available.

    CARGO_TARGET_DIR="$R/target" cargo build --locked --offline --features controls --bin composition-probe

    A=evals.semantic_lifting.srd_effects.composition.linked
    for stage in hit hit-transfer
    do
        python -m "$A.study" "$stage"
        for seed in 17 71
        do
            PYTHONHASHSEED=$seed python -m "$A.study" "$stage" "$R/$stage$seed"
        done
        for ext in '' .gold .compiled
        do
            cmp "$R/${stage}17$ext" "$R/${stage}71$ext"
        done
    done

Mechanical facts adapted from the System Reference Document 5.2.1 by
Wizards of the Coast LLC, available at [D&D Beyond](https://www.dndbeyond.com/srd),
licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

## Refresh the shared catalog

Use the [single catalog](../../catalog.csv) for all actions, abilities and
spells. Filter by kind and status. For held rows, basis retains earlier
reviews plus the measured refusal for each attempted phase. A refusal is
a boundary of that treatment. Read remaining for independent requirements.
Use the digest-pinned paired reports and latest private Gold alongside all
[earlier comparison inputs](../clouds/README.md#refresh-the-shared-catalog).
The renderer verifies every report pair. Run from RulesIngestion.

    M=evals.semantic_lifting.srd_effects.composition.reconcile
    python -m "$M.catalog" "$Y/transfer17.gold" "$X/trial17" "$X/trial71" "$Y/transfer17" "$Y/transfer71" "$J/trial17" "$J/trial71" "$J/alias17" "$J/alias71" "$Q/control17" "$Q/control71" "$Q/transfer17" "$Q/transfer71" "$Q/transfer17.gold" "$U/trial17" "$U/trial71" "$U/motion17" "$U/motion71" "$I/control17" "$I/control71" "$I/transfer17" "$I/transfer71" "$I/transfer17.gold" "$R" | cmp - evals/semantic_lifting/srd_effects/catalog.csv
