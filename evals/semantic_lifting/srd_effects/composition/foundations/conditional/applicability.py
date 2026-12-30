"""Eligibility comes from selected sources and distinct ready objects."""

from fixtures import step, scenario
from notation import define


def extend(bank, data, nodes):
    define(
        bank,
        "grant",
        "spell_attack_modifier spell_save_dc spell_targets_overview spell_range_overview spell_areas_overview spell_range_touch spell_range_self glossary_area_origin total_cover_benefit",
        "issuer:id owner:id known:ids selected:id scores:integers ability:id proficiency:n target:creature|object|point|self expected:creature|object|point|self reach:touch|distance|self feet:n maximum:n touched:b self_origin:b path:b area:b inside:b clear:b",
        """? issuer==owner and selected in known and target==expected
? path and (not area or (inside and clear))
? (feet<=maximum if reach=='distance' else (touched if reach=='touch' else self_origin))
bonus lookup(scores,ability)+proficiency
dc '#spell_save_dc.mechanics.base'+bonus""",
        "bonus dc selected issuer",
    )
    define(
        bank,
        "applicable",
        "weapon_light initiate_cantrips initiate_spell spell_slot_expenditure",
        "sources:ids selected:ids feats:ids light:ids slots:n",
        """? set_equal(light,light)
casts count(sources)>0 and count(selected)>0
initiate count(feats)>0
pairable count(light)>=2
slot_route casts and slots>0""",
        "casts initiate pairable slot_route",
    )
    define(
        bank,
        "pair",
        "weapon_light",
        "first:id other:id ready:ids light:ids",
        """? first in ready and other in ready and first in light and other in light
? first!=other or not '#weapon_light.mechanics.requires_different_weapon'
eligible True""",
        "eligible other",
    )


def cases(cases, data):
    f = dict(
        issuer="one",
        owner="one",
        known=["bolt"],
        selected="bolt",
        scores=dict(I=3, W=1),
        ability="I",
        proficiency=2,
        target="creature",
        expected="creature",
        reach="distance",
        feet=120,
        maximum=120,
        touched=False,
        self_origin=False,
        path=True,
        area=False,
        inside=False,
        clear=False,
    )
    for a in data["party"]:
        for grant in a["grants"]:
            choices = grant["cantrips"] + grant["prepared"]
            if choices:
                # Supply a synthetic eligible recipient for grant arithmetic only.
                scenario(
                    cases,
                    [28],
                    step(
                        "grant",
                        dict(
                            f,
                            issuer=grant["source"],
                            owner=grant["source"],
                            ability=grant["ability"],
                            scores=a["mod"],
                            proficiency=a["pb"],
                            known=choices,
                            selected=choices[0],
                        ),
                        dict(
                            issuer=grant["source"],
                            selected=choices[0],
                            bonus=grant["attack"],
                            dc=grant["dc"],
                        ),
                    ),
                )
        gear = [k for k, w in data["weapons"].items() if w["name"] in a["gear"]]
        light = [k for k in gear if data["weapons"][k]["light"]]
        sources = [g["source"] for g in a["grants"]]
        selected = [x for g in a["grants"] for x in g["cantrips"] + g["prepared"]]
        feats = [s for s in sources if s == "Magic Initiate"]
        scenario(
            cases,
            [],
            step(
                "applicable",
                dict(
                    sources=sources,
                    selected=selected,
                    feats=feats,
                    light=light,
                    slots=a["slots"],
                ),
                dict(
                    casts=bool(sources),
                    initiate=bool(feats),
                    pairable=len(light) > 1,
                    slot_route=bool(sources and a["slots"]),
                ),
            ),
        )
        scenario(
            cases,
            [],
            step(
                "pair",
                dict(
                    ready=gear,
                    light=light,
                    first=next(iter(light), "missing"),
                    other=light[1] if len(light) > 1 else "missing",
                ),
                dict(eligible=True) if len(light) > 1 else None,
            ),
        )
    for extra in [
        dict(owner="other"),
        dict(selected="book"),
        dict(path=False),
        dict(feet=121),
        dict(target="object"),
        dict(reach="touch"),
        dict(reach="self"),
        dict(area=True, inside=True),
        dict(area=True, clear=True),
    ]:
        scenario(cases, [28], step("grant", dict(f, **extra), None))
    for extra in [
        dict(reach="touch", touched=True),
        dict(reach="self", self_origin=True),
        dict(area=True, inside=True, clear=True),
        dict(target="object", expected="object"),
    ]:
        scenario(cases, [28], step("grant", dict(f, **extra), dict(bonus=5, dc=13)))
    sample = dict(
        sources=["origin"],
        selected=["cantrip"],
        feats=["instance"],
        light=["a", "b"],
        slots=0,
    )
    scenario(
        cases,
        [],
        step(
            "applicable",
            sample,
            dict(casts=True, initiate=True, slot_route=False, pairable=True),
        ),
    )
    scenario(cases, [], step("applicable", dict(sample, light=["a", "a"]), None))
    scenario(
        cases,
        [],
        step(
            "applicable",
            dict(sample, sources=[], selected=[], feats=[], slots=2),
            dict(casts=False, slot_route=False),
        ),
    )
