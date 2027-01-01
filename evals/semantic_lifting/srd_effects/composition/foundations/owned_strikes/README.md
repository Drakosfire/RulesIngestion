# Owned strike profiles

[Registration](https://github.com/Drakosfire/DungeonOverMind/pull/946) ·
[Printed comparison](../printed_attacks/README.md) ·
[Single catalog](../../../catalog.csv)

### Goal

Derive independently granted attacks from the statblock's own reviewed
relationships. Establish melee and ranged controls with the Skeleton.
Freeze the compiler, worker and Buddy. Attempt all other simple lines
through Gold changes, preserve the other 254 holds, and compare earlier
programs after reopening the full projection. Count compiled profiles
separately from worker and live proof.

### Result

The two controls compiled. **167 of the other 173 simple lines transferred
on frozen code**. All 169 profiles belong to 152 owners. 134 are melee,
23 ranged and 12 offer either. 155 have a printed average and a roll,
14 only a fixed value. The average is an alternative to rolling.
A fixed amount has no dice to multiply on a critical. The runtime still
needs to prove both choices and keep the printed offset separate.

The graph needed editorial work. Four entries supplied all numeric
groups in the direct field shape and needed only an explicit mode in
addition to the shared links. The other 165 needed at least one new
or normalized field. These are manually reviewed facts. A transfer
counts the absence of a software change, never automatic extraction.
A typed profile is insufficient to certify the rest of its owner.
Five headings require forms and one requires recharge. 96 two-part
attacks and 158 other contexts remain outside this comparison.

### Review map

1. [Shared relationships](roles.json) identify the existing grant,
   payment, target, hit, critical and damage policy providers. The
   [controls](control.json) contain only the physical markers and
   delivery choices. [Gold projection](overlay.py) joins each supported
   relationship to the individual witness and its citations.
2. [Common compiler](../../../../../../semantic_lifting/owned_strikes.py)
   consumes the roles and typed facts through the offer port.
   It binds the review to source evidence, backing records, links,
   quantities and ownership. New or changed terms need a new review.
   No name inspection, player inventory, slot, or fabricated ability.
3. [Reviewed terms](transfer.json) supply the remaining source values.
   [Limits](limits.json) preserve the six heading qualifications.
   The [runner](study.py) checks the freeze before [transfer](transfer.py).
   It checks printed agreement offline, prior fields, owner, graph round
   trip and all previous programs. The profile index remains local.
   The [receipt](summary.json) contains only digests and counts with the
   unresolved positions. No installed release or worker changed.

### Corrections

The first parity check used 174 earlier bodies. The input also carried
four equipment contributions. Pinning the preceding equipment bundle
expanded the comparison to 178. All 178 remained byte-identical.
Control receipt f88cc47f6e4082549a321aff froze the compiler, roles,
overlay and controls. Both controls rejected seven alterations apiece.

Receipts a47e43dbb8c3816d2a447d0c and ac8203a963570d45f3bbe509
produced 168 profiles. A damage amount indexed by damage type omitted
its roll in Gold. [The correction](revisions.json) retains the old
fact, requires matching type, amount and evidence, and adds the
missing expression for the Sprite's Needle Sword. Final receipts
4e119328162dcfda2baafca6 and fc644fbd889858875e1ba3b4 reproduce all
168 earlier profiles including their proofs and add exactly one.

### Reproduce

Use the environment of the [printed audit](../printed_attacks/README.md)
with NSA pointing to its printedC17 directory. Use DungeonOverMind
6dfb6b67 or a successor preserving the registration and the same two
downstream checkouts. Use unused private output paths on Projects.

```sh
export NSBUD=887ad5d0bc819e2557762637f981ab016df15998
export NSI="$ZZ/pre-strike.csv" NSA="$ZZ/printedC17"
git show e5a1fb12:evals/semantic_lifting/srd_effects/catalog.csv > "$NSI"
for seed in 17 93
do
  PYTHONHASHSEED=$seed python3 -B -m evals.semantic_lifting.srd_effects.composition.foundations.owned_strikes.study "$ZZ/strikesD$seed" || exit 1
  cmp "$ZZ/strikesD$seed/summary.json" "$F/owned_strikes/summary.json" || exit 1
done
cmp "$ZZ/strikesD17/projection.gold" "$ZZ/strikesD93/projection.gold"
cmp "$ZZ/strikesD17/profiles.json" "$ZZ/strikesD93/profiles.json"
```

Keep profile proofs and private projections separate from public
fixtures. Public synthetic tests use independent actor and rule IDs,
a different natural threshold, pool cost, multiplier and damage type.
They exercise compilation only.
