# H4 · rule interactions

**Goal.** Resolve the nine original overlap examples, then use one saving
throw policy before and after damage. Preserve unresolved facts and
all previous H4 controls. No inference or production writes.

Use the applicability replay environment (sibling README). Set OM, B, BP,
RE, CARGO_TARGET_DIR, A and Z to those same repositories, Buddy Python,
build directory, native revision 5 and reviewed archive respectively.
Run from RulesIngestion with a new private output directory.

    python -m scripts.interactions_build "$A" "$Z" --out "$OUT"

Revision 11 adds role bindings to the D20 procedure. Compilation requires
every link, proves source membership and carries physical evidence. The
six roles are a closed vocabulary here, one binding each. Adding a second
provider to one role requires cardinality review. The compiler never sees
the saved encounters or archived answers. The runner verifies ten synthetic
Combat records and exercises every single-edge omission before scoring.
The two distinct restrained labels intentionally share one reviewed identity.

## Reproduce the offline result

Use [the prior setup](../applicability/README.md) with [registration](https://github.com/Drakosfire/DungeonOverMind/pull/249),
[Gold revision 11](https://github.com/Drakosfire/DungeonOverMind/commit/7117ba77),
[Combat](https://github.com/Drakosfire/DungeonMindBuddy/commit/5be888c0127)
and [RulesEngine](https://github.com/Drakosfire/RulesEngine/commit/160273e).
Keep the two private inputs local. Use a fresh directory for every build.

    export A="$ARCHIVE" Z="$FIXTURES"
    (cd "$RE" && cargo build --locked --offline --features controls --release --bins)
    python -m scripts.interactions_build "$A" "$Z"
    python -m scripts.interactions_build "$A" "$Z" --out "$SCRATCH/interaction-score" --score

The policy digest was 935ee423cc52d8b2406ecf8f2f0056f6cd63c7966d485697e8a983fde85109a2.
The ordered result digest was 0306cc53f9ad0db1cb38d82a2521b58b96a006ad89af6a62576f7d1c92538584.
There were 44 accepted evaluations including holds, intermediate requests,
retries and reversed inputs, plus 11 rejected requests. The compiler also
rejected all 14 missing links. See scripts/interactions_replay.py for
the individual comparisons. Only facts cross the archived fixture boundary.

## Findings

1. All nine original overlap outcomes matched in both orders. Compare
   by spell and recipient before filtering the benefit. Stronger Fire
   protection suppressed Acid protection, so 11 damage landed. With
   only Acid active, 5 landed. Preserve the suppressed instance to let
   it return. Unknown potency, missing recency and unadjudicated ties
   remain open. Entry order cannot resolve a fictional tie.
2. Only the newer equal Bless contributed. Haste and Restrained canceled.
   With base +3, Bless +3, Bane −1 and Slow −2, a natural 12 reached
   DC 15 and prevented damage. An 11 failed and dealt 11. Unconscious
   forced the Dexterity failure without requesting any roll.
3. The same interpreter retained both dice for the DC 10 Constitution
   check and excluded Dexterity-only rules. With base +1, 6 failed
   and 7 succeeded. Relentless Hunter protected Hunter’s Mark against
   damage, left Sleep unprotected and never prevented incapacitation.
   Bind replies to the earlier result as well as the request and snapshot.
4. Replay also retained the 14 Sleep cases with renamed identities, seven
   Hideous Laughter transfers, all three damage controls, allocation,
   seven concentration scenarios, death and 22 applicability evaluations.

## Limits

One qualified recipient per invocation. Suppression affects only their
membership in a private copy. Separate invocations do not prove atomic
multi-target commits. The evaluator proposes a maintenance decision.
It does not persist changes, spend resources or dismiss dependents here.
The trusted adapter supplies identity, active membership, base modifiers,
potency and order where available. The caller supplies initial DC and
damage faces. Unknown target providers hold. Coverage of the curated
roles does not establish coverage of all spells or arbitrary conflicts.
The corrected start in Buddy's separate schema test exceeds what the
current editor can create for a concentrating effect. No live data used.
