# H4 · How far can graph edits alone go?

**No new complete construction demonstrated.** Across 339 SRD identities the
frozen pipeline still produces 42 programs, a partial Hideous Laughter and
296 holds. We probed every hold and changed relationships on four, not
296. No estimate of the maximum possible with a richer graph follows.
No engine replay or new live permission. The preceding 41 live catalog
actions are a different measure.

## Reproduce

Use RulesIngestion compiler d3e33266 and DungeonOverMind 4cb551dd.
Set OM, A, M32, REF, K, U, B and SIGHT as in the
[roll replay](../roll_grants/README.md). FIRST is its unchanged output.
Use a fresh private directory G. Run serially under the registered gate.

    export DUNGEON_RESEARCH_ROOT="$OM" GOLD_REFERENCE="$FIRST"
    unset GOLD_DIAGNOSTIC
    for seed in 17 71; do
      PYTHONHASHSEED=$seed python -m scripts.gold_only "$A" "$G/base-$seed"
    done
    cmp "$G/base-17" "$G/base-71"
    export GOLD_DIAGNOSTIC="$G/base-17"
    for seed in 17 71; do
      PYTHONHASHSEED=$seed python -m scripts.gold_only "$A" "$G/paired-$seed"
    done
    cmp "$G/paired-17" "$G/paired-71"

The archive, parent comparisons, input hashes and patch references are
in plan.json and owned.json. The diagnostic receipts 7fbf080090f76177f22555d6
and 899304edcff2f38057f756f7 agree. Paired receipts 1287286706ec8c0aafaa83f5
and dc9300c2811affa84939fb27 agree. Substituting paired data for the baseline
fails preflight. Require positive exercised roots, never positive gains.
An earlier registration rejected zero gains and was corrected in OM #439.

## What changed

279 attack probes stopped at attack ownership and 17 at unsupported input.
That first rejection does not establish what a spell needs. For the four
held ranged spell attacks with a discrete attack owner we checked the
two roles used by Poison Spray. Removing its attack owner stopped its
route. The intact control restored it. The paired run preserved all 42
canonical program hashes. See OM Research/preflight/srd-owned.json.

| SRD page | Held root | What else has to survive |
| --- | --- | --- |
| 115 | Chromatic Orb | Type choice, matching dice, capped leaps and distinct recipients |
| 156 | Produce Flame | Held light and a later repeatable action to hurl |
| 163 | Sorcerous Burst | Type choice, recursive extra dice and a caster-dependent cap |
| 165 | Starry Wisp | Timed light and suppression of invisibility |

Five insertions on a temporary graph added four attack owners and one
ranged role for Produce Flame. Chromatic Orb already had the requested
ranged target. The other two used attack_roll where the proposal used
glossary_spell_attack. We retained both existing meanings on their
respective owners and skipped those two proposals. All four now stopped
at attack growth. That gate requires a supported scaling role. Passing
it alone would not establish the additional effects. No graph edit was
promoted. Never force a match by omitting the extra behavior.

Other close shapes were screened using the original source review and
frozen contracts. Guidance selects a skill while roll_grants requires
both attacks and saves. See Invisibility lacks the bounded touch grant.
Hellish Rebuke has a reaction eligibility proof but no complete reaction
payment and execution. Mass Heal allocates a pool. Greater Invisibility
needs a sustained condition grant. The cone contract in save_condition
expires at the end of the caster’s next turn. These are reasons to
investigate semantics, not experimentally proven impossibilities.
