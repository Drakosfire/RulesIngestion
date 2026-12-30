"""Source-owned selections, existing character balances and replacement events."""

from fixtures import step, scenario
from notation import define
from admission import quote
from semantic_lifting.first_level import lists
import re


def extend(bank, data, nodes):
    book = lists(nodes)
    domain = nodes["initiate_cantrips"]["available_lists"]
    owners = {
        v[0] for (job, _), pool in book.items() if job in domain for v in pool.values()
    }
    nodes["initiate_cantrips"]["choices"] = {
        job: {
            str(level): sorted(
                k
                for k, s in data["spells"].items()
                if job in s["lists"] and level == s["level"]
            )
            for level in [0, 1]
        }
        for job in domain
    }
    define(
        bank,
        "learn",
        "initiate_cantrips initiate_spell initiate_repeat initiate_spell_change spell_attack_modifier spell_save_dc "
        + " ".join(sorted(owners)),
        "instance:id tradition:id prior:ids ability:id mod:i pb:n a:id b:id spell:id change:none|a|b|spell trigger:select|gain_level|rest next_spell:id changed:n",
        """? tradition in '#initiate_cantrips.available_lists' and ability in '#initiate_cantrips.ability_choices'
? not tradition in prior
listings lookup('#initiate_cantrips.choices',tradition)
zero lookup(listings,'0')
one lookup(listings,'1')
? a!=b and a in zero and b in zero and spell in one
swapping change!='none'
? not swapping or (trigger=='#initiate_spell_change.mechanics.trigger' and not changed>='#initiate_spell_change.mechanics.maximum_changes')
? not swapping or (next_spell in one and next_spell!=spell if change=='spell' else next_spell in zero and next_spell!=a and next_spell!=b)
first next_spell if change=='a' else a
second next_spell if change=='b' else b
prepared next_spell if change=='spell' else spell
changes changed+(1 if swapping else 0)
attack mod+pb
dc attack+'#spell_save_dc.mechanics.base'
always '#initiate_spell.always_prepared'""",
        "first second prepared tradition ability instance changes attack dc always",
    )
    define(
        bank,
        "recover",
        "initiate_spell spell_slot_long_rest_recovery warlock_pact_magic warlock_pact_slots",
        "occurrence:finish_short_rest|finish_long_rest instance:id target:id own:n slots:n capacity:n pact:b",
        """? instance==target and own<='#initiate_spell.free_casts_per_long_rest' and slots<=capacity
long occurrence=='#initiate_spell.free_cast_refresh'
free_after '#initiate_spell.free_casts_per_long_rest' if long else own
slots_after capacity if long or pact else slots""",
        "free_after slots_after",
    )


def cases(cases, data):
    seed = dict(
        instance="origin",
        tradition="Wizard",
        prior=[],
        ability="WIS",
        mod=3,
        pb=2,
        a="spell_fire_bolt",
        b="spell_light",
        spell="spell_mage_armor",
        change="none",
        trigger="select",
        next_spell="none",
        changed=0,
    )
    # Derive selections from the reviewed facts, never from an actor name.
    found = []
    keys = {k.removeprefix("spell_"): k for k in data["spells"]}
    for actor in data["party"]:
        for grant in actor["grants"]:
            if grant["source"] != "Magic Initiate":
                continue
            found.append(actor["name"])
            tradition = re.fullmatch(r"Magic Initiate \((\w+)\)", actor["feat"])[1]
            a, b, selected = [
                keys[x.lower()] for x in grant["cantrips"] + grant["prepared"]
            ]
            ability = grant["ability"]
            facts = dict(
                seed,
                tradition=tradition,
                ability={"H": "CHA", "W": "WIS", "I": "INT"}[ability],
                mod=actor["mod"][ability],
                pb=actor["pb"],
                a=a,
                b=b,
                spell=selected,
            )
            start = step(
                "learn",
                facts,
                dict(
                    first=a,
                    second=b,
                    prepared=selected,
                    attack=grant["attack"],
                    dc=grant["dc"],
                    always=True,
                ),
            )
            cap = actor["slots"]

            def use(route, expect, balance=None):
                # Bind this route back to the same selected occurrence.
                x = quote(
                    selected,
                    method="pouch"
                    if "M" in data["spells"][selected]["components"]
                    else "none",
                    route=route,
                    free_grant=True,
                )
                q = step(
                    "cast",
                    x,
                    expect,
                    resume=dict(spell="prepared", free_grant="always"),
                    read=dict(charges="feat", slots="slots"),
                    write=dict(feat="charges_after", slots="slots_after"),
                )
                if balance is not None:
                    q["balance"] = balance
                return q

            pact = actor["job"] == "Warlock"

            def recover(long):
                remaining = cap if long or pact else cap - 1
                return step(
                    "recover",
                    dict(
                        occurrence="finish_long_rest" if long else "finish_short_rest",
                        instance="origin",
                        target="origin",
                        capacity=cap,
                        pact=pact,
                    ),
                    dict(free_after=int(long), slots_after=remaining),
                    resume=dict(instance="instance"),
                    read=dict(own="feat", slots="slots"),
                    write=dict(feat="free_after", slots="slots_after"),
                    balance=dict(feat=int(long), slots=remaining, other=1),
                )

            scenario(
                cases,
                [29, 38],
                start,
                use("free", dict(used=0), dict(feat=0, slots=cap, other=1)),
                use("free", None),
                use("slot", dict(used=1), dict(feat=0, slots=cap - 1, other=1)),
                recover(False),
                recover(True),
                slots=cap,
                feat=1,
                other=1,
            )
    assert len(found) == 4
    druid = dict(
        seed,
        a="spell_guidance",
        b="spell_druidcraft",
        spell="spell_cure_wounds",
        tradition="Druid",
        prior=["Wizard"],
    )
    for x in [
        dict(a=seed["b"]),
        dict(ability="STR"),
        dict(prior=["Wizard"]),
        dict(tradition="Cleric"),
        dict(change="b", trigger="rest", next_spell="spell_mage_hand"),
        dict(change="spell", trigger="gain_level", next_spell="spell_light"),
        dict(change="spell", trigger="gain_level", next_spell="spell_mage_armor"),
        dict(change="spell", trigger="gain_level", next_spell="spell_cure_wounds"),
    ]:
        scenario(cases, [38], step("learn", dict(seed, **x), None))
    scenario(
        cases,
        [38],
        step(
            "learn",
            druid,
            dict(tradition="Druid", ability="WIS", instance="origin", changes=0),
        ),
        step(
            "cast",
            quote("spell_cure_wounds", route="free", free_grant=True),
            dict(used=0),
            resume=dict(spell="prepared"),
            read=dict(charges="feat", slots="slots"),
            write=dict(feat="charges_after"),
            balance=dict(feat=0, slots=0),
        ),
        feat=1,
        slots=0,
    )
    for field, k, result in [
        ("spell", "spell_alarm", "prepared"),
        ("a", "spell_acid_splash", "first"),
        ("b", "spell_mage_hand", "second"),
    ]:
        update = dict(seed, trigger="gain_level", change=field, next_spell=k)
        take = dict(
            a="first",
            b="second",
            spell="prepared",
            instance="instance",
            ability="ability",
            tradition="tradition",
            changed="changes",
        )
        scenario(
            cases,
            [38],
            step("learn", seed, dict(prepared="spell_mage_armor")),
            step(
                "cast",
                quote(
                    "spell_mage_armor", method="pouch", route="free", free_grant=True
                ),
                dict(used=0),
                resume=dict(spell="prepared", free_grant="always"),
                read=dict(charges="feat"),
                write=dict(feat="charges_after"),
                balance=dict(feat=0, other=1),
            ),
            step("learn", update, {result: k, "changes": 1}, resume=take),
            step(
                "cast",
                quote(
                    k if field == "spell" else seed["spell"],
                    method="pouch",
                    turns=10 if field == "spell" else 0,
                    route="free",
                    free_grant=True,
                ),
                None,
                resume=dict(spell="prepared", free_grant="always"),
                read=dict(charges="feat"),
            ),
            step(
                "learn",
                dict(update, change="a", next_spell="spell_message"),
                None,
                resume=take,
            ),
            feat=1,
            other=1,
        )
