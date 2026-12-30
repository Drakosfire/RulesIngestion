"""Compile source-backed collection gains as rules on a local choice domain.

The initial collection and recurring additions share a container. A second
feature may independently add a filtered subset to the same container.
"""

from .common_program import SCHEMA
from .progression import compile_ranks
from .rank_skills import sole
from .reviewed import canonical, digest, require


def positive(x):
    require(type(x) is int and x > 0, "positive collection limit")
    return x


def occurrence(g, port, track, key, owner):
    edge = sole(
        [
            e
            for e in g.edges
            if e["subject"] == key and e["predicate"] == "feature_evidence_for"
        ],
        "grant occurrence",
    )
    d = port["branches"][track]["definitions"][edge["anchor"]]
    require(
        d["owner"] == owner == edge["object"]
        and key in d["refs"]
        and positive(edge["rank"]) == d["rank"]
        and positive(g.nodes[key].get("class_level", edge["rank"])) == edge["rank"],
        "grant origin",
    )
    return edge


def proof(g, keys):
    witnesses = []
    for key in sorted(keys):
        refs = g.links(key, "supported_by")
        require(refs and refs <= g.evidence.keys(), "unwitnessed rule")
        witnesses.append([g.nodes[key], sorted(refs)])
    return digest(canonical(witnesses))


def schedules(g, port, include_branches=True):
    out = []
    for track, profile in sorted(port["selection"]["sources"].items()):
        if not profile["requires_collection"]:
            continue
        rules = g.links(track, "has_rule")
        growth = sole(
            [
                r
                for r in rules
                if "minimum_spellbook_spell_level" in g.nodes[r].get("mechanics", {})
            ],
            "collection additions",
        )
        links = g.links(growth, "uses_concept")
        start = sole(
            [r for r in links if g.nodes[r].get("op") == "distinct_subset"],
            "starting subset",
        )
        prepare = sole(
            [
                e["object"]
                for e in g.edges
                if e["subject"] == track and e["predicate"] == "selection_limits"
            ],
            "choice owner",
        )
        base = sole(
            [
                r
                for r in g.links(prepare, "uses_concept")
                if g.links(r, "selection_pool") == {start}
            ],
            "pool consumer",
        )
        pool = sole(list(g.links(start, "selection_pool")), "initial domain")
        table = port["tracks"][track]["table"]
        container = sole(
            list(
                links
                & g.links(prepare, "uses_concept")
                & g.links(start, "uses_concept")
            ),
            "collection origin",
        )
        initial = g.nodes[start]
        m = g.nodes[growth]["mechanics"]
        first = occurrence(g, port, track, start, track)
        event = occurrence(g, port, track, growth, track)
        tier = positive(g.nodes[pool]["list_tier"])
        require(
            prepare in rules
            and g.nodes[prepare]["mechanics"].get("requires_book_membership") is True
            and g.links(pool, "class_list_for") == {track}
            and tier == 1
            and table in links
            and track in links
            and first["rank"] == 1
            and first["anchor"] == event["anchor"]
            and canonical(initial["scope"])
            == canonical({"event": "initial_spellbook", track + "_level": 1})
            and initial.keys()
            == {"id", "count", "op", "pool", "scope", "selection_input", "type"}
            and g.nodes[base]["selection_input"] == "prepared"
            and positive(g.nodes[base]["slot_level_limit"]) == tier
            and g.nodes[prepare]["mechanics"]
            == dict(
                requires_book_membership=True,
                preparation_count_source=table,
                slot_level_source=table,
            )
            and initial["pool"] == "level_one_" + track + "_spells"
            and initial["selection_input"] == "book"
            and g.nodes[base]["pool"] == "character_spellbook"
            and g.nodes[base]["op"] == "distinct_subset"
            and initial["type"] == "Rule",
            "collection scope",
        )
        count = positive(initial["count"])
        rows = port["tracks"][track]["rows"]
        require(
            positive(g.nodes[base]["count"])
            == int(rows[0][profile["prepared"]])
            <= count
            and count <= sum(t == tier for t in profile["options"].values()),
            "initial capacity",
        )
        first_gain = positive(m["first_advance_" + track + "_level"])
        amount = positive(m["spells_per_" + track + "_level"])
        require(
            first_gain == 2
            and canonical(m)
            == canonical(
                {
                    "first_advance_" + track + "_level": first_gain,
                    "minimum_spellbook_spell_level": tier,
                    "requires_" + track + "_spell": True,
                    "slot_level_source": table,
                    "spells_per_" + track + "_level": amount,
                }
            ),
            "growth scope",
        )
        edge = dict(
            predicate="adds_to_collection",
            object=container,
            track=track,
            anchor=first["anchor"],
        )
        out.append(
            dict(
                edge,
                subject=start,
                at=1,
                trigger="entry",
                count=count,
                ceiling=tier,
                witness=proof(g, {pool, base, start, prepare}),
            )
        )
        out.append(
            dict(
                edge,
                subject=growth,
                at=first_gain,
                trigger="advance",
                count=amount,
                witness=proof(g, {start, growth, table}),
            )
        )
        if not include_branches:
            continue
        extensions = {
            e["subject"]
            for e in g.edges
            if e["predicate"] == "uses_concept" and e["object"] == growth
        }
        for key in sorted(extensions):
            m = g.nodes[key].get("mechanics", {})
            require("later_trigger" in m, "unresolved collection addition")
            owner = sole(list(g.links(key, "feature_evidence_for")), "specialization")
            require(
                g.links(owner, "subclass_of") == {track}
                and container in g.links(key, "uses_concept"),
                "wrong branch",
            )
            event = occurrence(g, port, track, key, owner)
            school = m["school"]
            initial_count = positive(m["initial_count"])
            cap = positive(m["initial_max_spell_level"])
            later = positive(m["later_count"])
            require(
                type(school) is str
                and school
                and canonical(m)
                == canonical(
                    {
                        "initial_count": initial_count,
                        "initial_max_spell_level": cap,
                        "later_count": later,
                        "later_requires_eligible_slot_level": True,
                        "later_trigger": "new_" + track + "_class_slot_level",
                        "school": school,
                        track + "_spell_required": True,
                    }
                ),
                "tier change",
            )
            eligible = sorted(
                k
                for k, t in profile["options"].items()
                if t > 0 and g.nodes[k]["school"] == school
            )
            require(
                len([k for k in eligible if profile["options"][k] <= cap])
                >= initial_count,
                "empty subset",
            )
            extension = dict(
                edge,
                subject=key,
                anchor=event["anchor"],
                allowed=eligible,
                at=event["rank"],
                witness=proof(g, {key, growth, *eligible}),
            )
            out.append(
                dict(extension, trigger="entry", count=initial_count, ceiling=cap)
            )
            # When a branch and a tier unlock together there is no witnessed
            # order. The optional same-event addition is never presumed.
            out.append(
                dict(
                    extension,
                    trigger="higher_tier",
                    count=later,
                    optional=True,
                    simultaneous="unresolved",
                )
            )
    return out


def verify(g, expected):
    actual = [e for e in g.edges if e["predicate"] == "adds_to_collection"]
    require(
        expected and sorted(map(canonical, actual)) == sorted(map(canonical, expected)),
        "collection schedule",
    )


def compile_collections(g):
    ranks = compile_ranks(g)
    expected = schedules(g, ranks["ports"]["progression"])
    verify(g, expected)
    entries = [
        {k: v for k, v in edge.items() if k not in ("witness", "predicate")}
        for edge in expected
    ]
    return dict(
        schema=SCHEMA,
        held=[],
        proof=digest(canonical(expected)),
        ports=dict(
            collections=dict(progression=digest(canonical(ranks)), entries=entries)
        ),
    )
