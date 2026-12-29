"""Compare authored selections with the actual reopened Gold records."""

from builds import BACK
from sheets import check

ABILITIES = dict(
    zip(
        "SDCIWH",
        "Strength Dexterity Constitution Intelligence Wisdom Charisma".split(),
        strict=True,
    )
)


def verify(graph, sheets):
    n = graph.nodes
    for s in sheets:
        job = s["job"]
        prefix = job.lower()
        start = n["wizard_traits" if job == "Wizard" else prefix + "_core"]
        traits = dict(start["rows"])
        level, bonus, features, *tail = n[prefix + "_progression"]["rows"][0]
        check(
            level == "1"
            and int(bonus)
            == s["pb"]
            == n["proficiency_table"]["mechanics"]["bands"][0]["bonus"],
            job,
        )
        check(traits["Hit Point Die"].split()[0] == "D" + str(s["die"]), job)
        check(
            traits["Saving Throw Proficiencies"]
            == " and ".join(ABILITIES[x] for x in s["trained_saves"]),
            job,
        )
        check(traits["Starting Equipment"].endswith(str(s["cash"] - 50) + " GP"), job)
        bg = s["background"]
        source = n["sage_origin" if bg == "Sage" else "background_" + bg.lower()]
        allowed = source.get("ability_scores") or source["mechanics"]["ability_scores"]
        check({ABILITIES[k] for k in BACK[bg][0]} == set(allowed), bg)
        check(sorted(s["base"]) == sorted(n["array"]["values"]), "standard array")
        for stat, v in s["scores"].items():
            matches = [
                r["modifier"]
                for r in n["modifier_table"]["rows"]
                if r["min"] <= v <= r["max"]
            ]
            check(matches == [s["mod"][stat]], stat)
        if s["slots"]:
            i = 0 if job == "Wizard" else 1
            if job in ("Ranger", "Paladin"):
                expected = [len(s["grants"][0]["prepared"]), s["slots"]]
            else:
                expected = [
                    len(s["grants"][0]["cantrips"]),
                    len(s["grants"][0]["prepared"]),
                    s["slots"],
                ]
            check(
                list(map(int, tail[i : i + len(expected)])) == expected, job + " magic"
            )
        s["features"] = features
    # One recipient, same spell, two independently evidenced grants.
    target = "spell_speak_with_animals"
    for node, role in [
        ("druid_druidic", "always_prepared_by_druidic_feature"),
        ("gnome_forest", "forest_gnome_spell_separate_trait_resource_context"),
    ]:
        check(graph.concept(node, role) == target, role)
    check(
        n["gnome_forest"]["mechanics"]["free_uses_source"] == "proficiency_bonus",
        "trait allowance",
    )
    check(n["druid_druidic"]["mechanics"]["always_prepared"] == target, "class grant")
