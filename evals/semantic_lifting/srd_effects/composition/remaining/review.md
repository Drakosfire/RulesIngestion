# Mechanical requirements by spell

Each label counts a reviewed requirement once per spell. Some are already supported in isolation. Counts overlap and cannot predict complete unlocks. The [catalog](catalog.csv) includes the remaining obligations in each case.

| Requirement | Spells | Affected identities |
|---|---:|---|
| rolls | 13 | Charm Person, Faerie Fire, Protection from Evil and Good, Blur, Protection from Poison, Shining Smite, Warding Bond, Beacon of Hope, Charm Monster, Phantasmal Killer, Dispel Evil and Good, Holy Aura, Foresight |
| save-grant | 11 | Animal Friendship, Charm Person, Faerie Fire, Blindness/Deafness, Calm Emotions, Hypnotic Pattern, Charm Monster, Phantasmal Killer, Holy Aura, Sunburst, Weird |
| area | 6 | Faerie Fire, Calm Emotions, Hypnotic Pattern, Holy Aura, Sunburst, Weird |
| recovery | 6 | Prayer of Healing, Beacon of Hope, Vampiric Touch, Regenerate, Mass Heal, Power Word Heal |
| retry | 6 | Searing Smite, Blindness/Deafness, Phantasmal Killer, Power Word Stun, Sunburst, Weird |
| scale | 6 | Animal Friendship, Charm Person, Heroism, Blindness/Deafness, Charm Monster, Freedom of Movement |
| action | 5 | Hypnotic Pattern, Vampiric Touch, Freedom of Movement, Dispel Evil and Good, Power Word Heal |
| choice | 5 | Blindness/Deafness, Calm Emotions, Protection from Energy, Fire Shield, Dispel Evil and Good |
| harm | 5 | Animal Friendship, Charm Person, Calm Emotions, Hypnotic Pattern, Charm Monster |
| repeat | 5 | Heroism, Searing Smite, Phantasmal Killer, Regenerate, Weird |
| resistance | 5 | Protection from Poison, Warding Bond, Protection from Energy, Fire Shield, Stoneskin |
| self | 5 | Blur, Vampiric Touch, Fire Shield, Dispel Evil and Good, Holy Aura |
| charm | 4 | Animal Friendship, Charm Person, Hypnotic Pattern, Charm Monster |
| cleanse | 4 | Protection from Poison, Dispel Evil and Good, Mass Heal, Power Word Heal |
| immunity | 4 | Heroism, Protection from Evil and Good, Calm Emotions, Freedom of Movement |
| material | 4 | Protection from Evil and Good, Warding Bond, Stoneskin, Holy Aura |
| type | 4 | Divine Smite, Protection from Evil and Good, Dispel Evil and Good, Holy Aura |
| attitude | 3 | Charm Person, Calm Emotions, Charm Monster |
| extended | 3 | Prayer of Healing, Regenerate, Foresight |
| light | 3 | Faerie Fire, Shining Smite, Fire Shield |
| movement | 3 | Hypnotic Pattern, Freedom of Movement, Power Word Stun |
| post-hit | 3 | Divine Smite, Searing Smite, Shining Smite |
| sensory | 3 | Blindness/Deafness, Holy Aura, Sunburst |
| world | 3 | Dispel Evil and Good, Disintegrate, Regenerate |
| exception | 2 | Shield, Blur |
| linked-result | 2 | Vampiric Touch, Disintegrate |
| recast | 2 | Warding Bond, Foresight |
| retaliation | 2 | Fire Shield, Holy Aura |
| reveal | 2 | Faerie Fire, Shining Smite |
| suppression | 2 | Calm Emotions, Sunburst |
| threshold | 2 | Power Word Stun, Power Word Kill |
| budget | 1 | Mass Heal |
| death | 1 | Power Word Kill |
| fear | 1 | Weird |
| healing-rule | 1 | Beacon of Hope |
| interrupt | 1 | Shield |
| link | 1 | Warding Bond |
| object | 1 | Disintegrate |
| rest | 1 | Prayer of Healing |
| stun | 1 | Power Word Stun |

## Pairs appearing together at least three times

| Pair | Spells | Affected identities |
|---|---:|---|
| area + save-grant | 6 | Faerie Fire, Calm Emotions, Hypnotic Pattern, Holy Aura, Sunburst, Weird |
| harm + save-grant | 5 | Animal Friendship, Charm Person, Calm Emotions, Hypnotic Pattern, Charm Monster |
| rolls + save-grant | 5 | Charm Person, Faerie Fire, Charm Monster, Phantasmal Killer, Holy Aura |
| charm + harm | 4 | Animal Friendship, Charm Person, Hypnotic Pattern, Charm Monster |
| charm + save-grant | 4 | Animal Friendship, Charm Person, Hypnotic Pattern, Charm Monster |
| retry + save-grant | 4 | Blindness/Deafness, Phantasmal Killer, Sunburst, Weird |
| save-grant + scale | 4 | Animal Friendship, Charm Person, Blindness/Deafness, Charm Monster |
| attitude + harm | 3 | Charm Person, Calm Emotions, Charm Monster |
| attitude + save-grant | 3 | Charm Person, Calm Emotions, Charm Monster |
| charm + scale | 3 | Animal Friendship, Charm Person, Charm Monster |
| harm + scale | 3 | Animal Friendship, Charm Person, Charm Monster |
| material + rolls | 3 | Protection from Evil and Good, Warding Bond, Holy Aura |
| repeat + retry | 3 | Searing Smite, Phantasmal Killer, Weird |
| rolls + self | 3 | Blur, Dispel Evil and Good, Holy Aura |
| rolls + type | 3 | Protection from Evil and Good, Dispel Evil and Good, Holy Aura |
| save-grant + sensory | 3 | Blindness/Deafness, Holy Aura, Sunburst |

## Full review

A, B and C give the observed first rejection. The behavior columns are a source review. See [trial design and interpretation](README.md) for the boundary.

### Animal Friendship

SRD 107 108 · Level 1 · Action · 30 feet · 24 hours · V, S, M (a morsel of food)

**Existing pieces** · Wisdom save, finite lifetime, slot ceiling

One visible Beast plus one per slot over 1. Failed save binds Charmed to this caster for 24 hours. Enforce charm prohibitions and social advantage. End on damage to the subject by caster or ally, not the subject dealing damage. Review multi-target release scope.

**First stops** · A `incomplete ownership` → B `unsupported spell_animal_friendship_damage_end` → C `unknown consequence`

**Fields added in C** · `effect_partial.base_targets`

Reconciled physical anchors in C · 3

**Target counts** · A unsupported spell_animal_friendship_damage_end → B unsupported spell_animal_friendship_damage_end → C levels 1-9 allow 1-9

### Charm Person

SRD 115 · Level 1 · Action · 30 feet · 1 hour · V, S

**Existing pieces** · Wisdom save, duration, slot ceiling

One visible Humanoid plus one per slot over 1. Grant save advantage if fighting the caster or allies. Failure binds Charmed and Friendly to caster. Enforce charm benefits and restrictions, break on caster-side damage, retain knowledge of charm when the spell ends.

**First stops** · A `incomplete ownership` → B `grant reach` → C `grant reach`

**Fields added in C** · `effect.base_targets effect.requires_visible`

**Target counts** · A missing base_targets → B missing base_targets → C levels 1-9 allow 1-9

### Divine Smite

SRD 125 · Level 1 · Bonus Action, which you take immediately after hitting a target with a Melee weapon or an Unarmed Strike · Self · Instantaneous · V

**Existing pieces** · Hit outcome, typed dice and allocation

Open Bonus Action immediately on a melee weapon or unarmed hit. Attach 2d8 Radiant to that attack plus 1d8 per slot over 1. Apply one more die against Fiends or Undead. Keep the original hit, critical context and one payment without generating another attack.

**First stops** · A `incomplete ownership` → B `trigger terms` → C `trigger terms`

**Fields added in C** · `damage.base_slot damage.damage_type damage.extra_d8_per_slot`

### Faerie Fire

SRD 129 · Level 1 · Action · 60 feet · Concentration, up to 1 minute · V

**Existing pieces** · Area membership, Dexterity save, sight test

Choose color in a 20-foot cube. Outline all objects and failed-save creatures. Sustain 10-foot dim light and incoming advantage only for attackers who see the target. Suppress benefits of Invisible while outlined without deleting the underlying grant. Release all clauses on expiry or concentration loss.

**First stops** · A `incomplete ownership` → B `grant roles` → C `grant roles`

**Fields added in C** · `outline.base_slot outline.objects_automatic`

### Heroism

SRD 140 · Level 1 · Action · Touch · Concentration, up to 1 minute · V, S

**Existing pieces** · Slot ceiling, temporary HP replacement and turn clock

One willing touched creature plus one per higher slot. At each recipient start offer temporary HP equal to the caster's spellcasting modifier. Never stack the buffer. Block Frightened for the grant lifetime. Stop refresh on release and distinguish an existing buffer from the source that offered it.

**First stops** · A `incomplete ownership` → B `grant roles` → C `grant roles`

**Fields added in C** · `effect.base_targets effect.extra_targets_per_slot effect.requires_willing effect.temporary_hp_source`

**Target counts** · A missing extra_targets_per_slot → B missing extra_targets_per_slot → C levels 1-9 allow 1-9

### Protection from Evil and Good

SRD 157 · Level 1 · Action · Touch · Concentration up to 10 minutes · V, S, M (a flask of Holy Water worth 25+ GP, which the spell consumes)

**Existing pieces** · Touch, duration and attack and save modifiers

Consume holy water worth at least 25 GP. One willing subject. Scope attack disadvantage to Aberrations, Celestials, Elementals, Fey, Fiends and Undead. Block new possession, Charmed and Frightened from those sources. Give advantage on new saves against existing effects without curing them or inventing a save.

**First stops** · A `incomplete ownership` → B `grant roles` → C `grant roles`

**Fields added in C** · `effect.requires_willing effect.requires_touch effect.consumed_gp_minimum`

### Searing Smite

SRD 160 · Level 1 · Bonus Action, which you take immediately after hitting a target with a Melee weapon or an Unarmed Strike · Self · 1 minute · V

**Existing pieces** · Hit, damage allocation, save and recurring tick

Bind Bonus Action to melee weapon or unarmed hit. Add 1d6 Fire on hit and at each target start. Increase both by 1d6 per slot over 1. Deal damage before the Constitution save. Success ends the effect, failure continues within the fixed minute. No concentration dependency.

**First stops** · A `incomplete ownership` → B `trigger terms` → C `trigger terms`

**Fields added in C** · `effect.save effect.base_d6 effect.extra_d6_per_slot`

### Shield

SRD 161 162 · Level 1 · Reaction, which you take when you are hit by an attack roll or targeted by the Magic Missile spell · Self · 1 round · V, S

**Existing pieces** · Reaction eligibility, derived AC, attack resolution

Open on being hit by an attack roll or targeted by Magic Missile. Apply +5 AC to the pending hit and through the start boundary of the caster's next turn. Re-evaluate the triggering attack before committing it. Prevent Magic Missile damage during the window even without a hit roll.

**First stops** · A `incomplete ownership` → B `trigger terms` → C `trigger terms`

**Fields added in C** · `effect.recipient`

Reconciled physical anchors in C · 2

### Blindness/Deafness

SRD 113 · Level 2 · Action · 120 feet · 1 minute · V

**Existing pieces** · Proven slot ceiling, saves, turn-end retry

One visible creature plus one per slot over 2. Choose Blinded or Deafened on failed Constitution save. Effects run for a minute without concentration. Implement the chosen sensory penalties, including attack modifiers for blindness. Retry at each affected turn end and release only that target on success. No paralysis side effects.

**First stops** · A `incomplete ownership` → B `range conflict` → C `save terms`

**Fields added in C** · `effect.range_feet`

**Target counts** · A levels 2-9 allow 1-8 → B levels 2-9 allow 1-8 → C levels 2-9 allow 1-8

### Blur

SRD 114 · Level 2 · Action · Self · Concentration, up to 1 minute · V

**Existing pieces** · Lifetime, incoming disadvantage, sight facts

Self grant. Bind only incoming attacks against caster to disadvantage until release. Bypass for attackers perceiving via Blindsight or Truesight. Do not confer concealment or outgoing advantage.

**First stops** · A `incomplete ownership` → B `range` → C `range`

**Fields added in C** · `effect.recipient effect.ends`

### Calm Emotions

SRD 114 · Level 2 · Action · 60 feet · Concentration, up to 1 minute · V, S

**Existing pieces** · Area, Charisma save, timed grant

Humanoids in a 20-foot radius. Choose per failed save between immunity with suppression of existing Charmed and Frightened or temporary indifference to chosen hostiles. Retain suppressed sources and restore only still-valid ones. End indifference on damage received or witnessing allies damaged and restore attitude on release.

**First stops** · A `incomplete ownership` → B `unknown consequence` → C `unknown consequence`

**Fields added in C** · `target.base_slot target.choice_per_recipient`

### Prayer of Healing

SRD 154 · Level 2 · 10 minutes · 30 feet · Instantaneous · V

**Existing pieces** · Healing dice, capped HP, multiple recipients

Choose up to five who stay in range during ten minutes. Apply Short Rest benefits and 2d8 healing plus 1d8 per slot over 2. Track continuous eligibility, rest consequences and lock each beneficiary out until its Long Rest.

**First stops** · A `incomplete ownership` → B `trigger terms` → C `trigger terms`

**Fields added in C** · `effect.range_feet effect.continuous_range`

### Protection from Poison

SRD 157 · Level 2 · Action · Touch · 1 hour · V, S

**Existing pieces** · Condition removal, advantage, damage mitigation

Touch one creature. Immediately remove Poisoned, then maintain Poison resistance for an hour even if no condition was removed. Grant advantage only on saves to avoid or end Poisoned. Remove only these defenses on expiry.

**First stops** · A `incomplete ownership` → B `missing mechanics` → C `grant roles`

**Fields added in C** · `effect.conditions_ended effect.resistance effect.save_advantage`

### Shining Smite

SRD 162 · Level 2 · Bonus Action, which you take immediately after hitting a creature with a Melee weapon or an Unarmed Strike · Self · Concentration, up to 1 minute · V

**Existing pieces** · Hit and scaled damage, concentration clock

After a melee weapon or unarmed hit on a creature use the Bonus Action. Add 2d6 Radiant plus 1d6 per slot over 2, then sustain bright light for 5 feet. Give incoming advantage and deny Invisible benefits for the duration. Do not apply Faerie Fire's extra sight test.

**First stops** · A `incomplete ownership` → B `trigger terms` → C `trigger terms`

**Fields added in C** · `effect.base_slot effect.base_radiant_d6 effect.extra_radiant_d6_per_slot effect.bright_feet effect.blocks_invisible_benefits effect.attack_modifier`

### Warding Bond

SRD 173 · Level 2 · Action · Touch · 1 hour · V, S, M (a pair of platinum rings worth 50+ GP each, which you and the target must wear for the duration)

**Existing pieces** · AC bonus, save adjustment, damage allocation

Another willing touched subject. Require both 50+ GP rings worn throughout. Within 60 feet add 1 to AC and saves and grant all resistances. Forward each damage amount taken to caster exactly once. Release on caster zero HP, separation beyond 60 feet or recasting on either linked creature.

**First stops** · A `incomplete ownership` → B `grant roles` → C `grant roles`

**Fields added in C** · `effect.requires_willing effect.resistance effect.forward_damage_taken end.end_events`

### Beacon of Hope

SRD 112 · Level 3 · Action · 30 feet · Concentration, up to 1 minute · V, S

**Existing pieces** · Lifetime, multi-selection, save and healing paths

Choose any number in range. Grant advantage for Wisdom saves and death saves only. Maximize future healing from any source for affected targets until release, respecting HP caps.

**First stops** · A `incomplete ownership` → B `grant roles` → C `grant roles`

**Fields added in C** · `effect.recipients`

### Hypnotic Pattern

SRD 141 · Level 3 · Action · 120 feet · Concentration, up to 1 minute · S, M (a pinch of confetti)

**Existing pieces** · Area, Wisdom save, Incapacitated and concentration consequences

Momentary 30-foot cube. Only viewers save. Failed save binds Charmed, with Incapacitated and Speed 0 only while Charmed. Apply dependent condition consequences, including concentration loss. End only this recipient on any damage received or another actor's shake action.

**First stops** · A `incomplete ownership` → B `grant roles` → C `grant roles`

**Fields added in C** · `effect.visible_pattern_required effect.failed_condition effect.while_charmed`

### Protection from Energy

SRD 157 · Level 3 · Action · Touch · Concentration, up to 1 hour · V, S

**Existing pieces** · Touch, duration, damage allocation

One willing creature. Select exactly one of Acid, Cold, Fire, Lightning or Thunder at cast. Publish the chosen resistance into subsequent damage calculations. Remove only that source on expiry or concentration loss.

**First stops** · A `incomplete ownership` → B `missing mechanics` → C `grant roles`

**Fields added in C** · `effect.requires_touch effect.requires_willing effect.choose_one_resistance`

### Vampiric Touch

SRD 171 · Level 3 · Action · Self · Concentration, up to 1 minute · V, S

**Existing pieces** · Attack, mitigation, duration and recovery

Melee spell attack within reach. Deal 3d6 Necrotic plus 1d6 per slot over 3. On hit heal caster for half the actual Necrotic damage dealt. Enable another attack as a Magic action on each later turn against the same or a new target. No extra slot. Disable on release.

**First stops** · A `incomplete ownership` → B `range` → C `range`

**Fields added in C** · `effect.damage_type effect.base_d6 effect.extra_d6_per_slot`

### Charm Monster

SRD 114 115 · Level 4 · Action · 30 feet · 1 hour · V, S

**Existing pieces** · Wisdom save, duration and slot ceiling

One visible creature plus one per slot over 4. Advantage if fighting caster or allies. Failure binds Charmed and Friendly to caster without a Humanoid restriction. Enforce charm consequences and end on caster-side damage. Retain awareness of the charm at spell end.

**First stops** · A `unsupported spell_charm_monster` → B `unsupported spell_charm_monster` → C `grant reach`

**Fields added in C** · `effect.base_targets effect.requires_visible`

Reconciled physical anchors in C · 2

**Target counts** · A unsupported spell_charm_monster → B unsupported spell_charm_monster → C levels 4-9 allow 1-6

### Fire Shield

SRD 132 · Level 4 · Action · Self · 10 minutes · V, S, M (a bit of phosphorus or a firefly)

**Existing pieces** · Self duration, resistance and damage dice

Choose warm for Cold resistance and Fire retaliation or chill for Fire resistance and Cold retaliation. Emit 10 feet bright and 10 additional dim light. Every melee attack roll hit against caster from within 5 feet triggers 2d8 against the attacker in the paired type. Release together.

**First stops** · A `incomplete ownership` → B `range` → C `range`

**Fields added in C** · `retaliation.trigger`

### Freedom of Movement

SRD 134 · Level 4 · Action · Touch · 1 hour · V, S, M (a leather strap)

**Existing pieces** · Speed, duration and slot ceiling

One willing touch plus one per slot over 4. Ignore Difficult Terrain. Give Swim Speed equal to current Speed. Prevent magical Speed reduction, Paralyzed and Restrained. Keep nonmagical effects distinct. Allow spending 5 feet of movement to escape nonmagical restraints including grapple automatically.

**First stops** · A `incomplete ownership` → B `unknown consequence` → C `unknown consequence`

**Fields added in C** · `effect.base_targets effect.requires_willing`

**Target counts** · A missing base_targets → B missing base_targets → C levels 4-9 allow 1-6

### Phantasmal Killer

SRD 152 · Level 4 · Action · 120 feet · Concentration, up to 1 minute · V, S

**Existing pieces** · Wisdom save, half damage, timed retry

One visible target. Only it sees the illusion. Initial failure deals 4d10 Psychic plus 1d10 per slot over 4 and penalizes checks and attacks. Initial success deals half and ends. At each target turn end, failed Wisdom save repeats full scaled damage. Success ends without repeating half damage. Clear penalties on release.

**First stops** · A `incomplete ownership` → B `range conflict` → C `save terms`

**Fields added in C** · `effect.range_feet effect.save effect.base_d10 effect.extra_d10_per_slot`

### Stoneskin

SRD 165 · Level 4 · Action · Touch · Concentration, up to 1 hour · V, S, M (diamond dust worth 100+ GP, which the spell consumes)

**Existing pieces** · Touch, concentration and damage allocation

Consume diamond dust worth at least 100 GP. One willing creature gains Bludgeoning, Piercing and Slashing resistance together. Install and withdraw the three defenses under one source. Preserve overlapping resistance without multiplying it.

**First stops** · A `incomplete ownership` → B `missing mechanics` → C `grant roles`

**Fields added in C** · `effect.requires_willing effect.requires_touch effect.resistance effect.consumed_gp_minimum`

### Dispel Evil and Good

SRD 124 · Level 5 · Action · Self · Concentration, up to 1 minute · V, S, M (powdered silver and iron)

**Existing pieces** · Self duration, attack adjustment, condition removal and Charisma save

Protect caster from Celestial, Elemental, Fey, Fiend and Undead attacks with disadvantage. End early with either Magic action. Touch removes possession, Charmed and Frightened from those types. Alternatively dismiss a visible eligible creature within 5 feet on failed save only if away from home. Resolve home plane including Feywild for Fey and Shadowfell for Undead.

**First stops** · A `incomplete ownership` → B `range` → C `range`

**Fields added in C** · `ward.recipient`

### Disintegrate

SRD 124 · Level 6 · Action · 60 feet · Instantaneous · V, S, M (a lodestone and dust)

**Existing pieces** · Dexterity save, damage allocation and zero HP

Visible creature fails for 10d6 + 40 Force plus 3d6 per slot over 6. On reaching zero from this damage destroy creature and nonmagical worn and carried gear. Revival only by True Resurrection or Wish. Also accept nonmagical objects and magical force. Destroy Large or smaller entirely and only a 10-foot cube of Huge or larger. No creature save on that branch.

**First stops** · A `incomplete ownership` → B `range conflict` → C `unconsumed damage terms`

**Fields added in C** · `creature.range_feet creature.base_slot creature.base_d6 creature.extra_d6_per_slot`

### Regenerate

SRD 158 · Level 7 · 1 minute · Touch · 1 hour · V, S, M (a prayer wheel)

**Existing pieces** · Healing dice, HP cap, turn clock

Cast for a minute. Touch grants 4d8 + 15 HP now and 1 HP at each target start for an hour. Schedule severed part regrowth at two minutes independently of the healing ticks.

**First stops** · A `incomplete ownership` → B `trigger terms` → C `trigger terms`

**Fields added in C** · `effect.base_d8 effect.flat_healing effect.turn_start_healing effect.regrowth_minutes`

### Holy Aura

SRD 141 · Level 8 · Action · Self · Concentration, up to 1 minute · V, S, M (a reliquary worth 1,000+ GP)

**Existing pieces** · Area membership, concentration, saving throws and attack modifiers

Require a 1000+ GP reliquary. Maintain chosen creatures in a 30-foot emanation. Give advantage on all saves and other attackers disadvantage against them. On a melee attack roll hit by Fiend or Undead, require attacker Constitution save or Blind it until end of its next turn. Update membership as actors move.

**First stops** · A `incomplete ownership` → B `range` → C `range`

**Fields added in C** · `effect.trigger effect.material_gp_minimum`

### Power Word Stun

SRD 154 · Level 8 · Action · 60 feet · Instantaneous · V

**Existing pieces** · HP snapshot, Speed and end-turn saves

One visible creature at 150 HP or less is Stunned without an initial save. Otherwise set Speed to 0 until the caster's next turn starts. Apply Stunned consequences including incapacitation, automatic Strength and Dexterity save failure and incoming advantage. Retry Constitution at target end until success even though the cast is instantaneous.

**First stops** · A `incomplete ownership` → B `grant roles` → C `grant reach`

**Fields added in C** · `effect.range_feet effect.requires_visible effect.condition`

### Sunburst

SRD 167 · Level 8 · Action · 150 feet · Instantaneous · V, S, M (a piece of sunstone)

**Existing pieces** · Area, Constitution saves, halved damage and recurring saves

All creatures in 60-foot radius. Deal 12d6 Radiant on failure and Blind for a minute. Success takes half only. Repeat Constitution at each affected turn end to clear that target. Apply blindness consequences separately from damage. Dispel spell-created Darkness in the area regardless of save outcomes.

**First stops** · A `incomplete ownership` → B `range conflict` → C `base dice`

**Fields added in C** · `effect.range_feet effect.base_slot effect.save effect.damage_type effect.radius_feet effect.dispels_spell_darkness`

### Foresight

SRD 134 · Level 9 · 1 minute · Touch · 8 hours · V, S, M (a hummingbird feather)

**Existing pieces** · Touch, duration and roll modifiers

One-minute cast on a willing creature. Give advantage on all its D20 tests and other creatures disadvantage on attacks against it for eight hours. Track modifier direction separately and end the previous grant early when the same caster casts again.

**First stops** · A `incomplete ownership` → B `trigger terms` → C `trigger terms`

**Fields added in C** · `effect.requires_touch effect.requires_willing`

### Mass Heal

SRD 147 · Level 9 · Action · 60 feet · Instantaneous · V, S

**Existing pieces** · Capped healing, recipient sets and condition removal

Divide up to 700 HP across any number of visible creatures in range. Apply each share against its own missing HP. Enforce one shared budget. Clear Blinded, Deafened and Poisoned on healed recipients. Review zero actual recovery at full HP separately.

**First stops** · A `incomplete ownership` → B `unsupported or missing roles: ['condition', 'points_budget', 'range_by_level', 'range_feet', 'removed_conditions', 'requires_not_dead', 'target_hp']` → C `unsupported or missing roles: ['condition', 'conditions_ended', 'points_budget', 'range_by_level', 'range_feet', 'removed_conditions', 'requires_not_dead', 'requires_visibility', 'target_hp']`

**Fields added in C** · `effect.requires_visibility effect.conditions_ended`

### Power Word Heal

SRD 154 · Level 9 · Action · 60 feet · Instantaneous · V

**Existing pieces** · Healing, condition removal and reaction windows

One visible creature recovers to maximum. End Charmed, Frightened, Paralyzed, Poisoned and Stunned regardless of HP deficit. If Prone offer an optional Reaction to stand. Preserve Prone when declined or unavailable.

**First stops** · A `incomplete ownership` → B `unsupported or missing roles: ['condition', 'ends_conditions', 'prone_stand_action', 'range_by_level', 'requires_not_dead', 'target_hp']` → C `unsupported or missing roles: ['condition', 'ends_conditions', 'prone_stand_action', 'range_by_level', 'range_feet', 'requires_not_dead', 'requires_visibility', 'restore_to_maximum', 'target_hp']`

**Fields added in C** · `effect.range_feet effect.requires_visibility effect.restore_to_maximum`

### Power Word Kill

SRD 154 · Level 9 · Action · 60 feet · Instantaneous · V

**Existing pieces** · HP snapshot, death interception and damage allocation

One visible creature at 100 HP or less dies directly. Above 100 deal 12d12 Psychic without a save. Choose from pre-event HP. Emit non-damage death through applicable wards, distinct from lethal damage.

**First stops** · A `incomplete ownership` → B `unknown consequence` → C `unknown consequence`

**Fields added in C** · `effect.range_feet effect.requires_visibility effect.base_d12`

### Weird

SRD 174 · Level 9 · Action · 120 feet · Concentration, up to 1 minute · V, S

**Existing pieces** · Area, Wisdom saves, halved damage and concentration

Choose creatures in a 30-foot radius. Initial failed save takes 10d10 Psychic and grants Frightened. Success takes half only. Apply fear movement and roll penalties relative to its source. At each target end repeat Wisdom save. Failure takes 5d10 Psychic, success ends only this target.

**First stops** · A `incomplete ownership` → B `range conflict` → C `base dice`

**Fields added in C** · `effect.range_feet effect.base_slot effect.save effect.damage_type effect.success_divisor effect.radius_feet effect.repeat_d10 effect.failed_condition`
