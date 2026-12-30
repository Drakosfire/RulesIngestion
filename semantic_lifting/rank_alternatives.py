"""Lower witnessed alternatives and later requirements from earned occurrences."""

from .common_program import SCHEMA
from .progression import compile_ranks
from .rank_collections import occurrence, proof
from .rank_skills import sole
from .reviewed import canonical, digest, require


def replacement_events(graph, units, key, owner, options, events):
    links = graph.links(key, "uses_concept")
    require({owner, *options} <= links, "missing owner or option reference")
    origins = links - {owner, *options}
    require(
        type(events) is list
        and events
        and all(type(k) is str for k in events)
        and len(events) == len(set(events))
        and set(events) == {"finish_" + k for k in origins},
        "unbound replacement event",
    )
    for origin in origins:
        node = graph.nodes.get(origin, {})
        require(
            node.get("id") == origin and node.get("type") == "Concept", "event concept"
        )
        refs = graph.links(origin, "supported_by")
        require(
            refs
            and refs <= graph.evidence.keys()
            and all(isinstance(units.get(r), str) and units[r].strip() for r in refs),
            "missing event evidence",
        )
    return {event: event.removeprefix("finish_") for event in sorted(events)}


def rules(graph, units, port, tracks=None):
    """Use typed option references. The printed subheading is display text only."""
    origins = {}
    for track, schedule in port["branches"].items():
        for anchor, detail in schedule["definitions"].items():
            for key in detail["refs"]:
                require(key not in origins, "ambiguous alternative origin")
                origins[key] = (track, detail["owner"], anchor, detail["rank"])
    groups = {}
    members = {}
    dependent = {}

    def check_origin(key):
        track, owner, anchor, rank = origins[key]
        node = graph.nodes[key]
        require(
            node.get("type") == "Rule" and node.get("id") == key, "feature identity"
        )
        edge = occurrence(graph, port, track, key, owner)
        require((edge["anchor"], edge["rank"]) == (anchor, rank), "feature location")
        ref = sole(list(graph.links(key, "supported_by")), "option evidence")
        require(
            ref in graph.evidence
            and isinstance(units.get(ref), str)
            and units[ref].strip(),
            "missing option text",
        )
        return units[ref]

    for key, (track, owner, anchor, rank) in sorted(origins.items()):
        if tracks is not None and track not in tracks:
            continue
        m = graph.nodes[key].get("mechanics", {})
        if "requires_choice" in m and type(m["requires_choice"]) is not bool:
            require(type(m["requires_choice"]) is str, "requirement type")
            dependent[key] = m["requires_choice"]
        if not {"pick_count", "options", "replace_events"}.intersection(m):
            continue
        check_origin(key)
        change = "replace_events" in m
        if change:
            require(
                set(m) == {"choice_count", "options", "replace_events"},
                "unclassified alternative changes",
            )
            count = m["choice_count"]
        else:
            require(
                "pick_count" in m
                and set(m)
                <= {"pick_count", "options", "older_subclass_duplicate_policy"}
                and m.get("older_subclass_duplicate_policy", "use_only_selected_option")
                == "use_only_selected_option",
                "unsupported option constraint",
            )
            count = m["pick_count"]
        ids = m.get("options")
        require(
            type(ids) is list
            and all(type(x) is str and x for x in ids)
            and len(ids) == len(set(ids))
            and type(count) is int
            and 0 < count < len(ids),
            "alternative cardinality",
        )
        options = {}
        for item in ids:
            require(
                item != key
                and item not in members
                and origins.get(item) == origins[key]
                and key in graph.links(item, "uses_concept"),
                "alternative ownership",
            )
            title, sep, _ = check_origin(item).partition(". ")
            require(
                sep
                and title.strip()
                and title == title.strip()
                and title not in options.values(),
                "ambiguous heading",
            )
            options[item] = title
            members[item] = key
        groups[key] = dict(
            track=track,
            owner=owner,
            anchor=anchor,
            rank=rank,
            count=count,
            options=options,
            consequences={},
        )
        if change:
            # A single observed option can be replaced at a named boundary.
            # Larger sets need an explicit replacement allowance.
            require(count == 1 and len(ids) == 2, "ambiguous replacement limit")
            groups[key]["replace"] = replacement_events(
                graph, units, key, owner, ids, m["replace_events"]
            )

    require(
        groups
        and not (
            set(groups) & set(members) or set(dependent) & (set(groups) | set(members))
        ),
        "overlapping roles",
    )
    for key, option in sorted(dependent.items()):
        require(option in members, "unbound requirement")
        group = groups[members[option]]
        track, owner, anchor, rank = origins[key]
        require(
            (track, owner) == (group["track"], group["owner"]) and rank > group["rank"],
            "upgrade ownership",
        )
        check_origin(key)
        referenced = graph.links(key, "uses_concept") & members.keys()
        require(not referenced or referenced == {option}, "contradictory requirement")
        group["consequences"][key] = dict(option=option, anchor=anchor, rank=rank)
    return groups


def compile_alternatives(graph, units):
    ranks = compile_ranks(graph)
    groups = rules(graph, units, ranks["ports"]["progression"])
    identities = set(groups)
    for group in groups.values():
        identities.update(group["options"])
        identities.update(group["consequences"])
        identities.update(group.get("replace", {}).values())
    return dict(
        schema=SCHEMA,
        held=[],
        proof=digest(canonical([proof(graph, identities), groups])),
        ports=dict(
            alternatives=dict(progression=digest(canonical(ranks)), groups=groups)
        ),
    )
