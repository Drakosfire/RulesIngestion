"""Compile supported interaction relationships, independent of action identity."""

from semantic_lifting.reviewed import require
from semantic_lifting.damage import positive
from semantic_lifting.subscriptions import take

CHANNELS = {
    "physical",
    "reach",
    "ethereal",
    "casting",
    "effect",
    "detection",
    "sight",
    "sound",
    "targeting",
    "sensor",
    "teleport",
    "planar",
}


def extent(root):
    text = root["range"]
    if text == "Self":
        return 0
    require(text.endswith(" feet") and text[:-5].isdigit(), "unbound placement range")
    feet = int(text[:-5])
    require(0 < feet <= 2**32 - 1, "placement feet")
    return feet


def exclusions(m, level):
    clauses = take(m, "exclusions")
    require(isinstance(clauses, list) and clauses, "boundary filters")
    result = []
    for x in clauses:
        require(
            isinstance(x, dict)
            and x.keys() <= {"channels", "scope", "except", "limit"},
            "unknown filter",
        )
        channels = x.get("channels")
        require(
            isinstance(channels, list)
            and channels
            and all(isinstance(c, str) and c in CHANNELS for c in channels),
            "crossing channel",
        )
        require(x.get("scope") in ("enter", "crossing", "exit", "inside"), "direction")
        term = dict(channels=channels, scope=x["scope"])
        if "except" in x:
            if x["except"] == "original":
                require(
                    take(m, "physical_access_scope") == "inside_at_casting",
                    "unbound access",
                )
                term["except_original"] = True
            else:
                require(x["except"] == "type", "exception")
                term.update(
                    exempt=take(m, "exempt_types"), methods=take(m, "allowed_methods")
                )
                require(
                    all(
                        isinstance(items, list)
                        and items
                        and all(isinstance(i, str) and i for i in items)
                        for items in (term["exempt"], term["methods"])
                    ),
                    "actor predicate",
                )
        if "limit" in x:
            require(x["limit"] == "level", "limit")
            if "base_block_through_spell_level" in m:
                require(
                    take(m, "base_slot") == level
                    and take(m, "only_spells_cast_outside") is True
                    and take(m, "outside_spell_can_target_inside") is True
                    and take(m, "block_spell_levels") is True
                    and x["scope"] == "enter"
                    and "targeting" not in channels,
                    "outside source",
                )
                term.update(
                    ceiling=positive(take(m, "base_block_through_spell_level")),
                    growth=positive(
                        take(m, "additional_spell_levels_blocked_per_slot")
                    ),
                )
            else:
                term.update(
                    ceiling=positive(m.get("maximum_barred_spell_level")), growth=0
                )
        result.append(term)
    if "maximum_barred_spell_level" in m:
        require(
            any("ceiling" in r and not r["growth"] for r in result), "unused ceiling"
        )
        m.pop("maximum_barred_spell_level")
    if m.pop("exterior_opaque", False):
        result.append(dict(channels=["sight"], scope="enter"))
    return result


def boundary(root, p, m):
    out = dict(filters=exclusions(m, p["level"]), range=extent(root))
    if "partition" in m:
        shape = take(m, "partition")
        require(
            isinstance(shape, dict)
            and set(shape)
            == set(
                "panels side_feet forms max_radius thickness_inches orientation support visible displace".split()
            ),
            "partition",
        )
        for k in ("panels", "side_feet", "max_radius"):
            positive(shape[k])
        require(
            shape["forms"]
            and set(shape["forms"]) <= {"dome", "globe"}
            and shape["displace"] == "choose_side"
            and shape["orientation"] == "any"
            and shape["support"] == "optional"
            and shape["visible"] is False
            and shape["thickness_inches"] > 0,
            "geometry",
        )
        out["partition"] = shape
    else:
        out["radius"] = positive(take(m, "radius_feet"))
        out["mobile"] = take(m, "movable", "moving_barrier")
        require(type(out["mobile"]) is bool, "origin")
    if "force_barrier" in m:
        require(
            take(m, "force_barrier") is True
            and take(m, "immune_to_dispel_magic") is True
            and take(m, "immune_damage") is True
            and take(m, "disintegrate_destroys_entire_wall") is True,
            "destruction policy",
        )
        out.update(immune=["damage", "dispel"], destroy=["disintegration"])
    if "shelter" in m:
        require(
            take(m, "shelter") is True
            and take(m, "require_fit") is True
            and take(m, "choose_color") is True,
            "enclosure",
        )
        out.update(
            fit=True,
            climate=take(m, "atmosphere"),
            light=take(m, "command_light"),
            ends=take(m, "end_on"),
        )
        require(
            out["climate"] and out["light"] and set(out["ends"]) == {"leave", "recast"},
            "interior",
        )
    if "ends_if_caster_moves_forcing_affected_crossing" in m:
        require(
            take(m, "ends_if_caster_moves_forcing_affected_crossing") is True
            and out["mobile"],
            "forced crossing",
        )
        out["forced_end"] = True
    return out


def project(r, p, key, root, m, fields):
    from semantic_lifting import disclosure

    owners = r.links(key, "has_rule")
    require(
        all(r.field(o, "semantics").get("owner_count") == len(owners) for o in owners),
        "missing interaction owner",
    )
    from semantic_lifting import appearances

    phases = r.field(sorted(owners)[0], "semantics").get("agency", []) if owners else []
    if phases:
        require(
            all(r.field(o, "semantics").get("agency") == phases for o in owners),
            "unreviewed co-owner",
        )
        from semantic_lifting import (
            communication,
            movement,
            control,
            predicates,
            entities,
            enclosures,
        )

        combined = all(r.field(o, "semantics").get("combined") is True for o in owners)
        terms = {}
        for name, reader in (
            ("communication", communication),
            ("movement", movement),
            ("control", control),
            ("predicates", predicates),
            ("entities", entities),
            ("enclosures", enclosures),
        ):
            if name in phases:
                ports = reader.lower(r, p, root, m, fields) or {}
                require(not terms.keys() & ports.keys(), "competing ports")
                terms.update(ports)
        if terms:
            return terms
        if not combined:
            require(False, "unbound relationships among " + ",".join(sorted(m)))
        # Reopen the original interaction roles only on the combined
        # treatment. The same final closed-field check is always required.
    roles = {r.field(o, "semantics").get("reviewed_role") for o in owners}
    if roles == {"appearance"} and appearances.applies(m):
        require(p.get("duration") and not root.get("mechanics"), "appearance header")
        return appearances.project(r, p, root, m, fields)
    if (
        roles == {"detection"}
        or all(r.field(o, "semantics").get("disclose") is True for o in owners)
    ) and disclosure.applies(m):
        require(not root.get("mechanics"), "unbound header")
        return disclosure.project(r, p, key, root, m, fields)
    require(
        p.get("duration") and not root.get("mechanics"),
        "interaction duration or header",
    )
    require("exclusions" in m, "no qualified interaction among " + ",".join(sorted(m)))
    return dict(boundary=boundary(root, p, m))
