"""Projected condition sets, attacks and boundaries to the installed life worker."""

from notation import define


def attach(bank):
    def rule(*args):
        define(bank, *args)

    rule(
        "status",
        "glossary_blinded_effect glossary_deafened_effect glossary_charmed_effect glossary_frightened_effect glossary_incapacitated glossary_invisible_effect glossary_prone_effect glossary_poisoned_effect glossary_restrained_effect glossary_stunned_effect glossary_paralyzed_effect glossary_petrified_effect glossary_unconscious_inert glossary_unconscious_attacks_saves glossary_unconscious_movement glossary_unconscious_unaware glossary_exhaustion_effect advantage_cancel",
        "active:ids charmer:b fear_visible:b toward_fear:b willing:b observer_sees:b visual:b auditory:b harmful:b attack:b distance:n speed:n level:0..6 weight:n concentrating:b prone_before:b ability:strength|dexterity|constitution|intelligence|wisdom|charisma",
        """? subset(active,['blind','deaf','charm','fear','unable','invisible','poison','restrained','stun','paralysis','stone','out'],count(active))
blind 'blind' in active
deaf 'deaf' in active
charmed 'charm' in active and charmer
fear 'fear' in active
unseen 'invisible' in active and not observer_sees
stone 'stone' in active
out 'out' in active
prone prone_before or out
poison 'poison' in active and not stone
bound 'restrained' in active
paralysis 'paralysis' in active
weak paralysis or 'stun' in active or stone or out
unable weak or 'unable' in active
near distance <= '#glossary_prone_effect.mechanics.close_distance_ft'
dis poison or (fear and fear_visible)
check mode(False,dis)
auto_fail (visual and blind) or (auditory and deaf)
social mode(charmed,False)
eligible not (charmed and (attack or harmful))
approach not (fear and toward_fear and willing)
act not unable
bonus not unable
react not unable
speak not unable
changed_owned stone
concealed unseen
drop out
focus concentrating and not unable
initiative mode('invisible' in active,unable)
targetable not (visual and unseen)
outgoing mode(unseen,blind or dis or bound or prone)
incoming mode(blind or bound or weak or (prone and near),unseen or (prone and not near))
crit (out or paralysis) and distance <= '#glossary_paralyzed_effect.mechanics.critical_distance_ft'
failed weak and ability in ['strength','dexterity']
save mode(False,bound and ability=='dexterity')
motion 0 if bound or paralysis or stone or out else max(0,speed-level*'#glossary_exhaustion_effect.mechanics.speed_reduction_per_level')
stand motion//'#glossary_prone_effect.mechanics.righting_divisor' if prone and motion>0 else 0
rightable prone and motion>0
load weight*10 if stone else weight
ages not stone
resists stone and '#glossary_petrified_effect.mechanics.resists_all_damage'
aware not out
penalty level*'#glossary_exhaustion_effect.mechanics.d20_penalty_per_level'
dead level>='#glossary_exhaustion_effect.mechanics.lethal_level'""",
        "auto_fail social eligible approach act bonus react speak changed_owned concealed drop focus initiative targetable outgoing incoming crit check failed save motion stand rightable load ages stone resists poison out prone aware penalty dead",
    )
    rule(
        "strike",
        "attack_natural_1 attack_natural_20 critical_damage damage_roll d20_compare",
        "natural:d bonus:i ac:n forced:b fixed:i qualifying:n dice:n total:n",
        """hit natural!='#attack_natural_1.mechanics.natural_roll' and (natural=='#attack_natural_20.mechanics.natural_roll' or natural+bonus>=ac)
critical hit and (forced or natural=='#attack_natural_20.mechanics.natural_roll')
required qualifying*('#critical_damage.mechanics.dice_rolls_each' if critical else 1) if hit else 0
? dice==required and total>=dice and (dice>0 or total==0)
damage max(0,total+fixed*'#critical_damage.mechanics.modifier_applications') if hit else 0""",
        "hit critical required damage",
    )
    rule(
        "mercy",
        "knockout_choice knockout_recovery healing_cap unconscious_inert",
        "melee:b final:n maximum:n",
        """? melee and final=='#knockout_choice.mechanics.trigger_hp' and maximum>0
hp '#knockout_choice.mechanics.hp_instead'
rest '#knockout_choice.mechanics.begins'
out True
prone True""",
        "hp rest out prone",
    )
    rule(
        "aid",
        "knockout_recovery unconscious_inert healing_cap stabilize_check",
        "was_prone:b before:n maximum:n knocked:b action:b other_actor:b medicine:i other_cause:b finished:b amount:n",
        """? before>0 and before<=maximum
hp min(maximum,before+amount)
success action and other_actor and medicine>='#knockout_recovery.mechanics.first_aid_dc'
remains knocked and not (finished or hp>before or success)
out other_cause or remains""",
        "hp remains out was_prone",
    )
    # The previous worker owns the policies, counters and prompts. Only
    # project an uninterrupted chain from the same actor and policy.
    rule(
        "vitals",
        "damage_adjustment_order damage_resistance damage_vulnerability damage_type_immunity temp_hp_absorb temp_hp_no_stack zero_massive_damage zero_unconscious death_save_trigger death_save_threshold death_save_counters death_save_natural healing_cap unconscious_inert stable_state stabilize_check",
        "policy:id subject:id actor:id previous:id required:id current:id hp:n maximum:n temporary:n dead:b stable:b successes:0..3 failures:0..4 incapacitated:b prone:b pending:b dropped:b",
        """? previous==required and actor==subject and policy=='fc6134bb68518b64c4748c817650c0c0d8cdf6045deb33fc75037de8bf949678'
? hp<=maximum and not (dead and stable) and (not pending or (hp==0 and not dead and not stable))
out incapacitated and not dead""",
        "actor policy current hp maximum temporary dead stable successes failures out prone pending dropped",
    )
