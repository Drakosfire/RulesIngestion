"""Observed paths and interaction windows. No inferred coordinates."""

from notation import define


def attach(bank):
    def rule(*a):
        define(bank, *a)

    rule(
        "travel",
        "movement_budget movement_split movement_drop_prone movement_through_creature creature_space_terrain terrain_cost glossary_climbing_cost glossary_crawling_cost glossary_swimming_movement glossary_prone_effect",
        "own:b speed:n extra:n used:n feet:n occupant:empty|ally|incapacitated|two_size_categories_apart|tiny_occupant|other terrain:b drop:b stand:b prone:b move:walk|swim|crawl|climb special:b requires_check:b passed:b",
        """? own and (not requires_check or passed)
? occupant=='empty' or occupant in '#movement_through_creature.mechanics.alternatives'
? not drop or (speed>0 and not prone and not stand)
? not stand or (prone and speed>0)
? not prone or stand or move=='crawl'
hard terrain or (occupant!='empty' and not occupant in '#creature_space_terrain.mechanics.exceptions')
surface '#terrain_cost.mechanics.extra_feet_per_foot' if hard else 0
mode_cost '#glossary_crawling_cost.mechanics.extra_feet' if move=='crawl' else ('#glossary_swimming_movement.mechanics.extra_feet_per_foot' if move!='walk' and not special else 0)
step feet*(1+surface+mode_cost)+(speed//'#glossary_prone_effect.mechanics.righting_divisor' if stand else 0)
spent used+step
? spent<=speed+extra
left speed+extra-spent
down drop or (prone and not stand)""",
        "spent left down",
    )
    rule(
        "jump",
        "glossary_high_jump glossary_long_jump_distance glossary_long_jump_landing",
        "run:n high:b strength:score distance:n left:n obstacle:n athletics:i check:b rough:b acrobatics:i",
        """running run>='#glossary_high_jump.mechanics.minimum_on_foot_runup_ft'
full max('#glossary_high_jump.mechanics.minimum_height_ft','#glossary_high_jump.mechanics.base_height_ft'+(strength-10)//2) if high else strength
limit full if running else full//'#glossary_long_jump_distance.mechanics.standing_divisor'
? distance<=min(limit,left)
? obstacle==0 or (not high and obstacle*4<=distance)
clear obstacle==0 or not check or athletics>=10
down clear and rough and acrobatics<=9
remaining left-distance""",
        "limit clear down remaining",
    )
    rule(
        "visibility",
        "glossary_cover_benefits glossary_invisible glossary_invisible_effect",
        "degree:none|half|three_quarters|total see_attacker:b see_target:b sight_required:b reveal:b",
        """blocked degree=='total' or (sight_required and not see_target)
bonus 0 if degree in ['none','total'] else lookup('#glossary_cover_benefits.mechanics.bonuses',degree)
attack mode(not see_attacker,not see_target)
revealed not blocked and reveal""",
        "blocked bonus attack revealed",
    )
    rule(
        "response",
        "opportunity_attack opportunity_avoid reaction_trigger reaction_limit",
        "trigger:b visible:b protected:b teleport:b forced:b ready:b method:melee_weapon|unarmed_strike|ranged",
        """permitted trigger and visible and not protected and not forced and not teleport and ready and method in '#opportunity_attack.mechanics.attack_kinds'
cost 1 if permitted else 0
timing '#opportunity_attack.mechanics.timing' if permitted else 'none'
resume permitted and '#reaction_limit.mechanics.resume_interrupted_other_turn'""",
        "permitted timing cost resume",
    )
    rule(
        "unarmed",
        "glossary_unarmed_damage glossary_unarmed_grapple glossary_unarmed_shove",
        "strength:i bonus:n form:hit|grapple|push|prone larger:i free:b ability:strength|dexterity total:i selected_by_target:b",
        """hit form=='hit'
? hit or (larger<='#glossary_unarmed_grapple.mechanics.max_size_steps_larger' and selected_by_target and ability in '#glossary_unarmed_grapple.mechanics.save_abilities')
? form!='grapple' or free
dc '#glossary_unarmed_grapple.mechanics.base_dc'+strength+bonus
failed not hit and not total>=dc
damage max(0,'#glossary_unarmed_damage.mechanics.damage_base'+strength) if hit else 0
grabbed failed and form=='grapple'
down failed and form=='prone'
push 5 if failed and form=='push' else 0""",
        "dc damage grabbed down push",
    )
    rule(
        "grip",
        "grapple_speed grapple_drag grapple_attacks grapple_end",
        "grabbed:b escape:b total:i dc:n separated:b disabled:b release:b speed:n tiny:b smaller:i feet:n other:b",
        """held grabbed and not (separated or disabled or release or (escape and total>=dc))
current '#grapple_speed.mechanics.speed_ft' if held else speed
disadvantage held and other
extra feet*'#grapple_drag.mechanics.extra_feet_per_foot' if held and not tiny and not smaller>='#grapple_drag.mechanics.exempt_size_categories_smaller' else 0
cost 1 if escape and grabbed else 0""",
        "held current disadvantage extra cost",
    )
