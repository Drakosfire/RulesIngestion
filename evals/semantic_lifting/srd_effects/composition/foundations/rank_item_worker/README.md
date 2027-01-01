# Observed item modifiers

[Registration](https://github.com/Drakosfire/DungeonOverMind/pull/934) ·
[Compiled grants](../rank_item_modifiers/README.md) ·
[Single catalog](../../../catalog.csv)

### Goal

Test the installed item port against an actor, an observed active set
and a fresh property basis. Preserve copy identity and earlier evidence.
Never add a bonus twice. Develop with the cloak and freeze the evaluator.
Replay all 257 other headings. Cover inactive guards, incomplete facts,
reordered sources, conflicts, restoration and imported scores. Live
admission and effects on other actions need separate verification.

### Findings

[RulesEngine #150](https://github.com/Drakosfire/RulesEngine/pull/150)
rechecks the recipient and capacity before evaluating use. The host
supplies an observed complete set and separate property bases.
Every property carries the exact identities already included, even
when that list is explicitly empty.

| Probe | Result |
| --- | --- |
| Cloak first, then the other 257 headings | 4 supported, 254 deliberately withheld |
| Each missing condition | 6 withheld, including both negative guards |
| Each contradicted condition | 6 inactive |
| Pairs and triples | All 10 reproduced in reverse input order |
| Four together on the level-one Fighter | Over capacity in both orders |
| Remove each copy, restore from fresh basis | 4 restored |
| Replay | 294 single-heading answers identical across worker restarts |

The seven changes cover AC, ability checks and saving throws. A cloak
and ring contribute separately. Two copies of the same definition
exceed the active-copy limit even when both are individually marked
active. Unknown use blocks its affected properties. A missing or
stale basis withholds the affected total. Unsupported sources block
the entire calculation, because their affected properties are unknown.
An included amount can be retained but cannot be added twice.

The old Attack evidence differed between the installed and reconstructed
bundles. The packager compares previous bindings and program bodies,
keeps their installed evidence intact, and appends only newly compiled
entries with a digest over owner, program and proof. This checks internal
consistency. Artifact trust still belongs to the installation. Earlier
174 program bodies matched. No client may supply executable adjustments.

The worker operates on observations, not a declaration that a past
report still applies. A dated list alone must not change sheet AC.
The single catalog records the four results as evidence. This comparison
does not prove live use, new sheet authoring or downstream roll behavior.

### Reproduce

Follow the [compiler setup](../rank_item_modifiers/README.md). Use
DungeonOverMind 675912a0 and RulesEngine 1cdf66a4. Set PWEB to the full
revision for its baseline 12b844c, PWDATA to the compiler output,
PNF to the relative rank_item_modifiers path and PWI to the original
catalog at bd31de64. Build the attacks binary offline from the pinned
engine with controls enabled and set IRBIN to that executable. The
bundle uses the local Buddy artifact directory from 0d38a11a.

```sh
for seed in 17 93
do
  PYTHONHASHSEED=$seed python3 -B -m evals.semantic_lifting.srd_effects.composition.foundations.rank_item_worker.study "$ZZ/itemWorkerA$seed" || exit 1
  cmp "$ZZ/itemWorkerA$seed/summary.json" "$F/rank_item_worker/summary.json" || exit 1
done
```

Offline receipts a991d630350ebf6294169c84 and 3333b01be64b86251f64c895.
The second run reverses the remaining heading order. No inference.
