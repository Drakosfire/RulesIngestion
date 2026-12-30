"""SRD component and timing projections. Prices attach to materials, not identities."""

import re
from semantic_lifting.reviewed import require
from fixtures import scenario, step
from notation import define


def extend(bank, data, nodes):
    columns = {}

    def add(k, **values):
        for prop, value in values.items():
            columns.setdefault(prop, {})[k] = value

    for k, s in data["spells"].items():
        parts, _, material = s["components"].partition(" (")
        components = parts.split(", ")
        require(
            set(components) <= {"V", "S", "M"}
            and ("M" in components) == bool(material),
            k,
        )
        material = material.removesuffix(")")
        consume = material.endswith(", which the spell consumes")
        material = material.removesuffix(", which the spell consumes")
        item, _, gp = material.partition(" worth ")
        require(not gp or re.fullmatch(r"[0-9]+\+ (?:GP|CP)", gp), k)
        price = int(gp.split("+")[0]) * (100 if gp.endswith("GP") else 1) if gp else 0
        if "material_requirement" in nodes[k]:
            require(
                nodes[k]["material_requirement"]
                == dict(consumed=consume, minimum_gp=price // 100),
                k,
            )
        header = s["activation"]
        base = header.removesuffix(" or Ritual").split(",")[0]
        minutes = {
            "1 minute": 1,
            "1 hour": 60,
            "Action": 0,
            "Bonus Action": 0,
            "Reaction": 0,
        }[base]
        add(
            k,
            verbal="V" in components,
            somatic="S" in components,
            material="M" in components,
            consumes=consume,
            trained_item="proficiency" in item,
            price=price,
            item=(
                item.removesuffix(" with which you have proficiency and that is")
                or "none"
            ),
            ritual=header.endswith(" or Ritual"),
            minutes=minutes,
            timing="action"
            if minutes or base == "Action"
            else ("reaction" if base == "Reaction" else "bonus"),
            trigger="," in header,
            level=s["level"],
        )
    nodes["spell_components_required"]["requirements"] = columns
    refs = "spell_components_required spell_component_verbal spell_component_somatic spell_component_material spell_material_focus_substitution spell_material_pouch_focus_handling spell_material_pouch_substitution spell_casting_armor_training spell_one_slot_per_turn spell_slot_expenditure spell_casting_time spell_casting_time_triggers spell_ritual_general spell_long_cast combat_round_duration "

    def field(name):
        return "lookup('#spell_components_required.requirements." + name + "',spell)"

    define(
        bank,
        "cast",
        refs + " ".join(sorted(data["spells"])),
        "spell:id selected:ids trained:b proficient:b speech:b hands:0..2 method:none|item|pouch|focus held:b permitted:b accessible:b component:id value:n quantity:n route:slot|free|ritual|cantrip free_grant:b charges:n tier:0..9 slots:n spent:n own:b action:b bonus:b reaction:b matching:b fresh:b turns:n targets:b",
        "\n".join(name + " " + field(name) for name in columns)
        + """
? spell in selected and trained and (not trained_item or proficient) and targets and (speech or not verbal)
? (not material and method=='none') or (material and method!='none' and accessible)
? not somatic or hands>='#spell_component_somatic.mechanics.minimum_hands' or (method=='focus' and held and '#spell_component_material.mechanics.can_share_somatic_hand')
? not material or (held and permitted if method=='focus' else hands>='#spell_component_material.mechanics.hands_to_access')
? not material or (quantity>0 and component==item and value>=price if method=='item' else price==0 and not consumes)
? (reaction if timing=='reaction' else (own and (bonus if timing=='bonus' else action)))
? not trigger or (matching and fresh)
paid route=='slot'
slow route=='ritual'
free route=='free'
? not paid or (level>0 and tier>=level and slots>0 and not spent>='#spell_one_slot_per_turn.mechanics.slot_spends_for_casting_per_turn')
? not slow or ritual
? not free or (free_grant and charges>0)
? route!='cantrip' or level==0
need (minutes+('#spell_ritual_general.mechanics.additional_minutes' if slow else 0))*60//'#combat_round_duration.mechanics.approx_seconds'
? turns==need
slots_after slots-('#spell_slot_expenditure.mechanics.slots_spent_on_cast' if paid else 0)
used spent+(1 if paid else 0)
charges_after charges-(1 if free else 0)
stock quantity-(1 if consumes else 0)
action_left action and timing!='action'
bonus_left bonus and timing!='bonus'
reaction_left reaction and timing!='reaction'""",
        "spell need timing slots_after used stock charges_after action_left bonus_left reaction_left",
    )


def quote(spell, **facts):
    start = dict(
        spell=spell,
        selected=[spell],
        trained=True,
        proficient=False,
        speech=True,
        hands=1,
        method="none",
        held=False,
        permitted=False,
        accessible=True,
        component="none",
        value=0,
        quantity=1,
        route="slot",
        free_grant=False,
        charges=0,
        tier=1,
        slots=2,
        spent=0,
        own=True,
        action=True,
        bonus=True,
        reaction=True,
        matching=False,
        fresh=False,
        turns=0,
        targets=True,
    )
    return {**start, **facts}


def cases(cases, data):
    def test(f, want, *invalid):
        scenario(cases, [29, 30], step("cast", f, want))
        for x in invalid:
            scenario(cases, [29, 30], step("cast", {**f, **x}, None))

    armor = quote("spell_mage_armor", method="pouch")
    hit = dict(
        slots_after=1, timing="action", action_left=False, used=1, stock=1, need=0
    )
    test(
        armor,
        hit,
        dict(held=False, method="focus", permitted=True),
        dict(method="focus", held=True),
        dict(method="none"),
        dict(accessible=False),
        dict(speech=False),
        dict(hands=0),
        dict(trained=False),
        dict(action=False),
        dict(own=False),
        dict(selected=[]),
        dict(route="ritual"),
        dict(route="cantrip"),
        dict(targets=False),
        dict(slots=0),
        dict(tier=0),
        dict(spent=1),
    )
    test(dict(armor, method="focus", permitted=True, held=True, hands=0), hit)
    test(
        dict(armor, method="item", component="a piece of cured leather"),
        hit,
        dict(quantity=0),
    )
    bless = quote("spell_bless", method="item", component="a Holy Symbol", value=500)
    test(
        bless,
        hit,
        dict(value=499),
        dict(method="pouch"),
        dict(component="a diamond"),
        dict(method="focus", permitted=True, held=True),
    )
    test(
        quote("spell_fire_bolt", route="cantrip", spent=1),
        dict(used=1, slots_after=2),
        dict(hands=0, held=True),
        dict(route="slot"),
    )
    test(
        quote("spell_healing_word", hands=0),
        dict(timing="bonus", bonus_left=False, action_left=True),
        dict(bonus=False),
    )
    test(
        quote("spell_searing_smite", matching=True, fresh=True),
        dict(timing="bonus"),
        dict(fresh=False),
        dict(matching=False),
    )
    test(
        quote("spell_hellish_rebuke", own=False, fresh=True, matching=True),
        dict(reaction_left=False, timing="reaction", used=1),
        dict(fresh=False),
        dict(matching=False),
        dict(reaction=False),
    )
    # Held effects: only prove their requirements and payment in isolation.
    incense = quote(
        "spell_find_familiar",
        method="item",
        component="burning incense",
        value=1000,
        turns=600,
    )
    test(
        incense,
        dict(need=600, stock=0),
        dict(value=999),
        dict(method="pouch"),
        dict(quantity=0),
        dict(turns=599),
    )
    test(
        quote(
            "spell_true_strike",
            method="item",
            component="a weapon",
            value=1,
            proficient=True,
            route="cantrip",
        ),
        dict(stock=1),
        dict(proficient=False),
        dict(value=0),
    )
    stocks = dict(slots=2, material=1)

    def pay(f, want, **kw):
        return step(
            "cast",
            f,
            want,
            read=dict(slots="slots", quantity="material"),
            write=dict(slots="slots_after", material="stock"),
            **kw,
        )

    scenario(
        cases,
        [29, 30],
        pay(incense, dict(stock=0, slots_after=1), balance=dict(slots=1, material=0)),
        pay(incense, None),
        **stocks,
    )
    scenario(
        cases,
        [29, 30],
        pay(bless, hit, balance=dict(slots=1, material=1)),
        pay(dict(bless, action=True), None, resume=dict(spent="used")),
        **stocks,
    )
    # Continue an admitted grant into a paid action. The target check
    # authorizes this occurrence, not an arbitrary spell on a class list.
    selected = dict(
        issuer="origin",
        owner="origin",
        known=["spell_mage_armor"],
        selected="spell_mage_armor",
        scores=dict(I=3),
        ability="I",
        proficiency=2,
        target="creature",
        expected="creature",
        reach="touch",
        feet=5,
        maximum=5,
        touched=True,
        self_origin=False,
        path=True,
        area=False,
        inside=False,
        clear=False,
    )
    scenario(
        cases,
        [28, 29, 30],
        step("grant", selected, dict(dc=13, selected="spell_mage_armor")),
        pay(
            armor, hit, resume=dict(spell="selected"), balance=dict(slots=1, material=1)
        ),
        **stocks,
    )
    for k, v in data["spells"].items():
        if (
            v["status"] == "constructed"
            and v["activation"] == "Action"
            and v["components"] == "V, S"
        ):
            cantrip = v["level"] == 0
            test(
                quote(k, route="cantrip" if cantrip else "slot"),
                dict(spell=k, used=int(not cantrip)),
            )
