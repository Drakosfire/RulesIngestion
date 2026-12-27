"""Compile selection independently of disclosure. Follow shared material owners."""

from semantic_lifting.reviewed import require
from semantic_lifting.subscriptions import take


def count(x):
    require(type(x) is int and 0 < x <= 2**32 - 1, "observation quantity")
    return x


def strings(x):
    require(
        isinstance(x, list) and x and all(isinstance(a, str) and a for a in x),
        "empty subjects",
    )
    return x


def applies(m):
    return bool(
        {
            "disclose",
            "sense_traps",
            "locate_life",
            "movable_sensor",
            "block_divination",
            "reveals_invisible_subjects",
        }
        & m.keys()
    )


def project(r, p, key, root, m, owners):
    from semantic_lifting.interaction import extent

    if "block_divination" in m:
        require(
            root["range"] == "Touch"
            and take(m, "block_divination") is True
            and take(m, "willing_creature") is True
            and take(m, "blocks_scrying_sensor_perception") is True,
            "protected subject",
        )
        gp = count(take(m, "consume_gp"))
        require(
            f"{gp}+ GP" in root["components"] and "consumes" in root["components"],
            "cost evidence",
        )
        p["material"] = dict(minimum_gp=gp, consume=True)
        return dict(
            protection=dict(
                school=take(m, "blocked_spell_school"),
                sensor=True,
                kinds=strings(take(m, "eligible_noncreature_targets")),
                maximum=count(take(m, "noncreature_max_dimension_feet")),
            )
        )
    query = dict(school=root["school"])
    if "disclose" in m:
        query["fields"] = strings(take(m, "disclose"))
    if "distance_feet" in m:
        origin = owners["distance_feet"]
        material = r.concept(origin, "source_placed_material_barrier")
        policy = r.mechanics(material)
        require(
            set(policy) == {"blocks_by_form", "minimum_inches"}
            and policy["minimum_inches"],
            "unrecognized barrier",
        )
        query.update(
            radius=count(take(m, "distance_feet")),
            forms=strings(policy["blocks_by_form"]),
            thickness={k: count(n) for k, n in policy["minimum_inches"].items()},
        )
        if "aura_action" in m:
            r.node(r.concept(origin, "reveal_visible_aura"))
            require(
                take(m, "detect_magic") is True
                and take(m, "aura_requires_visible") is True
                and take(m, "school_requires_spell_created") is True
                and take(m, "property") == "magical"
                and query.get("fields") == ["presence"],
                "aura limits",
            )
            query.update(
                property="magical",
                inspection=take(m, "aura_action"),
                bearers=strings(take(m, "aura_bearers")),
            )
        else:
            query["categories"] = strings(take(m, "locations_of"))
            if "also_locates" in m:
                r.node(r.concept(origin, "active_hallow_detection"))
                require(
                    take(m, "sense_creature_types") is True
                    and query.get("fields") == ["location"],
                    "type disclosure",
                )
                query["categories"] = query["categories"] + [take(m, "also_locates")]
            else:
                require(
                    take(m, "detect_poison") is True
                    and take(m, "identifies_kind") is True
                    and query.get("fields") == ["location", "kind"],
                    "kind disclosure",
                )
    elif "lead_blocks_at_any_thickness" in m:
        owner = owners["maximum_distance_feet"]
        require(
            r.concept(owner, "lead_path_barrier")
            == owners["lead_blocks_at_any_thickness"]
            and take(m, "lead_blocks_at_any_thickness") is True,
            "lead owner",
        )
        require(
            take(m, "specific_sighting_scope") == "required", "unresolved familiarity"
        )
        require(
            take(m, "locate_object", "locate_creature") is True
            and query.get("fields") == ["direction", "motion"],
            "location projection",
        )
        query.update(
            nearest=True,
            radius=count(take(m, "maximum_distance_feet")),
            lead=True,
            subjects=strings(take(m, "subjects")),
            sighting=count(take(m, "close_sighting_feet")),
            kind_sighting=take(m, "nearest_kind_needs_close_sighting"),
            changed=take(m, "changed_form_blocks"),
        )
    elif "locate_life" in m:
        require(
            take(m, "locate_life") is True
            and take(m, "returns") == ["direction", "distance"],
            "nearest projection",
        )
        query.update(
            nearest=True,
            radius=count(5280 * count(take(m, "maximum_distance_miles"))),
            subjects=strings(take(m, "eligible_kinds")),
            fields=["direction", "distance"],
        )
    elif "sense_traps" in m:
        require(
            take(m, "sense_traps") is True
            and take(m, "created_for_danger") is True
            and take(m, "requires_sight") is True
            and take(m, "reveals") == ["presence", "general_danger"]
            and take(m, "range_feet") == extent(root),
            "hazard predicate",
        )
        query.update(
            radius=extent(root),
            property="created_for_danger",
            fields=["presence", "general_danger"],
            sight=True,
        )
    elif "movable_sensor" in m:
        r.node(r.concept(owners["darkvision_feet"], "eye_vision"))
        require(
            take(m, "movable_sensor") is True
            and take(m, "mental") is True
            and take(m, "sees_all_directions") is True
            and take(m, "relay") == "sight"
            and take(m, "range_feet") == extent(root),
            "remote sensor",
        )
        query.update(
            sensor=True,
            placement=extent(root),
            vision=count(take(m, "darkvision_feet")),
            traits=strings(take(m, "traits")),
            cost=take(m, "cost"),
            movement=count(take(m, "maximum_feet")),
            opening=count(take(m, "minimum_opening_inches")),
            fields=["appearance"],
        )
    else:
        r.node(
            r.concept(
                owners["reveals_invisible_subjects"], "creatures_and_objects_seen"
            )
        )
        require(
            take(m, "applies_to") == "caster" and take(m, "see_ethereal") is True,
            "observer",
        )
        query.update(
            ethereal=take(m, "ethereal_appearance"),
            subjects=strings(take(m, "reveals_invisible_subjects")),
            fields=["appearance"],
        )
    if "placement" not in query and not query.get("sight"):
        require(root["range"] == "Self", "observer origin")
    query["instant"] = not p.get("duration")
    return dict(query=query)
