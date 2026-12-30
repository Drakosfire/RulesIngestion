"""Link unconditional, capacity-exempt selections to earned feature occurrences.

Other terms of the same feature, including payments, are intentionally
outside this projection. No title-based lookup at runtime.
"""

from .common_program import SCHEMA
from .progression import compile_ranks
from .rank_selections import normalized
from .rank_skills import sole
from .reviewed import canonical, digest, require

EXEMPT = {
    "counts_against_prepared_limit",
    "counts_toward_prepared_limit",
    "counts_against_spellcasting_limit",
    "counts_against_pact_preparation",
}


def exemption(g, key, track):
    m = g.nodes[key]["mechanics"]
    charge = sole(list(EXEMPT & m.keys()), "capacity clause")
    tags = {"counts_as_" + track + "_spell", "counts_as_" + track + "_spells"}
    require(
        m[charge] is False
        and m.keys() <= {charge, "spell_class", "counts_as", "source", *tags},
        "unsupported capacity rule",
    )
    identities = [m[k] for k in ("spell_class", "counts_as") if k in m]
    for tag in tags & m.keys():
        require(m[tag] is True, "grant attribution")
        identities.append(track)
    require(
        sole(identities, "grant source").lower() == track
        and m.get("source", "other_" + track + "_feature")
        == "other_" + track + "_feature",
        "wrong source",
    )
    refs = g.links(key, "uses_concept")
    require(
        track in refs
        or any(g.links(ref, "feature_evidence_for") == {track} for ref in refs),
        "unbound source",
    )


def thresholds(n, track, start, stop, policy, spells, labels):
    m = n.get("mechanics", {})
    require(type(m) is dict, "grant mechanics")
    if "rows" not in n:
        keys = set(m) & {"always_prepared", "always_prepared_spell"}
        field = sole(list(keys), "direct grant")
        require(
            m.keys()
            <= {
                field,
                "language",
                "optional_second_target_within_ft",
                "requires_ordinary_target_legality",
                "slot_free_uses",
                "reset_event",
                "cast_without_slot",
                "automatically_succeeds_on_spell_save",
                "refresh",
                "retains_other_casting_rules",
                "slot_cost",
                "spell",
                "target",
                "uses",
            },
            "unsupported direct restriction",
        )
        value = m[field]
        require(value is True or "spell" not in m, "conflicting grant")
        if value is True:
            value = m.get("spell")
        ids = value if type(value) is list else [value]
        require(
            ids
            and all(type(k) is str for k in ids)
            and len(set(ids)) == len(ids)
            and set(ids) == spells,
            "grant references",
        )
        return {key: start for key in ids}

    require(
        n["columns"]
        in (
            [track.title() + " Level", "Spells"],
            [track.title() + " Level", "Prepared Spells"],
        ),
        "table owner",
    )
    basis = sole(
        [m[k] for k in ("level_basis", "threshold_source") if k in m], "table clock"
    )
    require(
        basis == track + "_level"
        and m.get("ordinary_preparation_rule", policy) == policy
        and (m.get("grant") == "always_prepared" or m.get("always_prepared") is True)
        and m.get("grant", "always_prepared") == "always_prepared"
        and m.get("always_prepared", True) is True
        and all(
            m.get(k, False) is False
            for k in (
                "counts_against_pact_preparation",
                "counts_against_ordinary_preparation",
                "grants_free_cast",
            )
        )
        and m.keys()
        <= {
            "grant",
            "always_prepared",
            "ordinary_preparation_rule",
            "level_basis",
            "threshold_source",
            "counts_against_pact_preparation",
            "counts_against_ordinary_preparation",
            "grants_free_cast",
        },
        "table schedule",
    )
    titles = {normalized(labels[k]): k for k in spells}
    found = {}
    last = 0
    for raw, cell in n["rows"]:
        require(
            type(raw) is str
            and raw.isdecimal()
            and last < int(raw) <= stop
            and (last or int(raw) == start),
            "threshold",
        )
        last = int(raw)
        for name in cell.split(", "):
            key = titles.get(normalized(name))
            require(key and key not in found, "table identity")
            found[key] = last
    require(found and found.keys() == spells, "incomplete table")
    return found


def fixed_links(g, port, only=None):
    labels = port["selection"]["labels"]
    out = []
    for e in g.edges:
        if e["predicate"] != "feature_evidence_for":
            continue
        key = e["subject"]
        if only is not None and key not in only:
            continue
        linked = g.links(key, "uses_concept")
        spells = linked & labels.keys()
        clauses = [
            ref
            for ref in linked
            if EXEMPT & g.nodes.get(ref, {}).get("mechanics", {}).keys()
        ]
        if not spells or not clauses:
            continue
        n = g.nodes[key]
        if {"choices", "choice_count", "choice_levels"} & n.get("mechanics", {}).keys():
            continue
        require(
            type(e["rank"]) is int
            and n.get("type") == "Rule"
            and type(n.get("class_level")) is int,
            "grant type",
        )
        owner = e["object"]
        track = (
            owner
            if owner in port["tracks"]
            else sole(list(g.links(owner, "subclass_of")), "branch track")
        )
        policy = sole(clauses, "capacity rule")
        exemption(g, policy, track)
        milestone = port["branches"][track]["definitions"][e["anchor"]]
        require(
            milestone["owner"] == owner
            and key in milestone["refs"]
            and milestone["rank"] == e["rank"] == n.get("class_level")
            and track in port["selection"]["sources"],
            "occurrence mismatch",
        )
        counts = thresholds(
            n,
            track,
            e["rank"],
            len(port["tracks"][track]["rows"]),
            policy,
            spells,
            labels,
        )
        proof = []
        for id_ in [key, policy] + sorted(spells):
            witnesses = g.links(id_, "supported_by")
            require(witnesses and witnesses <= g.evidence.keys(), "grant evidence")
            proof.append([g.nodes[id_], sorted(witnesses)])
        witness = digest(canonical([e, proof]))
        for spell, rank in sorted(counts.items()):
            out.append(
                dict(
                    subject=key,
                    predicate="grants_outside_limit",
                    object=spell,
                    owner=owner,
                    track=track,
                    anchor=e["anchor"],
                    rank=rank,
                    policy=policy,
                    witness=witness,
                )
            )
    require(
        len({(e["subject"], e["object"]) for e in out}) == len(out),
        "duplicate fixed grant",
    )
    return sorted(out, key=lambda e: (e["subject"], e["object"]))


def verify(g, expected):
    actual = [e for e in g.edges if e["predicate"] == "grants_outside_limit"]
    require(
        expected
        and len(actual) == len(expected)
        and sorted(map(canonical, actual)) == sorted(map(canonical, expected)),
        "fixed grant coverage",
    )


def compile_fixed(g):
    previous = compile_ranks(g)
    port = previous["ports"]["progression"]
    edges = fixed_links(g, port)
    verify(g, edges)
    entries = [
        dict(
            track=e["track"],
            anchor=e["anchor"],
            source=e["subject"],
            choice=e["object"],
            rank=e["rank"],
        )
        for e in edges
    ]
    return dict(
        schema=SCHEMA,
        held=[],
        proof=digest(canonical(edges)),
        ports=dict(
            fixed_choices=dict(progression=digest(canonical(previous)), entries=entries)
        ),
    )
