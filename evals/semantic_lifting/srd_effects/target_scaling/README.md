# H4 · Slot-dependent target ceilings on unchanged Gold

Use DungeonOverMind #346 at 981d8990, OM and M32 as in
[revision 34](../reaction_eligibility/README.md). From RulesIngestion run

    export DUNGEON_RESEARCH_ROOT="$OM"
    PYTHONHASHSEED=17 python -m scripts.target_scaling ARCHIVE FRESH_FILE

Keep the output private. The prior runner exposes its already constructed
graph to this comparison. The archive, Gold patches and evidence remain
unchanged. The preflight pins input files. Use the reviewed git revision
for runner code. No inference or runtime admission.

## What transferred

Read one unambiguous base count, base slot and increment from the spell
and its owned rules, with the linked higher-slot policy for this casting.
For each legal slot add the increment once per level above the base.
The audit merges fields across nodes. Looking only on an effect would
miss the base on the Blindness/Deafness root. Splitting by spell name is
unnecessary. The seven known examples are scoring controls, not a blind
holdout. Each increment is one, so these data alone do not test larger
increments.

| Unedited roots | Slots | Maximum targets |
| --- | --- | --- |
| Bane, Bless | 1–9 | 3–11 |
| Jump, Longstrider | 1–9 | 1–9 |
| Blindness/Deafness, Invisibility, Spider Climb | 2–9 | 1–8 |

The audit listed 15 increments. The other eight lacked explicit base
counts in the inventory. Six first fail that check. Charm Monster and
Animal Friendship first fail evidence checks on the root and damage-end
rule respectively. Do not silently assume a single target or weaken
support checks. Node support is not independent proof of every value.

Pilot 11900a6b85d1877cf1b292d8 had 156 rejections. Added exact sequence,
competing ownership, policy omission and duplicate provider checks.
Receipts 06881068ba89e119770880a6 and 9148b934bed5b48c32f6a507 (seeds 17
and 71) matched byte for byte. All 60 counts, seven renamed projections
and 174 negative checks passed. The revision 34 graph digest, all 339
route hashes, 81 omissions, 339 opaque controls and both reaction windows
were unchanged. Zero additional complete casts.

Use a ceiling only after checking slot availability, recipient eligibility
and the effect itself. Longstrider is a useful next consumer because its
existing fields also describe the speed change and touch. Check duration,
stacking, speed ownership and expiry before enabling it in Combat.
