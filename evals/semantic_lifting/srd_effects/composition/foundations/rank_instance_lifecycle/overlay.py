"""Map reviewed evidence roles, preserving both page fragments on the joined rule."""

from semantic_lifting.rank_instance_lifecycle import witness
from semantic_lifting.reviewed import digest, require
from ..rank_attunement.reader import columns

ENDING = "bb35d12e4b822c06d8cdbd0563a23ff75ccb21f0d9d7126fccad7b2b646dc90c"
EARLY = "magic_item_attunement_ending_partial"
LATE = "magic_item_attunement_ending_voluntary"
BOTH = "magic_item_attunement_ending_other"
ROOT = "magic_item_attunement"
CLOCK = "short_rest"


def pages(path):
    doc = columns(path, {102, 103})
    first = " ".join(text for y, _, _, text in doc[102, 1] if y >= 678)
    second = " ".join(text for y, _, _, text in doc[103, 0] if y <= 65)
    return first, second


def recover(g, units, book, parts):
    require(
        ENDING in g.evidence
        and g.evidence[ENDING]["pdf_page"] == 102
        and units[ENDING] == "Ending Attunement — " + " ".join(parts),
        "joined ending",
    )
    first, second = [
        f"pdf:{book}:{n}:{digest(s.encode())}" for n, s in enumerate(parts, 102)
    ]
    recovered = []
    for key, expected in [(EARLY, {first}), (LATE, {second}), (BOTH, {first, second})]:
        edges = [
            e
            for e in g.edges
            if e["subject"] == key and e["predicate"] == "supported_by"
        ]
        require(
            len(edges) == len(expected) and g.links(key, "supported_by") == expected,
            "ending page mismatch",
        )
        for e in edges:
            e["predicate"] = "located_by"
            recovered.append(e)
        recovered.append(dict(subject=key, predicate="supported_by", object=ENDING))
        g.edges.append(recovered[-1])
    return recovered


def settle(g, units):
    terms = []

    def bind(role, source, target, **fields):
        terms.append(
            dict(
                subject=source,
                predicate="instance_term",
                object=target,
                role=role,
                fields=fields,
            )
        )

    bind(
        "interval",
        "glossary_short_rest_requirements",
        CLOCK,
        duration="duration_minutes",
        minimum="minimum_starting_hp",
    )
    bind("interrupt", "glossary_short_rest_interrupt", CLOCK, events="interruptions")
    bind(
        "begin",
        "magic_item_attune_rest",
        ROOT,
        fail_on_interrupt="interruption_fails",
        contact="requires_physical_contact",
        exclusive="requires_single_item_focus",
        distinct="must_differ_from_identification_rest",
    )
    bind(
        "inspect",
        "magic_item_identification",
        CLOCK,
        reveals_block="rest_reveals_curse",
    )
    bind(
        "terminate",
        EARLY,
        ROOT,
        distance="distance_must_exceed_feet",
        hours="minimum_continuous_hours",
        death="ends_on_death",
        prerequisite="ends_when_prerequisite_lost",
    )
    bind("replace", BOTH, ROOT, event="ends_on")
    bind(
        "release",
        LATE,
        ROOT,
        focused="requires_focused_short_rest",
        blocked="blocked_if_cursed",
    )
    bind("block", "magic_item_curse_unattune", LATE)
    terms.append(
        dict(
            subject=ROOT,
            predicate="instance_lifecycle",
            object=CLOCK,
            witness=witness(g, units, terms),
        )
    )
    g.edges.extend(terms)
    return terms
