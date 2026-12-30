"""Reviewed SRD relationships. The runtime never reads a printed phrase."""

from semantic_lifting.reviewed import require
from semantic_lifting.srd_program import one


def attach(g, spec):
    root = one((k for k, n in g.nodes.items() if "rank_policy" in n), "rank root")
    policy = spec["policy"]
    table = one(
        g.links(policy, "uses_concept", "primary_ability_reference"), "overview"
    )
    overview = g.nodes[table]
    tracks = g.links(root, "rank_track")
    owners = {g.nodes[k]["definition_witness"]["title"]: k for k in tracks}
    require(len(owners) == len(tracks) == len(overview["rows"]), "class scope")
    require(
        not any(e["predicate"].startswith("entry_") for e in g.edges),
        "existing entry edges",
    )
    additions = []

    def add(s, p, o, **kw):
        additions.append(dict(subject=s, predicate=p, object=o, **kw))

    add(root, "entry_policy", policy)
    ids = overview["row_source_unit_ids"]
    require(len(ids) == len(tracks), "row evidence")
    for i, (label, _, phrase, _) in enumerate(overview["rows"]):
        require(
            label in owners and ids[i] in g.links(table, "supported_by"), "unbound row"
        )
        key = owners.pop(label)
        page = g.nodes[key]["definition_witness"]["page"]
        traits = one(
            (
                k
                for k, n in g.nodes.items()
                if n.get("rows")
                and [spec["heading"], phrase] in n["rows"]
                and any(
                    g.evidence[ref].get("pdf_page") == page
                    for ref in g.links(k, "supported_by")
                )
            ),
            "traits",
        )
        source = key + spec["source_suffix"]
        require(
            source in g.nodes and g.links(source, "supported_by"),
            "missing new track source",
        )
        add(key, "entry_source", source)
        add(source, "entry_requires", policy, owner=key)
        parts = phrase.split()
        require(len(parts) in (1, 3), "unreviewed requirement")
        join = "all" if len(parts) == 1 else spec["operators"].get(parts[1])
        require(join in ("all", "any"), "unknown join")
        add(key, "entry_traits", traits, mode=join, row=i, heading=spec["heading"])
        for j, name in enumerate(parts[::2]):
            ability = name.casefold()
            require(
                g.nodes.get(ability, {}).get("type") == "Concept"
                and g.nodes[ability].get("ability_label", name) == name,
                "unknown attribute",
            )
            g.nodes[ability].setdefault("ability_label", name)
            add(traits, "entry_score", ability, position=j, label=name)
    require(not owners, "missing entry")
    g.nodes[root]["rank_policy"]["entry"] = "all_held_and_new"
    g.edges.extend(additions)
    g.nodes[policy]["entry_binding"] = dict(
        operators=spec["operators"],
        threshold="minimum_primary_ability",
        scope="new_and_current_classes",
        table=table,
        refs=sorted(g.links(policy, "supported_by")),
    )
