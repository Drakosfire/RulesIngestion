"""Lower witnessed alternatives and later requirements from earned occurrences."""

from .common_program import SCHEMA
from .progression import compile_ranks
from .rank_collections import occurrence, proof
from .rank_skills import sole
from .reviewed import canonical, digest, require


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
        if "pick_count" not in m:
            if "options" in m:
                require(
                    set(m) == {"choice_count", "options", "replace_events"}
                    and m["replace_events"],
                    "unclassified alternatives",
                )
            continue
        check_origin(key)
        require(
            set(m) <= {"pick_count", "options", "older_subclass_duplicate_policy"}
            and m.get("older_subclass_duplicate_policy", "use_only_selected_option")
            == "use_only_selected_option",
            "unsupported option constraint",
        )
        ids = m.get("options")
        require(
            type(ids) is list
            and all(type(x) is str and x for x in ids)
            and len(ids) == len(set(ids))
            and type(m["pick_count"]) is int
            and 0 < m["pick_count"] < len(ids),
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
            count=m["pick_count"],
            options=options,
            consequences={},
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
    return dict(
        schema=SCHEMA,
        held=[],
        proof=digest(canonical([proof(graph, identities), groups])),
        ports=dict(
            alternatives=dict(progression=digest(canonical(ranks)), groups=groups)
        ),
    )
