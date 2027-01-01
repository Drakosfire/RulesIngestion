# Conditional equipment contributions

[Registration](https://github.com/Drakosfire/DungeonOverMind/pull/933) ·
[Prior decision](../rank_bond_replay/README.md) ·
[Single catalog](../../../catalog.csv)

### Goal

Start with the Cloak of Protection. Compile its item use requirements
and flat adjustments independently of spell activation. Freeze the
compiler and check the Ring of Protection, Stone of Good Luck, Bracers
of Defense and every other heading. Preserve every affected property,
guard, amount and source. Reopen the published Gold artifact, reproduce
the terms and reject incomplete evidence. Hold everything outside the
reviewed semantics. Preserve the 174 existing program bodies.
An identified item, possession and an attunement report are separate
facts. None establishes whether a character wears an item, uses a
shield, or has a bonus in an imported score already.

### Result

One control and three transfers compiled into the existing item port.
The graph supplies seven signed changes to three properties. No item
name, spell casting decision or character is part of the evaluator input.

| SRD 5.2.1 | Required in addition to attunement | Contribution |
| --- | --- | --- |
| Cloak of Protection p. 216 | worn | AC +1 and saves +1 |
| Ring of Protection p. 238 | worn | AC +1 and saves +1 |
| Bracers of Defense p. 214 | worn, no armor worn and no shield in use | AC +2 |
| Stone of Good Luck p. 248 | on person | ability checks +1 and saves +1 |

The graph previously had some concept mentions, including attunement.
A mention did not say what to add or under what conditions. The ring
lacked an AC link and the stone lacked a check link. The reviewed edges
now carry the property and amount, required observations and their
polarity. The owner keeps its heading and passage references. The review
seal binds those facts together, including the requirement and recipient.
Changing the signed terms requires a new review against the passage.

Both runs joined all 258 catalog headings to the released item programs.
The 254 without a complete reviewed grant stayed out. This is an admission
check, not a claim that all 254 need new mechanics. Among related passages,
rarity changes the amount for magic armor, a ranged attack qualifies the
Arrow-Catching Shield, and the Gloves of Thievery affect a particular
check. The Robe of Stars and Scarab of Protection also have independent
clauses. A partial match cannot establish complete execution.

Reopening the published graph reproduced every new program and proof.
54 deletions and changes to role, amount, condition, requirement, recipient
or evidence withheld the affected contribution. All 174 previous program
bodies and the installed lifecycle with 140 bindings matched. Comparing
the candidate bundle with Buddy separately showed identical earlier item
bindings and program bodies but different proof bytes for the Attack
action. Preserve installed evidence for unchanged actions when packaging.
The single catalog adds only four evidence notes. There is no new live
or execution credit.

### Reproduce

Use the [dated setup](../rank_bond_replay/README.md) with DungeonOverMind
b6a3dabb, RulesEngine 12b844c and Buddy 0d38a11a. Set JAF to the relative
path to rank_bond_replay, PNI to the unmodified catalog from 9fdcf34,
and SRD to the pinned source PDF. Retain the preceding LXD projection
and IVF path. Use fresh output paths on Projects.

```sh
for seed in 17 93
do
  PYTHONHASHSEED=$seed python3 -B -m evals.semantic_lifting.srd_effects.composition.foundations.rank_item_modifiers.study "$ZZ/itemBonusA$seed" || exit 1
  cmp "$ZZ/itemBonusA$seed/summary.json" "$F/rank_item_modifiers/summary.json" || exit 1
done
```

Receipts a77570a1e1d3e3cf2239daeb and dff453abf2eb476b56ad972f.
Both runs were offline. The second reversed transfer traversal. The
compiler was frozen after the cloak. The three additional claims were
manually reviewed against their existing evidence. Neither evidence
selection nor semantic discovery was automated.

The next decision belongs to RulesEngine. Resolve known active copies
across unrelated sources, require the relevant observations and an
explicit basis for each affected total. A missing negative observation
cannot stand for false. Keep unknown, inapplicable and already included
distinct. Recompute from the original basis after removal or Undo.
