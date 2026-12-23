"""Project a finite granted sense. The same recipient operation accepts a
combination of glossary capabilities. No prose selects a rule or operation.
"""

import blake3

from semantic_lifting.action_factory import casting_terms
from semantic_lifting.damage import Damage, positive
from semantic_lifting.elapsed_speed import duration
from semantic_lifting.reviewed import Review, canonical, require
from semantic_lifting.srd_program import one


def sight(r, key):
    fields = r.mechanics(key)
    require(fields.get("requires_within_range") is True, "unbounded sight")
    out = dict(fields)
    del out["requires_within_range"]
    require(out, "empty sight")
    links = set()
    for name, value in out.items():
        if name == "light_perception":
            require(
                isinstance(value, dict)
                and value
                and all(
                    k in ("Darkness", "Dim Light")
                    and v in ("Bright Light", "Dim Light")
                    and k != v
                    for k, v in value.items()
                ),
                "light transitions",
            )
            links.add("darkness")
        elif name == "darkness_colors":
            require(
                value == "shades_of_gray"
                and "Darkness" in out.get("light_perception", {}),
                "color",
            )
        elif name == "see_in_darkness":
            require(value in (["normal"], ["normal", "magical"]), "darkness")
        elif name == "see_invisible":
            require(value == ["creature", "object"], "subject scope")
            links.add("glossary_invisible")
        elif name == "visual_illusion_appearance":
            require(value == "transparent", "appearance")
        elif name == "visual_illusion_save":
            require(value == "automatic_success", "save")
            links.add("saving_throw")
        elif name == "discern_true_form":
            require(
                canonical(value)
                == canonical(
                    {
                        "subjects": ["creature", "object"],
                        "requires_seen": True,
                        "transformation": "magic",
                    }
                ),
                "form",
            )
        elif name == "see_into_plane":
            require(value == "ethereal", "plane")
        else:
            raise Review("unrecognized sensory consequence")
    require(r.links(key, "uses_concept") == links, "unresolved dependencies")
    for link in links:
        r.node(link)
    return out


def membership(r, key, root):
    candidates = r.links(key, "uses_concept", "listed_in_not_prepared")
    table = one(
        (k for k in candidates if "wizard_spell_list" in r.g.links(k, "uses_concept")),
        "ambiguous list",
    )
    require(table == "wizard_level" + str(root["level"]) + "_spell_list", "list level")
    node = r.node(table)
    require(
        "wizard" in root["classes"]
        and node.get("columns", [])[:2] == ["Spell", "School"]
        and [row[:2] for row in node.get("rows", []) if row[0] == root["name"]]
        == [[root["name"], root["school"]]]
        and key
        in r.links(
            table, "uses_concept", "listed_spell_identity_not_grant_or_preparation"
        )
        and [
            k
            for k, n in r.g.nodes.items()
            if n.get("kind") == "Spell" and n.get("name") == root["name"]
        ]
        == [key],
        "list mismatch",
    )
    require(
        r.concept("wizard_ability", "source") == "wizard"
        and r.field("wizard_ability", "ability") == "INT",
        "ability",
    )
    r.links(table, "uses_concept")
    return table


def lower(graph, key, units):
    r = Damage(graph, {})
    owner = r.single(key, "has_rule")
    sense = r.concept(owner, "granted_sense")
    root = r.node(key)
    require(
        set(root) - {"material_requirement"}
        == {
            "casting_time",
            "claim",
            "classes",
            "components",
            "duration",
            "id",
            "kind",
            "level",
            "name",
            "range",
            "school",
            "type",
        }
        and root["range"] == "Touch"
        and root["casting_time"] == "Action",
        "casting scope",
    )
    membership(r, key, root)
    for k in (owner, sense):
        require(
            set(r.node(k)) == {"claim", "id", "type", "mechanics"}
            and r.node(k)["type"] == "Rule",
            "rule fields",
        )
    grant = r.mechanics(owner)
    require(
        set(grant) == {"range_feet", "requires_touch", "requires_willing"}
        and grant["requires_touch"] is True
        and grant["requires_willing"] is True,
        "recipient",
    )
    feet = grant["range_feet"]
    require(type(feet) is int and feet > 0, "sense range")
    capabilities = sight(r, sense)
    expected = {
        *root["classes"],
        "spell_school_" + root["school"].lower(),
        "spell_component_verbal",
        "spell_component_somatic",
        "spell_component_material",
    }
    require(
        root["components"].startswith("V, S, M (") and root["components"].endswith(")"),
        "components",
    )
    seen = set()
    for e in graph.edges:
        subject = e["subject"]
        if subject not in (key, owner, sense) or e["predicate"] == "supported_by":
            continue
        obj, pred, role = e["object"], e["predicate"], e.get("role")
        if subject == key and pred == "has_rule" and role is None:
            continue
        require(pred == "uses_concept", "extra rider")
        if subject == key:
            if role is None:
                seen.add(obj)
            else:
                require(
                    role
                    in (
                        "listed_in_not_prepared",
                        "spell_list_membership_preparation_not_asserted",
                        "cleric_list_membership_preparation_not_asserted",
                    )
                    and any(obj.startswith(c + "_") for c in root["classes"]),
                    "unknown list",
                )
        elif subject == owner:
            require(
                (obj, role) in [(key, None), (sense, "granted_sense")], "extra effect"
            )
        else:
            require(role is None, "extra sense")
    require(
        seen == expected and r.links(owner, "uses_concept") == {key, sense},
        "missing dependencies",
    )
    bound = duration(graph, key, units)
    require(not bound["maximum"] and not bound["concentration"], "indefinite")
    require(
        units[bound["source"]]
        == f"Casting Time: {root['casting_time']} Range: {root['range']} Components: {root['components']} Duration: {root['duration']}",
        "header",
    )
    material = root.get("material_requirement")
    if material is not None:
        require(
            set(material) == {"minimum_gp", "consumed"}
            and material["consumed"] is True
            and f"worth {positive(material['minimum_gp'])}+ GP, which the spell consumes)"
            in root["components"],
            "consumable",
        )
    else:
        require(
            "GP" not in root["components"] and "consum" not in root["components"],
            "unresolved material",
        )
    for k in (key, owner, sense):
        for ref in r.proof[k]:
            require(
                ref in units
                and blake3.blake3(units[ref].encode()).hexdigest()
                == graph.evidence[ref]["content_hash"],
                "changed evidence",
            )
    spec, modes = casting_terms(r, key)
    require(
        not modes and canonical([spec["price"], spec["turn_limit"]]) == b"[1,1]",
        "payment",
    )
    spec.update(
        op="timed_touch",
        casting_time=root["casting_time"],
        range=root["range"],
        components=root["components"],
        material=material,
        requires_willing=True,
        base_targets=1,
        extra_targets_per_slot=0,
        seconds=bound["seconds"],
        change={
            "kind": "grant_sense",
            "sense": sense,
            "feet": feet,
            "expires": "elapsed",
            "remaining_cycles": bound["rounds"],
            "capabilities": capabilities,
        },
    )
    return {
        "id": key,
        "steps": [spec],
        "proof": {**r.proof, **bound["proof"]},
        "edges": sorted(r.edges),
    }


def discover(graph, roots, units):
    rows = {}
    for k in sorted(roots):
        try:
            rows[k] = lower(graph, k, units)
        except Review:
            pass
    return rows
