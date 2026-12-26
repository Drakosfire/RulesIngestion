"""Join the failed-save grant, definition and optional capacity by role."""

from semantic_lifting import save_condition, target_scaling
from semantic_lifting.reviewed import require
from semantic_lifting.srd_program import one


def sensory(r, concept):
    label = r.field(concept, "condition_label")
    require(isinstance(label, str) and label.strip(), "missing choice label")
    rule = r.concept(concept, "condition_definition")
    policy = r.node(rule)
    require(concept in r.links(rule, "uses_concept"), "definition mismatch")
    if policy.get("cannot_see") is True:
        # Share the existing definition, including its opposed-mode proof.
        terms = save_condition.definition(r, concept, label, "spell_end")
        sense = "sight"
    else:
        require(
            policy.keys()
            <= {"type", "id", "claim", "cannot_hear", "mechanics", "automatic_failure"}
            and policy.get("cannot_hear") is True
            and policy.get("automatic_failure") == "ability_checks_requiring_hearing"
            and r.mechanics(rule) == {"attack_roll_modifiers": []}
            and "ability_check" in r.links(rule, "uses_concept"),
            "incomplete sense policy",
        )
        r.node("ability_check")
        terms = r.mechanics(rule)
        sense = "hearing"
    return dict(
        name=label,
        lost=sense,
        fails_checks_requiring=sense,
        attack_roll_modifiers=terms["attack_roll_modifiers"],
    )


def retry_policy(terms, links):
    event = terms.pop("repeat_event", None)
    if event is None:
        require(
            "turn" not in links and "success_ends_on_target" not in terms,
            "missing retry",
        )
        return None
    require(
        event == "end_target_turn"
        and "turn" in links
        and terms.pop("success_ends_on_target", None) is True,
        "retry scope",
    )
    return dict(
        owner="recipient",
        event="turn_end",
        occurrence="each",
        success="target",
        failure="retain",
    )


def lower(r, root, owners, spec):
    provider = one(
        (k for k in owners if "on_failure" in r.field(k, "semantics")), "save owner"
    )
    roles = r.field(provider, "semantics")
    require(
        roles
        == dict(
            on_failure="grant_condition",
            choice="caster_per_recipient_before_roll",
            recipient="selected",
            lifetime="spell_end",
        ),
        "grant binding",
    )
    require(
        spec["duration"]
        and spec["window"] is None
        and spec["feet"]
        and spec["level"] > 0,
        "timed ranged selection",
    )
    for owner in owners:
        require(
            [
                e["subject"]
                for e in r.g.edges
                if e["predicate"] == "has_rule" and e["object"] == owner
            ]
            == [root],
            "ambiguous provider",
        )
    base = r.mechanics(root)
    require(
        set(base) == {"range_feet", "base_targets", "requires_concentration"}
        and type(base["range_feet"]) is int
        and base["range_feet"] == spec["feet"]
        and type(base["base_targets"]) is int
        and base["base_targets"] > 0
        and base["requires_concentration"] is spec["concentration"],
        "root obligations",
    )
    more = set(owners) - {provider}
    if more:
        k = one(more, "growth provider")
        require(
            r.field(k, "semantics") == {"capacity": "slot"}
            and set(r.mechanics(k)) == {"base_slot", "extra_targets_per_slot"}
            and r.links(k, "uses_concept") == {root, "spell_higher_slot_level"},
            "growth terms",
        )
        profile = target_scaling.project(r.g, root)
        require(profile["policy_links"] == [k], "growth owner")
        r.proof.update(profile["proof"])
        spec["capacity"] = {k: profile[k] for k in target_scaling.FIELDS}
    else:
        spec["capacity"] = dict(
            base_targets=base["base_targets"],
            base_slot=spec["level"],
            extra_targets_per_slot=0,
        )
    terms = dict(r.mechanics(provider))
    links = r.links(provider, "uses_concept")
    retry = retry_policy(terms, links)
    choices = r.links(provider, "uses_concept", "caster_chosen_condition")
    expected = {root, "saving_throw", "creature", *choices}
    if retry:
        expected.add("turn")
    require(
        links == expected
        and choices
        and set(terms) == {"save", "visible_required", "choices"}
        and terms["save"]
        in (
            "Strength",
            "Dexterity",
            "Constitution",
            "Intelligence",
            "Wisdom",
            "Charisma",
        )
        and type(terms["visible_required"]) is bool,
        "save terms",
    )
    for item in ("creature", "saving_throw"):
        r.node(item)
    options = {k: sensory(r, k) for k in sorted(choices)}
    names = [v["name"] for v in options.values()]
    require(
        isinstance(terms["choices"], list)
        and all(isinstance(v, str) for v in terms["choices"])
        and len(set(names)) == len(names)
        and sorted(names) == sorted(terms["choices"]),
        "choice coverage",
    )
    spec["recipient"] = roles["recipient"]
    return dict(
        op="save_grant",
        ability=terms["save"],
        visible_required=terms["visible_required"],
        choice=roles["choice"],
        conditions=options,
        retry=retry,
    )
