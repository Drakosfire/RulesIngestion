"""Relationships on character, actor and event evidence."""

from notation import define


def attach(bank):
    def rule(*a):
        define(bank, *a)

    rule(
        "identity",
        "creation_level creation_class creation_origin creation_level_one_xp alignment_record",
        "classes:ids background:id species:id alignment:id revision:id origin:id",
        """? count(classes)==1
job choose(classes,0)
level '#creation_level_one_xp.mechanics.starting_level'
xp '#creation_level_one_xp.mechanics.xp'""",
        "level xp job alignment species background revision origin",
    )
    rule(
        "assign",
        "array background_score_increases modifier_table",
        "values:arr axis:0..5 eligible:ids selected:ids",
        """? set_equal(values,'#array.values')
? subset(eligible,['str','dex','con','int','wis','cha'],3)
pattern choose('#background_score_increases.mechanics.patterns',1 if count(selected)==3 else 0)
? subset(selected,eligible,count(pattern))
stat choose(['str','dex','con','int','wis','cha'],axis)
increase (choose(pattern,0) if stat==choose(selected,0) else choose(pattern,1)) if stat in selected else 0
score choose(values,axis)+increase
? score<='#background_score_increases.mechanics.max_score'
modifier range('#modifier_table.rows',score)""",
        "stat increase score modifier",
    )
    rule(
        "origin",
        "origin_species origin_species_size_speed origin_languages",
        "languages:ids standard:ids size:Small|Medium speed:n additional:ids",
        """? subset(languages,standard,'#origin_languages.mechanics.additional_standard_count')
? not (choose('#origin_languages.mechanics.automatic',0) in languages)
kind 'Humanoid'
common choose('#origin_languages.mechanics.automatic',0)
extras count(additional)""",
        "kind common speed size extras",
    )
    rule(
        "training",
        "proficiency_table proficiency_origin proficiency_no_double skill_proficiency tool_prof_use",
        "ability:i skill:b tool:b relevant:b save:b trained:b",
        """bonus '#proficiency_table.mechanics.bands.0.bonus'
use_tool tool and relevant and not save
use_skill skill and not save
adds min('#proficiency_no_double.mechanics.max_additions', (1 if use_tool else 0)+(1 if use_skill or trained else 0))
modifier ability+bonus*adds
advantage use_tool and use_skill and '#tool_prof_use.mechanics.advantage_requires_tool_and_applicable_skill_proficiency'""",
        "modifier advantage",
    )
    rule(
        "passive",
        "glossary_passive_perception",
        "perception:i advantage:b disadvantage:b",
        """adjust lookup('#glossary_passive_perception.mechanics.modifier_by_roll_mode',mode(advantage,disadvantage))
passive '#glossary_passive_perception.mechanics.base'+perception+adjust""",
        "passive",
    )
    rule(
        "vitality",
        "level_one_hp_table hp_current_bounds glossary_hit_dice",
        "die:6..12 constitution:i bonus:n",
        """? die in [6,8,10,12]
maximum die+constitution+bonus
? maximum>'#hp_current_bounds.mechanics.lower'
dice 1""",
        "maximum dice",
    )
    rule(
        "defense",
        "armor_class glossary_armor_class_base armor_one_at_a_time",
        "dex:i bases:ids chosen:id alternatives:integers eligible:b bonus:i",
        """? chosen=='unarmored' or chosen in bases
base '#glossary_armor_class_base.mechanics.base'+dex if chosen=='unarmored' else lookup(alternatives,chosen)
ac base+(bonus if eligible else 0)""",
        "ac",
    )
    rule(
        "check",
        "ability_check saving_throw attack_roll d20_compare advantage advantage_cancel advantage_no_stack advantage_reroll",
        "a:d b:d advantage:n disadvantage:n modifier:i threshold:i replace:0..2 replacement:d used:b",
        """? replace==0 or not used
adv advantage>0
dis disadvantage>0
? replace!=2 or adv!=dis
one replacement if replace==1 else a
two replacement if replace==2 else b
natural one if adv==dis else (max(one,two) if adv else min(one,two))
total natural+modifier
success total>=threshold
spent replace!=0 or used""",
        "natural total success spent",
    )
    rule(
        "inspire",
        "glossary_inspiration_character_reroll glossary_inspiration_character_excess inspiration_limit inspiration_reroll",
        "has_one:b grant:b pass_to_pc:b other:b party:b immediate:b sides:1..100 original:1..100 new:1..100",
        """? original<=sides and new<=sides
? not pass_to_pc or (grant and has_one and party and not other)
? grant or (has_one and immediate)
held grant
recipient other or pass_to_pc
face original if grant else new""",
        "held recipient face",
    )
    rule(
        "initiative",
        "initiative_roll initiative_surprised initiative_ties",
        "dex:i surprise:b impaired:b unseen:b a:d b:d pair:among_pcs|among_monsters|between_pc_and_monster tie:b",
        """penalty surprise or impaired
natural a if penalty==unseen else (min(a,b) if penalty else max(a,b))
init natural+dex
decider lookup('#initiative_ties.mechanics',pair) if tie else 'order'""",
        "init decider",
    )
    rule(
        "allowance",
        "turn_budget bonus_action_limit reaction_limit turn_sequence",
        "own:b granted:b trigger:b refresh:b pool:action|bonus|reaction left:0..1",
        """reaction pool=='reaction'
budget 1 if refresh and reaction and own else left
? budget>0 and (trigger if reaction else (own and (pool!='bonus' or granted)))
? pool!='bonus' or budget<='#bonus_action_limit.mechanics.max_per_own_turn'
remaining budget-1
resume reaction and not own and '#reaction_limit.mechanics.resume_interrupted_other_turn'""",
        "remaining resume",
    )
    rule(
        "incident",
        "combat_object_free combat_object_additional combat_communication",
        "used:n kind:object|brief|equip window:action|move|other attack:b",
        """? kind!='equip' or attack
ordinary kind=='object'
paid ordinary and (used>='#combat_object_free.mechanics.free_limit' or not (window in '#combat_object_free.mechanics.during'))
cost 1 if paid else '#combat_communication.mechanics.brief_action_cost'
route '#combat_object_additional.mechanics.action' if paid else 'incidental'
counted used+(1 if ordinary else 0)""",
        "cost route counted",
    )
    rule(
        "purchase",
        "glossary_carrying_capacity_table origin_starting_equipment coin_weight",
        "funding:ids cash:n price:n coins:n gear_oz:n strength:score size:Small|Medium|Tiny|Large|Huge|Gargantuan carried:b equipped:b",
        """? set_equal(funding,'#origin_starting_equipment.mechanics.sources')
? price<=cash
? carried or not equipped
left cash-price
factor lookup({'Tiny':15,'Small':30,'Medium':30,'Large':60,'Huge':120,'Gargantuan':240},size)
capacity strength*factor*8
can_carry (gear_oz if carried else 0)*'#coin_weight.mechanics.coins_per_pound'+coins*16<=capacity*'#coin_weight.mechanics.coins_per_pound'""",
        "left capacity can_carry equipped",
    )
    rule(
        "ruling",
        "action_improvise",
        "decider:id legal:b test:b source:id",
        """? decider=='#action_improvise.mechanics.decider'
roll legal and test""",
        "legal roll source",
    )
    rule(
        "order",
        "glossary_simultaneous_effects",
        "authority:id chooser:id pending:ids selected:ids",
        """? chooser==authority and set_equal(pending,selected)
first choose(selected,0)""",
        "first",
    )
