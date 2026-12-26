"""Discover maintained grants with repeated recipient saves from owned roles."""

import blake3
from semantic_lifting.action_factory import casting_terms
from semantic_lifting.damage import Damage, positive
from semantic_lifting.elapsed_speed import duration
from semantic_lifting.reviewed import require, digest
from semantic_lifting.sense_grants import membership
from semantic_lifting.srd_program import Slice


def join_headers(graph, joins, units, pdf):
    """Reconcile physical locators with joined header units without discarding provenance."""
    edges = list(graph.edges)
    for item in joins:
        key = item["subject"]
        locators = item["locators"]
        refs = graph.links(key, "supported_by")
        header = item["header"]
        effect = graph.concept(key, "recurring_save")
        (title,) = refs - set(locators)
        (body,) = graph.links(effect, "supported_by")
        require(
            len(locators) == 2 and set(locators) < refs and header in graph.evidence,
            "split header",
        )
        left, sep, right = units[header].partition(" Components:")
        sentence, period, _ = units[body].partition(".")
        require(sep and period, "split evidence")
        anchors = [
            units[title].replace(" — ", " ", 1) + " " + left,
            "Components:" + right + " " + sentence + period,
        ]
        page = graph.evidence[title]["pdf_page"]
        require(
            graph.evidence[body]["pdf_page"] == page + 1
            and locators
            == [
                f"pdf:{pdf}:{page + i}:" + digest(t.encode())
                for i, t in enumerate(anchors)
            ],
            "locator mismatch",
        )
        edges = [
            dict(e, predicate="located_by")
            if e["subject"] == key
            and e["predicate"] == "supported_by"
            and e["object"] in locators
            else e
            for e in edges
        ]
        edges.append(dict(subject=key, predicate="supported_by", object=header))
    return Slice(graph.nodes, edges, graph.evidence)


def lower(g, key, units):
    r = Damage(g, {})
    owner = r.concept(key, "recurring_save")
    scale = r.concept(owner, "recipient_growth")
    require(
        r.links(key, "has_rule") == {owner, scale} and owner != scale, "unbound rider"
    )
    root = r.node(key)
    membership(r, key, root)
    spec, modes = casting_terms(r, key)
    require(
        not modes and spec["price"] == spec["turn_limit"] == 1 and spec["level"] > 0,
        "cost",
    )
    node = r.node(owner)
    require(
        set(node)
        == set(
            "id type claim mechanics base_targets requires_visible repeat_success repeat_failure maintenance".split()
        )
        and node["requires_visible"] is True
        and node["repeat_success"] == "target"
        and node["repeat_failure"] == "retain"
        and node["maintenance"] == "concentration",
        "lifetime",
    )
    m = r.mechanics(owner)
    require(
        set(m)
        == set(
            "creature_type failed_condition range_feet retry save target_kind".split()
        )
        and m["target_kind"] == "creature"
        and m["retry"] == "end_of_own_turn"
        and m["save"] in ("Wisdom", "Charisma", "Constitution", "Intelligence")
        and (
            m["creature_type"] is None
            or isinstance(m["creature_type"], str)
            and m["creature_type"]
        ),
        "save",
    )
    require(
        root["range"] == str(positive(m["range_feet"])) + " feet"
        and root["casting_time"] == "Action"
        and "concentration" in r.links(key, "uses_concept")
        and "saving_throw" in r.links(owner, "uses_concept"),
        "terms",
    )
    growth = r.mechanics(scale)
    require(
        set(growth) == {"base_slot", "extra_targets_per_level"}
        and growth["base_slot"] == spec["level"]
        and "spell_higher_slot_level" in r.links(scale, "uses_concept"),
        "growth",
    )
    condition = r.concept(owner, "failed_save_condition")
    require(
        r.node(condition)["kind"] == "Condition"
        and condition == "glossary_" + m["failed_condition"].lower(),
        "condition identity",
    )
    consequence = r.concept(condition, "consequences")
    require(
        r.concept(consequence, "implies") == "incapacitated"
        and condition in r.links(consequence, "uses_concept"),
        "condition chain",
    )
    r.node("incapacitated")
    terms = r.mechanics(consequence)
    require(
        terms.get("attack_advantage") is True
        and r.field(consequence, "speed_ceiling") == 0
        and r.field(consequence, "automatic_save_failure") == ["Strength", "Dexterity"],
        "condition behavior",
    )
    bound = duration(g, key, units)
    require(bound["maximum"] and bound["concentration"], "duration")
    components = root["components"]
    require(
        components.startswith("V, S, M (")
        and "GP" not in components
        and "consum" not in components.lower()
        and "material_requirement" not in root
        and "spell_component_material" in r.links(key, "uses_concept")
        and r.field(
            "spell_component_material", "mechanics.consumed_only_if_description_says"
        )
        is True,
        "material",
    )
    require(
        units[bound["source"]]
        == f"Casting Time: Action Range: {root['range']} Components: {components} Duration: {root['duration']}",
        "header",
    )
    for k in [key, owner, scale, consequence]:
        for ref in r.proof[k]:
            require(
                ref in units
                and blake3.blake3(units[ref].encode()).hexdigest()
                == g.evidence[ref]["content_hash"],
                "changed evidence",
            )
    spec.update(
        op="recurring_save",
        ability="Intelligence",
        save=m["save"],
        visible=True,
        creature_type=m["creature_type"],
        range_feet=m["range_feet"],
        components=components,
        casting_time=root["casting_time"],
        concentration=True,
        rounds=bound["rounds"],
        seconds=bound["seconds"],
        base_targets=positive(node["base_targets"]),
        extra_targets_per_slot=positive(growth["extra_targets_per_level"]),
        retry=dict(
            event="turn_end",
            owner="recipient",
            occurrence="each",
            success=node["repeat_success"],
            failure=node["repeat_failure"],
        ),
        on_failure=dict(
            name=m["failed_condition"],
            incapacitated=True,
            speed_ceiling=r.field(consequence, "speed_ceiling"),
            automatic_save_failure=r.field(consequence, "automatic_save_failure"),
            attack_roll_modifiers=["incoming_advantage"],
            critical_distance_ft=positive(terms["critical_distance_ft"]),
        ),
    )
    return dict(
        id=key, steps=[spec], proof={**r.proof, **bound["proof"]}, edges=sorted(r.edges)
    )


def discover(g, roots, units):
    found = {}
    for k in sorted(roots):
        if g.links(k, "uses_concept", "recurring_save"):
            found[k] = lower(g, k, units)
    return found
