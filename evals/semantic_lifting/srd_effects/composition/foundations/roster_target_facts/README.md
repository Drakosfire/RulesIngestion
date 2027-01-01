# Target observations travel with the verified definition

[Registration](https://github.com/Drakosfire/DungeonOverMind/pull/994) ·
[Prior installation](../conditional_hit_roster/README.md) · [Catalog](../../../catalog.csv)

The starting-value witness already identifies the owner. Place the
reviewed facts there and carry them alongside the actor cards in the
same pinned roster. Do not change older permissions or match a name.
Only three of the earlier 234 owners had native size facts. Verify
existing native numbers, including walking speed within a speed object.

The two controls are Wolf and Water Elemental. The other 244 transferred
with the same checks. 217 have one printed size and 29 allow both Medium
and Small. Reading only the first word silently loses a choice. Seven
headers list Prone immunity, including Water Elemental. These are base
facts. Preserve the alternatives and require observation of any
outcome-changing choice. Do not assume an unbound target has no immunity.

Values are finite reviewed inputs keyed by physical heading. Verification
checks the source pin, column order, title boundary, complete AC to CR
header, speed label, exact size phrase and wrapped immunity field.
A missing CR cannot prove a negative. Reopen the projected graph and
verify each observation against the bound header digest. Per owner, change
speed, immunity, size, cut the header short, duplicate it and change owner.
All 1,476 mutations failed. Four earlier releases reproduced, 345 grants
and all 523 compiled programs and holds remained unchanged. The five
installed replay groups matched again. This proves base observations,
not dynamic shape changes or complete monsters.

## Reproduce

Use the [prior environment](../conditional_hit_roster/README.md) with
DungeonOverMind 437e2f4e and CGOUT set to that private installation output.

```sh
set -e
for seed in 17 93
do
 PYTHONHASHSEED=$seed python3 -B -m evals.semantic_lifting.srd_effects.composition.foundations.roster_target_facts.study "$ZZ/targetFacts$seed"
 cmp "$F/roster_target_facts/summary.json" "$ZZ/targetFacts$seed/summary.json"
done
cmp "$ZZ/targetFacts17/projection.gold" "$ZZ/targetFacts93/projection.gold"
bundle="$ZZ/target-facts-bundle"
cp -a "$FCR/apps/live_control_server/services/attack_bundle" "$bundle"
cp "$ZZ/targetFacts17/owned_attacks.json" "$bundle/"
sha256sum "$bundle/owned_attacks.json" | cut -d' ' -f1 > "$bundle/owned_attacks.sha256"
python3 -B -m evals.semantic_lifting.srd_effects.composition.foundations.roster_target_facts.verify_install "$NWTARGET/debug/attacks" "$bundle"
```

Receipts 95f6a6fd1d7b5e02b72c2232 and a0110a3814adb2c1b814d284.
