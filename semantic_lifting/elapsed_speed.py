"""Source-checked duration bounds and additive Speed contributions only."""

import re

from semantic_lifting.attacks import hit_rider
from semantic_lifting.damage import Damage, positive
from semantic_lifting.reviewed import require, canonical
from semantic_lifting.target_scaling import FIELDS, project

HEADER = re.compile(
    r"(?:(Concentration,? up to|Up to) )?([1-9][0-9]*) (round|minute|hour|day)(s?)"
)


def duration(graph, key, units):
    r = Damage(graph, {})
    require(r.node(key).get("kind") == "Spell", "not a spell")
    value = r.field(key, "duration")
    match = HEADER.fullmatch(value) if isinstance(value, str) else None
    require(match is not None, "not finite")
    prefix, amount, unit, plural = match.groups()
    count = int(amount)
    require((count != 1) == bool(plural), "unit agreement")
    sources = [
        i
        for i in r.proof[key]
        if re.search(r"(?:^|\s)Duration: " + re.escape(value) + r"\Z", units.get(i, ""))
    ]
    require(len(sources) == 1, "duration evidence")
    seconds = positive(r.field("combat_round_duration", "mechanics.approx_seconds"))
    require(seconds == 6, "unreviewed round length")
    total = count * {"round": seconds, "minute": 60, "hour": 3600, "day": 86400}[unit]
    concentration = bool(prefix and prefix.startswith("Concentration"))
    if concentration:
        r.node("glossary_concentration_duration")
    return dict(
        seconds=total,
        rounds=total // seconds,
        maximum=bool(prefix),
        concentration=concentration,
        source=sources[0],
        proof=r.proof,
    )


def speed(graph, key, units):
    r = Damage(graph, {})
    require(r.node(key).get("kind") == "Spell", "not a spell")
    rule = r.single(key, "has_rule")
    terms = dict(r.mechanics(rule))
    require(
        {
            e["subject"]
            for e in graph.edges
            if e["object"] == rule and e["predicate"] == "has_rule"
        }
        == {key},
        "shared provider",
    )
    for concept in ("movement_speed_source", "glossary_speed_change_special"):
        r.node(concept)
    overlap = "spell_effect_overlap"
    ranking = r.mechanics(overlap)
    require(
        canonical(ranking)
        == canonical(
            dict(
                distinct_spell_effects_add=True,
                incomparable_potency="unresolved",
                same_spell_combines=False,
                same_spell_priority=["potency", "recency"],
            )
        )
        and r.field(overlap, "window") == "start_inclusive_end_exclusive",
        "overlap",
    )
    if "speed_reduction_feet" in terms:
        require(
            "speed_increase_feet" not in terms
            and r.concept(key, "attack_effect") == rule,
            "conflicting rider",
        )
        rider = hit_rider(r, rule, terms)["on_hit"]
        return dict(
            delta=-rider["feet"],
            expires=rider["expires"],
            trigger="hit",
            special=rider["include_special"],
            ranking=ranking,
            proof=r.proof,
        )
    require(
        set(terms) == {*FIELDS, "requires_touch", "speed_increase_feet"}
        and terms["requires_touch"] is True
        and r.field(key, "range") == "Touch"
        and rule not in graph.links(key, "uses_concept", "attack_effect")
        and "speed_trigger" not in r.node(rule),
        "not an unconditional touch increase",
    )
    bound = duration(graph, key, units)
    require(not bound["maximum"], "conditional time")
    return dict(
        delta=positive(terms["speed_increase_feet"]),
        expires="elapsed",
        duration=bound,
        targets=project(graph, key),
        trigger="touch",
        special=True,
        ranking=ranking,
        proof=r.proof,
    )
