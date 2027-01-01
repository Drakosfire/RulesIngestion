"""Independent equipment relationships. Only reviewed semantic roles grant a port."""

import re
from .reviewed import canonical, digest, require, Review


def positive(n):
    require(type(n) is int and 0 < n <= 65535, "quantity")
    return n


def recovery(g, k, roles, n):
    use = n("restore")["mechanics"]
    price = n("payment")["mechanics"]
    table = n("amounts")
    family = n("family")
    require(
        k
        in g.links(roles["restore"], "uses_concept")
        & g.links(roles["payment"], "uses_concept")
        and roles["payment"] in g.links(family["id"], "uses_concept")
        and table["id"] in g.links(family["id"], "has_rule")
        and roles["limit"] in g.links(table["id"], "uses_concept"),
        "wrong recovery family",
    )
    require(
        price["administration_action"] == use["action"] == "Bonus Action"
        and price["consumed"] is True
        and price["immediate_effect"] is True
        and n("limit")["mechanics"] == {"cap": "maximum_hp", "excess": "lost"}
        and n("wake")["grant_until"] == "regain_hit_points"
        and "regain_hit_points" in n("reset")["mechanics"]["reset_on"],
        "recovery policy",
    )
    choices = {}
    for label, expression, grade in table["rows"]:
        m = re.fullmatch(r"(\d+)d(\d+) \+ (\d+)", expression)
        require(m and grade and grade not in choices, "grade")
        choices[grade] = dict(
            zip(("dice", "sides", "flat"), map(positive, map(int, m.groups())))
        )
    require(
        next(iter(choices.values()))
        == dict(
            dice=positive(use["heal_die_count"]),
            sides=positive(use["heal_die_sides"]),
            flat=positive(use["flat_healing"]),
        ),
        "inconsistent base",
    )
    return dict(
        action=use["action"],
        cost=1,
        feet=positive(use["other_target_max_feet"]),
        amounts=choices,
        wake=True,
        reset=True,
    )


def emission(g, k, roles, n):
    source = n("emission")
    m = source["mechanics"]
    refs = g.links(source["id"], "uses_concept")
    require(k in refs, "unbound light")
    light = dict(
        feet=positive(m.get("bright_feet", m.get("bright_radius_feet"))),
        band="bright",
        additional_dim=positive(m["additional_dim_feet"]),
    )
    if "fuel" in roles:
        fuel = n("fuel")
        require(
            source["id"] in g.links(fuel["id"], "uses_concept")
            and m["shape"] in ("cone", "radius"),
            "fuel",
        )
        light.update(
            shape=m["shape"], fuel_hours=positive(fuel["mechanics"]["total_burn_hours"])
        )
    else:
        require("bright_radius_feet" in m, "shape")
        light.update(shape="radius", duration_hours=positive(m["duration_hours"]))
    if "lowered_dim_feet" in m:
        require(m["change_hood_action"] == "Bonus Action", "mode")
        light.update(
            lowered=positive(m["lowered_dim_feet"]), action=m["change_hood_action"]
        )
    return light


def extend(g, units, schema, rows, holds):
    links = {}
    for e in g.edges:
        if "item_role" in e:
            links.setdefault(e["subject"], []).append(e)
    for k, root in g.nodes.items():
        if "item_roles" not in root:
            continue
        require(k not in rows and k not in holds, "conflicting program")
        try:
            edges = links.get(k, [])
            roles = {e["item_role"]: e["object"] for e in edges}
            require(
                len(roles) == len(edges)
                and sorted(roles) == root["item_roles"]
                and all(e["predicate"] == "uses_concept" for e in edges),
                "role inventory",
            )
            proof = {}
            for owner in [k, *roles.values()]:
                refs = g.links(owner, "supported_by") & g.evidence.keys()
                require(refs and all(units.get(i) for i in refs), "uncited item")
                proof[owner] = sorted(refs)
            used = set()

            def node(role):
                used.add(role)
                return g.nodes[roles[role]]

            terms = {}
            if "contribution_review" in root:
                from .item_modifiers import contribution

                terms["modifiers"] = contribution(g, k, edges, units, node)
            if "restore" in roles:
                terms["recovery"] = recovery(g, k, roles, node)
            if "emission" in roles:
                terms["light"] = emission(g, k, roles, node)
            require(used == roles.keys() and terms, "unconsumed role")
            p = dict(schema=schema, ports=dict(item=terms), held=[])
            rows[k] = dict(
                program=p,
                proof=[dict(proof=proof, edges=edges)],
                sha256=digest(canonical(p)),
            )
        except (
            Review,
            KeyError,
            TypeError,
            StopIteration,
            ValueError,
            IndexError,
            AttributeError,
        ) as exc:
            holds[k] = {__name__: str(exc) or "incomplete item"}


def release(g, rows):
    """Compile the installed worker input. Identity only indexes a source binding."""
    attacks = [
        (k, r)
        for k, r in rows.items()
        if r["program"].get("ports", {}).get("offer", {}).get("action") == "Attack"
    ]
    ((attack, entry),) = attacks
    table = entry["program"]["ports"]["offer"]["weapons"]
    data = {}
    programs = {attack: entry["program"]}
    for e in entry["proof"][0]["edges"]:
        if e.get("role", "").startswith("item_"):
            k = e["object"]
            title = g.nodes[k]["name"]
            require(title in table and k not in data, "ambiguous weapon")
            data[k] = dict(name=title, program=attack, weapon=title)
    require(len(data) == len(table), "missing weapon")
    for k, r in rows.items():
        if "item" in r["program"].get("ports", {}):
            root = g.nodes[k]
            title = (
                root["name"] if "name" in root else root["definition_witness"]["title"]
            )
            data[k] = dict(name=title, program=k)
            programs[k] = r["program"]
    return dict(
        bindings=data,
        programs=programs,
        proof={k: digest(canonical(rows[k]["proof"])) for k in programs},
    )
