"""Project direct save eligibility separately from the target's sheet bonus."""

from semantic_lifting.reviewed import require


def direct_policy(r, owner, terms):
    data = r.mechanics(owner)
    require(
        data.keys() == {"requires_visible_target", "ignored_save_cover"}
        and data["requires_visible_target"] is True,
        "sight",
    )
    require(
        isinstance(terms, dict)
        and terms.keys()
        == {"type", "save", "dice_at_minimum_character_level"}
        | {k for k in terms if k.startswith("base_d")},
        "direct save terms",
    )
    require(r.concept(owner, "recipient") == "creature", "recipient")
    r.node("creature")
    return cover_policy(r, owner, terms, data["ignored_save_cover"])


def cover_policy(r, owner, terms, ignored):
    path = r.concept(owner, "path")
    require(
        r.mechanics(path) == {"blocking_cover": "Total Cover"}
        and "total_cover" in r.links(path, "uses_concept"),
        "path",
    )
    policy = r.concept(owner, "cover_policy")
    table = r.mechanics(policy)
    require(
        isinstance(table.get("bonuses"), dict)
        and table.get("degrees") == ["none", "half", "three_quarters", "total"],
        "cover degrees",
    )
    require(
        isinstance(ignored, list)
        and all(isinstance(x, str) for x in ignored)
        and len(set(ignored)) == len(ignored),
        "cover exclusions",
    )
    links = r.links(owner, "uses_concept")
    bonuses = {}
    blocked = []
    matched = set()
    for key in sorted(r.links(policy, "uses_concept", "degree_policy")):
        rule = r.mechanics(key)
        labels = r.links(key, "uses_concept") & {
            "half_cover",
            "three_quarters_cover",
            "total_cover",
        }
        require(len(labels) == 1, "degree")
        (degree,) = labels
        name = degree.removesuffix("_cover")
        if name == "total":
            require(rule.get("direct_targeting") is False, "total cover")
            blocked.append(name)
            continue
        label = r.field(degree, "claim")
        bonus = rule.get("dex_save_bonus")
        require(
            rule.get("direct_targeting") is True
            and name not in bonuses
            and type(bonus) is int
            and bonus > 0
            and bonus == table["bonuses"].get(name)
            and {"dexterity", "saving_throw"} <= r.links(key, "uses_concept"),
            "partial cover",
        )
        require((label in ignored) == (degree in links), "exception ownership")
        if label in ignored:
            matched.add(label)
        bonuses[name] = 0 if label in ignored else bonus
    require(
        blocked == ["total"]
        and set(bonuses) == {"half", "three_quarters"}
        and matched == set(ignored)
        and terms.get("save") == "Dexterity",
        "incomplete cover",
    )
    return {"visible": True, "blocked": blocked, "save_bonus": {"none": 0, **bonuses}}
