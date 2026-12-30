"""Bind item training to witnessed class entry and independently earned alternatives."""

from .common_program import SCHEMA
from .equipment import specification
from .rank_alternatives import compile_alternatives
from .rank_collections import proof
from .rank_skills import sole
from .progression import compile_ranks
from .reviewed import canonical, digest, require

RELATIONS = {
    "equipment_training_item",
    "equipment_training_scope",
    "equipment_training_policy",
}


def match(items, weapons, armor):
    """Within a family, an empty filter means all members. Otherwise require any tag."""
    require(isinstance(weapons, dict) and isinstance(armor, list), "domain types")
    require(
        all(
            type(v) is list and all(type(t) is str for t in v) and len(set(v)) == len(v)
            for v in weapons.values()
        )
        and all(type(v) is str for v in armor)
        and len(set(armor)) == len(armor),
        "invalid family filter",
    )
    families = {item["category"] for item in items.values() if item["kind"] == "weapon"}
    protections = {
        item["category"] for item in items.values() if item["kind"] == "armor"
    }
    require(weapons.keys() <= families and set(armor) <= protections, "unknown family")
    for category, filters in weapons.items():
        for tag in filters:
            require(
                any(
                    x["kind"] == "weapon"
                    and x["category"] == category
                    and tag in x["traits"]
                    for x in items.values()
                ),
                "unmatched property",
            )
    selected = []
    for key, row in sorted(items.items()):
        category = row["category"]
        if row["kind"] == "armor":
            trained = category in armor
        else:
            tags = weapons.get(category)
            trained = tags is not None and (
                not tags or bool(set(tags) & set(row["traits"]))
            )
        if trained:
            selected.append(key)
    return selected


def dimensions(g):
    items = {}
    for k, n in sorted(g.nodes.items()):
        witness = n.get("definition_witness", {})
        kind = witness.get("family")
        if kind not in {"weapon", "armor"}:
            continue
        require(
            k == n["id"] and n["type"] == "Concept" and witness["title"] == n["name"],
            "item identity",
        )
        if kind == "weapon":
            spec = specification(n)
            category, traits = spec["category"], spec["traits"]
        else:
            label = n["category_and_don_doff"].partition(" (")[0]
            require(
                label in ("Light Armor", "Medium Armor", "Heavy Armor", "Shield"),
                "armor category",
            )
            category, traits = label.split()[0], []
        items[k] = dict(label=n["name"], kind=kind, category=category, traits=traits)
    require(
        items and len({r["label"] for r in items.values()}) == len(items),
        "duplicate label",
    )
    return items


def grant(m, base):
    aliases = {"weapon_proficiency", "weapon_proficiencies"} & m.keys()
    require(len(aliases) <= 1, "ambiguous weapon grant")
    value = m[next(iter(aliases))] if aliases else []
    values = [value] if isinstance(value, str) else value
    require(
        type(values) is list
        and all(type(v) is str for v in values)
        and len(set(values)) == len(values)
        and (not aliases or values),
        "weapon groups",
    )
    # A joining trait may delegate a complete column to the initial class table.
    columns = m.get("core_traits", m.get("trait_grants", []))
    require(
        type(columns) is list and "Weapon Proficiencies" not in columns,
        "unsupported delegation",
    )
    armor = m.get("armor_training", [])
    if isinstance(armor, str):
        armor = [armor.removesuffix(" armor")]
    require(
        type(armor) is list
        and all(type(v) is str for v in armor)
        and (armor or "armor_training" not in m),
        "armor groups",
    )
    armor = ["Shield" if v == "Shields" else v for v in armor]
    if "Armor Training" in columns:
        require(
            base is not None and (not armor or armor == base), "conflicting delegation"
        )
        armor = base
    return {v: [] for v in values}, armor


def bind(g, ranks, choices, policy, tracks=None):
    """Normalize reviewed SRD table vocabulary. Retain negative scopes and sources."""
    require(
        set(policy) == {"weapon", "armor", "shield", "categories", "protection"},
        "policy",
    )
    initial = ranks["training"]["initial"]
    tracks = set(initial) if tracks is None else tracks
    require(tracks and tracks <= initial.keys(), "unknown track")
    root = sole(
        [
            e["subject"]
            for e in g.edges
            if e["predicate"] == "training_basis" and e["role"] == "later"
        ],
        "training root",
    )
    edges = []
    for role, field in [
        ("weapon", "requires_proficiency_for_attack_bonus"),
        ("armor", "class_or_feature_training"),
        ("shield", "ac_bonus_requires_training"),
    ]:
        rule = policy[role]
        require(
            g.nodes.get(rule, {}).get("mechanics", {}).get(field) is True,
            "training basis",
        )
        edges.append(
            dict(
                subject=root,
                predicate="equipment_training_policy",
                object=rule,
                role=role,
                terms=policy["categories" if role == "weapon" else "protection"]
                if role != "shield"
                else {},
            )
        )
    items = dimensions(g)
    for key, row in items.items():
        edges.append(
            dict(
                subject=policy[
                    "shield" if row["category"] == "Shield" else row["kind"]
                ],
                predicate="equipment_training_item",
                object=key,
                **row,
            )
        )
    scopes = {}

    def add(track, source, phase, weapons, armor, **terms):
        require(source not in scopes, "duplicate training source")
        row = dict(
            track=track, phase=phase, **terms, items=match(items, weapons, armor)
        )
        scopes[source] = row
        edges.append(
            dict(
                subject=track,
                predicate="equipment_training_scope",
                object=source,
                phase=phase,
                weapons=weapons,
                armor=armor,
                **terms,
                witness=proof(g, [source]),
            )
        )

    for track in sorted(tracks):
        base = initial[track]["source"]
        entry = sole(list(g.links(track, "entry_source")), "joining source")
        link = sole(
            [
                e
                for e in g.edges
                if e["subject"] == track and e["predicate"] == "training_initial"
            ],
            "initial scope",
        )
        require((link["object"], link["entry"]) == (base, entry), "entry ownership")
        rows = g.nodes[base]["rows"]
        table = dict(rows)
        require(
            len(table) == len(rows)
            and table.get("Weapon Proficiencies") in policy["categories"]
            and table.get("Armor Training") in policy["protection"],
            "unreviewed core row",
        )
        armor = policy["protection"][table["Armor Training"]]
        add(
            track,
            base,
            "initial",
            policy["categories"][table["Weapon Proficiencies"]],
            armor,
        )
        m = g.nodes[entry]["mechanics"]
        require(m.get("trait_source", base) == base, "different trait source")
        add(track, entry, "joining", *grant(m, armor))
    for group, menu in sorted(choices.items()):
        track = menu["track"]
        if track not in tracks:
            continue
        for key in sorted(menu["options"]):
            m = g.nodes[key]["mechanics"]
            if not {
                "armor_training",
                "weapon_proficiency",
                "weapon_proficiencies",
            }.intersection(m):
                continue
            require(
                set(m)
                <= {"armor_training", "weapon_proficiency", "weapon_proficiencies"},
                "conditional training",
            )
            add(track, key, "choice", *grant(m, None), group=group)
    return edges, dict(items=items, scopes=scopes)


def verify(g, ranks, choices):
    links = [e for e in g.edges if e["predicate"] in RELATIONS]
    policy = {}
    for e in links:
        if e["predicate"] == "equipment_training_policy":
            policy[e["role"]] = e["object"]
            if e["role"] != "shield":
                policy["categories" if e["role"] == "weapon" else "protection"] = e[
                    "terms"
                ]
    expected, port = bind(
        g,
        ranks["ports"]["progression"],
        choices["ports"]["alternatives"]["groups"],
        policy,
    )
    require(
        sorted(map(canonical, links)) == sorted(map(canonical, expected)),
        "training links",
    )
    return expected, port


def compile_training(g, units):
    ranks = compile_ranks(g)
    choices = compile_alternatives(g, units)
    expected, port = verify(g, ranks, choices)
    sources = {e[k] for e in expected for k in ("subject", "object")}
    port.update(
        progression=digest(canonical(ranks)), alternatives=digest(canonical(choices))
    )
    return dict(
        schema=SCHEMA,
        held=[],
        proof=digest(canonical([proof(g, sources), expected])),
        ports=dict(equipment_training=port),
    )
