"""Lower source-local replacement clocks separately from new choice capacity."""

from .reviewed import canonical, digest, require


def change_rules(g, root, choices, cite):
    enabled = g.nodes[root]["rank_policy"].get("changes")
    links = [e for e in g.edges if e["predicate"] == "selection_change"]
    if "changes" not in g.nodes[root]["rank_policy"]:
        require(not links, "undeclared change policy")
        return None
    require(enabled is True and choices and links, "change scope")
    sources = choices["sources"]
    require(
        len(links) == len(sources) and {e["subject"] for e in links} == sources.keys(),
        "incomplete change sources",
    )
    policy = {}
    used = set()
    for edge in links:
        require(
            set(edge) == {"subject", "predicate", "object", "summary", "witness"},
            "change fields",
        )
        owner, rule, summary = (edge[k] for k in ("subject", "object", "summary"))
        require(rule != summary and not {rule, summary} & used, "duplicate witness")
        used.update((rule, summary))
        detail = cite(rule)
        overview = cite(summary)
        m = detail.get("mechanics")
        require(
            isinstance(m, dict)
            and owner in g.links(summary, "uses_concept")
            and overview.get("class", "").lower() == owner
            and m.get("spell_class", owner) == owner
            and digest(canonical([owner, rule, detail, summary, overview]))
            == edge["witness"],
            "change witness",
        )
        events = [m[k] for k in ("trigger", "event") if k in m]
        limits = [
            m[k]
            for k in ("max_replacements", "maximum_replacements", "count")
            if k in m
        ]
        collection = sources[owner]["requires_collection"]
        eligibility = "requires_eligible_" + owner + "_spell"
        allowed = {"trigger", "event", "spell_class"}
        if collection:
            allowed.update(("preserves_preparation_count", "replacement_source"))
        else:
            allowed.update(
                ("max_replacements", "maximum_replacements", "count", eligibility)
            )
        require(
            m.keys() <= allowed and m.get(eligibility, True) is True,
            "unhandled change condition",
        )
        if collection:
            require(
                not limits
                and m.get("preserves_preparation_count") is True
                and m.get("replacement_source") == "spellbook"
                and "spellbook" in g.links(rule, "uses_concept"),
                "collection change",
            )
            limits.append("any")
        else:
            require("replacement_source" not in m, "unexpected change source")
        advance = events == ["gain_" + owner + "_level"]
        require(advance or events == ["finish_long_rest"], "unrecognized change clock")
        require(
            len(limits) == 1
            and (limits[0] == "any" or type(limits[0]) is int and limits[0] == 1),
            "unrecognized change count",
        )
        any_count = limits[0] == "any"
        require(
            overview.get("when")
            == ("Gain a level" if advance else "Finish a Long Rest")
            and overview.get("number") == ("Any" if any_count else "One"),
            "change disagreement",
        )
        policy[owner] = dict(
            event="advance" if advance else "refresh",
            limit="all" if any_count else "one",
        )
    return policy
