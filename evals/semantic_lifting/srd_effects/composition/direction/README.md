# H4 · Immediate attack grants

[Single catalog](../../catalog.csv) · [Goal and admission](https://github.com/Drakosfire/DungeonOverMind/blob/main/Research/preflight/srd-context-direction.md) · [Prior freeze](../context/README.md#final-convergence) · [Rust contract](https://github.com/Drakosfire/RulesEngine/blob/main/contracts/action-factory.md#immediate-attack-offers-in-offline-h4)

## Decision

Qualify two separate Commander’s Strike roots offline. One transfer
beyond the control. Filter the catalog on reader `offers` and keep
the IDs distinct even when their labels agree. The existing 1,411
nonspell identities remain unassessed. All 339 spell decisions stand
at 165 complete, two partial and 172 held.

| Owner and activation | Recipient | Scoped contribution | Settled | Atomic refusals |
|---|---|---|---:|---:|
| Fighter feature, replace one attack and spend a die | Willing, sees or hears | Spent die on a hit | 15 | 27 |
| Officer statblock, Bonus Action | Ally | Advantage, weapon only | 13 | 20 |

The second owner was anticipated. All rules, snapshots and oracles
were pinned before the first control. Only its Gold relationships
were applied in the second arm. The compiler, engine, binary, sheet
adapter and assertions stayed frozen. The first program and outcome
digest survived unchanged. This demonstrates transfer under authored
relationships. It does not test automatic discovery.

## How to read the replay

1. Resolve the ability by grant and owner. The handbook and fighter
   sheet qualify the first owner. The second comes from a different
   statblock. Follow cited relationships through the same Gold space,
   including Attack, Extra Attack tiers, the reaction clock, natural
   rolls, weapon properties, critical damage, Sneak Attack and its
   level table. Use the printed maneuver text over an abbreviated
   action label. A class feature consumes no spell slot. The four d8
   profile is the reviewed snapshot, not a universal pool size.
2. Quote on a copy of the turn ledger. Bind the reply to the program
   batch, complete request, original event, recipient and revision.
   An illegal direction cannot spend. For this comparison a legal
   direction spends the initiator cost even on decline or miss.
   A disabled or already spent Reaction cannot be accepted. A decline
   leaves the recipient's Reaction intact. The Reaction resets at the
   recipient's next turn. Completion returns the interrupted owner and
   remaining attacks. The live host would have to commit the new revision
   exactly once. A stateless replay does not perform persistence.
3. Use the level-five rogue's dagger profile and the recipient's choice
   of target. With a face of 12 and +7 against AC 15, the control
   deals 3 + 4 + 6 = 13 Piercing. Optional qualifying Sneak Attack
   faces 3, 4 and 5 bring that to 25. The statblock's advantaged faces
   5 and 12 instead give 7 before the optional rider. The prior use
   marker belongs to the interrupted turn, independently of the
   Reaction clock. Combine same-type damage before resistance. On
   a critical, double dice once, retain one flat modifier and spend
   only one resource. Use the existing allocation and life rules.
4. [Scenarios](cases.py) include a full first or second replacement,
   exhausted attacks, a spent die pool, wrong grant, unwillingness,
   no contact, sight or hearing, a true Slow source, range cancellation,
   critical, miss, lethal damage, optional rider eligibility and
   invalid or stale replies. The original campaign play motivated the
   test. AC, distances, turn counters, remaining balances and die faces
   are controlled observations, not reconstructed play history.

## What was missing

* Existing delegation spent both Reactions. A normal granted action
  required the actor to own the turn. A hit subscription selected the
  caster. None could express the payer, acting creature, target and turn
  owner independently. Reuse the native strike test and split the clocks.
* The first comparison dd5e5e2f496028c6ed2cdc89 stopped at 8.37 s,
  547348 KiB. In-memory rows failed direct equality with the JSON
  reference. The rerun used canonical bytes for every row, including
  its proof. The program data and consumers did not change for this fix.
* Bind only supported equipment. The reviewed delivery includes melee
  and thrown dagger and the damaging Unarmed Strike for the fighter.
  The graph also supplies a simple melee alternative. Grapple, shove,
  mastery, other subclass riders, rest recovery, general equipment
  simulation and arbitrary nested reactions are outside this proof.
  Active context and ward observations, availability, ally relationship,
  sight, hearing and distances come from trusted inputs. The statblock
  does not inherit a willingness, signal or die requirement from its name.
* The current attack offer imports the weapon and optional rider rule
  dependencies together. Access to each is still actor-specific.
  Independently selecting arbitrary loadouts remains open. The comparison
  proves the two reviewed variants, not all maneuvers or weapon actions.
  No generated code or branch selects a specific spell, actor or action ID.

## Reproduction

Use RulesIngestion 2e17de25, RulesEngine e3dc7ed7 and DungeonOverMind
d9c0114c. Preserve the [parent environment](../context/README.md#reproduction)
through integration. Retain OUT as the parent context directory. Set D
to a fresh private sibling named direction, BU to the authorized
campaign checkout and PCS to its Campaign 2 PCs directory. The paired
level-five sheets, separate officer statblock and handbook are private.
[Source adapter](facts.py) specifies their paths. Use pdftotext and
verify the four local fingerprints in the plan. No inference calls.
Use the same build paths and toolchain or register a fresh comparison
before running any changed binary.

From RulesEngine with D exported, build the controls probe.

    CARGO_TARGET_DIR="$D/target" cargo build --locked --offline --features controls --bin composition-probe

From RulesIngestion with the shared preflight environment and D exported,
run the registered comparisons in order.

    CM=evals.semantic_lifting.srd_effects.composition.direction
    for stage in control transfer
    do
        python -m "$CM.study" "$stage"
        for seed in 17 71
        do
            PYTHONHASHSEED=$seed python -m "$CM.study" "$stage" "$D/$stage$seed"
        done
        for ext in '' .gold .compiled
        do
            cmp "$D/${stage}17$ext" "$D/${stage}71$ext"
        done
        cmp "$D/${stage}17" "evals/semantic_lifting/srd_effects/composition/direction/$stage-receipt.json"
    done

| Arm | Receipts | Seconds | Peak KiB | Digest |
|---|---|---|---:|---|
| Control | bf40f10f2008c9dbad0a8b27 / d5161ffcb3771d6ca04ce2b9 | 27.65 / 28.49 | 695268 | a85bdd40 |
| Transfer | e61f83a2999821b555bed515 / ae5e98ae2a584096a0d9551c | 27.37 / 28.36 | 694860 | 30d6cd8e |

Times include reconstruction and regression, not per-attack latency.
Each arm replays the preceding 1,307 requests plus earlier combinations
and compares the entire integration report, Gold and compiled files.
The new programs run under original and opaque identities. Removing
each of the 22 and 15 individual role links must prevent compilation.
Keep private snapshots outside Git. Public tests verify paired pins
and catalog receipts. Follow the [existing catalog refresh](../linked/README.md#refresh-the-shared-catalog)
with the direction directory alongside context.

## Live packaging

Run `python live.py /path/to/equipment/transfer17.compiled immediate.json`
from this directory. The equipment receipt pins every released program
including the ordinary Attack used by the recipient. Install the result
beside that exact equipment bundle. No new compilation or catalog credit.

The reviewed source adapter uses SHA-256 of single-space joined NFKC
words from zero-based half-open page columns in pdftotext -layout output.
Match each passage independently in one approved column. The maneuver moved from column three to two on the newer export. The Fighter profile verifies the subclass, printed pool and full maneuver.
The single-action summary elsewhere on the sheet loses the replacement
clause. The other column binds the optional damage progression to Rogue
rank five even on a multiclass sheet. A changed layout can withhold a
valid grant. The separate Markdown source uses an exact file digest.
These are deliberately bounded evidence profiles. No name authorizes a
grant and a capacity is never the current pool balance.
