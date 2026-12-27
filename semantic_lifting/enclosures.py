"""Compile placement, selectable restrictions, passage and maintenance independently."""

from semantic_lifting.communication import fixed, priced
from semantic_lifting.disclosure import count, strings
from semantic_lifting.interaction import extent
from semantic_lifting.reviewed import require
from semantic_lifting.subscriptions import take


def unique(m, name):
    values = strings(take(m, name))
    require(len(values) == len(set(values)), "duplicate option")
    return values


def gates(m):
    options = unique(m, "options")
    filters = take(m, "channel_filters")
    require(
        isinstance(filters, dict) and set(options) == filters.keys(),
        "selection mismatch",
    )
    for pairs in filters.values():
        require(isinstance(pairs, list) and pairs, "empty option")
        for pair in pairs:
            require(
                isinstance(pair, list)
                and len(pair) == 2
                and pair[0]
                in ("sound", "sight", "sensor", "targeting", "teleport", "planar")
                and pair[1]
                in (
                    "crossing",
                    "inside",
                    "inside_or_crossing",
                    "different_sides",
                    "either_side_inside",
                ),
                "unknown channel",
            )
    fixed(m, school="Divination")
    return dict(filters=filters, school="Divination")


def lower(r, p, root, m, fields):
    if "envelope" not in m:
        return
    shape = take(m, "envelope")
    require(
        not root.get("mechanics")
        and p.get("duration")
        and shape in ("cylinder", "cube"),
        "ward header",
    )
    out = dict(shape=shape, range=extent(root))
    if "range_feet" in m:
        fixed(m, range_feet=out["range"])
    if "minimum_gp" in m:
        p["material"] = priced(
            root | dict(components=root["components"].replace(",", "")), m
        )
    require(("GP" in root["components"]) == ("material" in p), "ward price")
    if shape == "cylinder":
        fixed(m, point_visible=True, ground=True, surface_runes=True)
        out.update(
            radius=count(take(m, "radius_feet")),
            height=count(take(m, "height_feet")),
            ground=True,
            runes=True,
        )
    elif "maximum_side_by_shape" in m:
        sizes = take(m, "maximum_side_by_shape")
        require(
            isinstance(sizes, dict) and sizes.keys() == {"box", "cage"}, "shape options"
        )
        fixed(
            m,
            immobile=True,
            invisible=True,
            box_blocks_matter=True,
            box_blocks_spells_into_or_out=True,
        )
        out.update(
            forms={k: count(v) for k, v in sizes.items()},
            solid="box",
            immobile=True,
            invisible=True,
            bars=count(take(m, "bar_half_inches")),
            spacing=count(take(m, "spacing_half_inches")),
        )
    else:
        fixed(m, ward_area=True, base_slot=p["level"])
        out.update(
            minimum=count(take(m, "base_minimum_side_feet")),
            maximum=count(take(m, "base_maximum_side_feet")),
            growth=count(take(m, "slot_side_increase_feet")),
        )
        require(out["minimum"] <= out["maximum"], "invalid shape")
    if "options" in m:
        out.update(gates(m))
    if "daily_casts_for_permanence" in m:
        out["daily"] = count(take(m, "daily_casts_for_permanence"))
    if "additional_hours_per_slot" in m:
        fixed(m, base_slot=p["level"])
        require(
            count(take(m, "base_duration_hours")) * 600 == p["duration"]["rounds"],
            "ward duration",
        )
        out["rounds_per_slot"] = 600 * count(take(m, "additional_hours_per_slot"))
    if "directed_barrier" in m:
        fixed(
            m,
            directed_barrier=True,
            blocks_willing_nonmagical_crossing=True,
            normal_crossing="enter",
            normal_protected_side="inside",
            reverse_crossing="leave",
            reverse_protected_side="outside",
            attack_roll_modifier="Disadvantage",
        )
        out.update(
            types=unique(m, "eligible_types"),
            minimum_types=count(take(m, "minimum_types")),
            willing_only=True,
            reversible=True,
            attack="disadvantage",
            protect=unique(m, "protected_effects"),
        )
        require(
            set(out["protect"]) <= {"Charmed", "Frightened", "possession"},
            "protection channel",
        )
        save = take(m, "save")
        methods = unique(m, "saved_crossing_methods")
    elif "imprison_in_barrier" in m:
        fixed(
            m,
            imprison_in_barrier=True,
            full_placement="trapped",
            partial_or_oversize_placement="pushed_completely_outside",
            blocks_ethereal_travel=True,
            failed_exit_wastes_effect=True,
            dispel_magic_works=False,
        )
        out.update(confine=True, ethereal=True, waste=True, dispel=False)
        save = take(m, "exit_save")
        methods = unique(m, "magical_exit_methods")
    else:
        require(out.get("filters"), "missing ward rule")
        return dict(enclosure=out)
    require(
        save in ("Charisma", "Dexterity", "Wisdom")
        and set(methods) == {"teleportation", "interplanar_travel"},
        "passage",
    )
    out.update(save=save, methods=["teleport", "planar"])
    return dict(enclosure=out)
