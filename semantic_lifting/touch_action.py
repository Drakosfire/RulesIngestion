"""Compile touch grants on supported creature rows. The host confirms eligibility."""

from collections import defaultdict
from semantic_lifting.action_factory import casting_terms
from semantic_lifting.damage import Damage
from semantic_lifting.elapsed_speed import speed
from semantic_lifting.reviewed import canonical, require, Review


def wizard_members(graph):
    """A reciprocal unique identity join, never evidence of preparation."""
    r = Damage(graph, {})
    table = r.node("wizard_list")
    require(
        table["identity_column"] == "Spell"
        and table["columns"][:2] == ["Spell", "School"]
        and type(table["level"]) is int
        and table["level"] == 1
        and r.concept("wizard_list", "defined_pool") == "wizard_spell_list",
        "wrong list",
    )
    ability = r.node("wizard_ability")
    require(
        ability.get("feature_scope") == "wizard_spellcasting"
        and ability.get("ability_kind") == "fixed"
        and ability.get("ability") == "INT"
        and r.concept("wizard_ability", "source") == "wizard",
        "ability",
    )
    require(
        set(table["membership_roles"])
        == {"member", "listed_spell_identity_not_grant_or_preparation"},
        "list identity roles",
    )
    explicit = set().union(
        *(
            graph.links("wizard_list", "uses_concept", role)
            for role in table["membership_roles"]
        )
    )
    matches = defaultdict(list)
    for key, n in graph.nodes.items():
        if (
            n.get("kind") == "Spell"
            and type(n.get("level")) is int
            and n["level"] == table["level"]
        ):
            matches[n["name"]].append(key)
    result = set()
    for name, school, *_ in table["rows"]:
        if len(matches[name]) != 1 or sum(row[0] == name for row in table["rows"]) != 1:
            continue
        key = matches[name][0]
        n = graph.nodes[key]
        refs = graph.links(key, "supported_by")
        if (
            n.get("school") == school
            and "wizard" in n["classes"]
            and ("wizard" in graph.links(key, "uses_concept") or key in explicit)
            and refs
            and refs <= graph.evidence.keys()
        ):
            result.add(key)
    return result


def lower(graph, key, units, members):
    require(key in members, "missing list identity")
    r = Damage(graph, {})
    root = r.node(key)
    owner = r.single(key, "has_rule")
    effect = r.node(owner)
    require(
        root.keys()
        == {
            "id",
            "kind",
            "name",
            "type",
            "level",
            "casting_time",
            "duration",
            "range",
            "classes",
            "school",
            "components",
            "claim",
        }
        and root["casting_time"] == "Action"
        and root["components"]
        and root["range"] == "Touch"
        and effect.keys() == {"id", "type", "claim", "mechanics"}
        and effect["type"] == "Rule"
        and r.links(owner, "uses_concept") == {key, "spell_higher_slot_level"},
        "unsupported touch terms",
    )
    components = {"V": "verbal", "S": "somatic", "M": "material"}
    symbols = root["components"].split(" (", 1)[0].split(", ")
    require(all(x in components for x in symbols), "component syntax")
    ordinary = {
        *root["classes"],
        "spell_school_" + root["school"].lower(),
        *("spell_component_" + components[x] for x in symbols),
    }
    observed = set()
    for edge in graph.edges:
        if edge["subject"] not in (key, owner) or edge["predicate"] == "supported_by":
            continue
        role = edge.get("role")
        if edge["subject"] == owner:
            require(
                edge["predicate"] == "uses_concept" and role is None,
                "unknown effect relation",
            )
        elif edge["predicate"] == "has_rule":
            require(role is None, "unknown rule role")
        elif edge["predicate"] == "uses_concept":
            if role is None:
                observed.add(edge["object"])
            else:
                require(
                    role
                    in (
                        "listed_in_not_prepared",
                        "spell_list_membership_preparation_not_asserted",
                    )
                    and any(
                        edge["object"].startswith(cls + "_")
                        for cls in root["classes"]
                        if cls != "wizard"
                    ),
                    "competing class or effect",
                )
        else:
            require(False, "unknown relation")
    require(observed == ordinary, "incomplete root")
    spec, modes = casting_terms(r, key)
    require(
        not modes
        and canonical([spec["price"], spec["turn_limit"]]) == b"[1,1]"
        and r.field(
            "spell_slot_expenditure", "mechanics.requires_slot_at_least_spell_level"
        )
        is True
        and r.field(
            r.single("spell_slot_expenditure", "turn_limit"),
            "mechanics.applies_to_slotless_casts",
        )
        is False,
        "payment",
    )
    term = speed(graph, key, units)
    require(
        term["trigger"] == "touch"
        and term["expires"] == "elapsed"
        and term["delta"] > 0,
        "wrong trigger",
    )
    scale = term["targets"]
    bound = term["duration"]
    header = f"Casting Time: {root['casting_time']} Range: {root['range']} Components: {root['components']} Duration: {root['duration']}"
    require(units[bound["source"]] == header, "wrong header")
    for k in ["wizard_list", "wizard_ability"]:
        r.node(k)
    r.concept("wizard_list", "defined_pool")
    r.concept("wizard_ability", "source")
    r.links(owner, "uses_concept")
    proof = {**r.proof, **term["proof"], **bound["proof"], **scale["proof"]}
    spec.update(
        op="timed_touch",
        range=root["range"],
        casting_time=root["casting_time"],
        components=root["components"],
        base_targets=scale["base_targets"],
        extra_targets_per_slot=scale["extra_targets_per_slot"],
        change=dict(
            kind="increase_speed",
            feet=term["delta"],
            include_special=term["special"],
            expires=term["expires"],
            remaining_cycles=bound["rounds"],
        ),
        seconds=bound["seconds"],
        ranking=term["ranking"],
    )
    return {"id": key, "steps": [spec], "proof": proof, "edges": sorted(r.edges)}


def discover(graph, roots, units):
    members = wizard_members(graph)
    out = {}
    for key in sorted(roots):
        try:
            out[key] = lower(graph, key, units, members)
        except Review:
            pass
    return out
