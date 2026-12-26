"""Compile a spell-owned modifier of recorded AC. No creature or spell names."""

import blake3
from semantic_lifting.action_factory import casting_terms
from semantic_lifting.damage import Damage, positive
from semantic_lifting.elapsed_speed import duration
from semantic_lifting.reviewed import require
from semantic_lifting.srd_program import Slice


def extend(graph, patch):
    nodes = graph.nodes.copy()
    for attrs in patch["nodes"]:
        k = attrs["id"]
        require(nodes[k].keys() & attrs.keys() == {"id"}, "overwrite")
        nodes[k] = {**nodes[k], **attrs}
    edges = list(graph.edges)
    for e in patch["edges"]:
        require(
            e not in edges and e["subject"] in nodes and e["object"] in nodes,
            "invalid edge",
        )
        edges.append(e)
    return Slice(nodes, edges, graph.evidence)


def lower(g, key, units):
    r = Damage(g, {})
    root = r.node(key)
    owner = r.concept(key, "derived_defense")
    require(
        r.links(key, "has_rule") == {owner}
        and r.concept(key, "single_recipient") == "creature",
        "recipient",
    )
    require(
        {key, "armor_class"} <= r.links(owner, "uses_concept")
        and r.concept(owner, "overlap_policy") == "spell_effect_overlap",
        "property",
    )
    order = r.field("armor_class", "modifier_order")
    require(order == ["add", "minimum"], "order")
    ranking = r.mechanics("spell_effect_overlap")
    require(
        ranking.get("same_spell_combines") is False
        and ranking.get("distinct_spell_effects_add") is True
        and ranking.get("same_spell_priority") == ["potency", "recency"],
        "overlap",
    )
    require(
        set(r.node(owner)) == {"id", "type", "claim", "mechanics"}
        and "mechanics" not in root,
        "extra mechanics",
    )
    m = r.mechanics(owner)
    touch = root["range"] == "Touch"
    numeric = set(m) & {"ac_floor", "ac_bonus"}
    require(len(numeric) == 1, "ambiguous modifier")
    if touch:
        require(
            set(m) == numeric | {"requires_touch", "requires_willing"}
            and m["requires_touch"] is True
            and m["requires_willing"] is True,
            "touch",
        )
    else:
        require(
            set(m) == numeric | {"range_feet"}
            and root["range"] == f"{positive(m['range_feet'])} feet",
            "distance",
        )
    op, amount = (
        ("minimum", m["ac_floor"]) if "ac_floor" in m else ("add", m["ac_bonus"])
    )
    ability = r.concept(key, "casting_ability")
    cls = ability.removesuffix("_spell_ability")
    require(
        cls in root["classes"]
        and cls in r.links(key, "uses_concept")
        and r.field(ability, "mechanics.ability") == "Wisdom",
        "ability",
    )
    lists = [
        k
        for k in r.links(key, "uses_concept")
        if k.startswith(f"{cls}_level{root['level']}_list_")
    ]
    require(len(lists) == 1, "membership")
    table = r.node(lists[0])
    require(
        table["columns"][:2] == ["Spell", "School"]
        and [row[:2] for row in table["rows"] if row[0] == root["name"]]
        == [[root["name"], root["school"]]],
        "class list",
    )
    spec, modes = casting_terms(r, key)
    bound = duration(g, key, units)
    require(
        not modes
        and spec["level"] > 0
        and spec["price"] == spec["turn_limit"] == 1
        and bound["concentration"] == ("concentration" in r.links(key, "uses_concept")),
        "terms",
    )
    components = root["components"]
    require(
        root["casting_time"] == "Bonus Action"
        and components.startswith("V, S, M (")
        and "GP" not in components
        and "consum" not in components
        and "spell_component_material" in r.links(key, "uses_concept"),
        "components",
    )
    for node in (key, owner):
        for ref in r.proof[node]:
            require(
                ref in units
                and blake3.blake3(units[ref].encode()).hexdigest()
                == g.evidence[ref]["content_hash"],
                "source",
            )
    spec.update(
        op="derived_ac",
        caster=cls,
        ability=r.field(ability, "mechanics.ability"),
        casting_time=root["casting_time"],
        range=root["range"],
        requires_willing=touch,
        components=components,
        concentration=bound["concentration"],
        seconds=bound["seconds"],
        rounds=bound["rounds"],
        base_targets=1,
        extra_targets_per_slot=0,
        modifier=dict(
            property="armor_class", operator=op, value=positive(amount), order=order
        ),
        ranking=ranking,
    )
    return dict(
        id=key, steps=[spec], proof={**r.proof, **bound["proof"]}, edges=sorted(r.edges)
    )


def discover(g, roots, units):
    return {
        k: lower(g, k, units)
        for k in sorted(roots)
        if g.links(k, "uses_concept", "derived_defense")
    }
