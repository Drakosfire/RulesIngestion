"""Grant one immediate strike. Resolve each relationship by role, including the
recipient's native attack and optional turn contributions. No spell headers."""

import re
from semantic_lifting.reviewed import Review, require, canonical, digest
from semantic_lifting.disclosure import count
from semantic_lifting.communication import fixed
from semantic_lifting.subscriptions import take


def dice(text):
    match = re.fullmatch(r"([1-9]\d*)d([1-9]\d*)", text)
    require(match, "missing dice")
    n, s = map(int, match.groups())
    require(n <= 128 and 2 <= s <= 100, "unsupported dice")
    return dict(dice=n, sides=s)


def weapon(node):
    raw = node["damage"].split()
    require(
        len(raw) == 2 and raw[1] in {"Piercing", "Slashing", "Bludgeoning"},
        "weapon damage",
    )
    properties = node["properties"].split(", ")
    thrown = [re.fullmatch(r"Thrown \(Range (\d+)/(\d+)\)", x) for x in properties]
    ranges = [x for x in thrown if x]
    require(
        len(ranges) <= 1
        and node["category"].endswith("Melee Weapons")
        and all(
            x in ("Finesse", "Light") or valid
            for x, valid in zip(properties, thrown, strict=True)
        ),
        "unsupported delivery",
    )
    spec = dict(**dice(raw[0]), kind=raw[1], traits=properties)
    if ranges:
        near, far = map(int, ranges[0].groups())
        require(0 < near <= far, "range")
        spec.update(range=near, long=far)
    return spec


def turn_rider(node, table):
    m = dict(node["mechanics"])
    col = take(m, "dice_column")
    offset = table["columns"].index(col)
    level = table["columns"].index("Level")
    values = {str(int(v[level])): dice(v[offset]) for v in table["rows"]}
    require(
        len(values) == len(table["rows"])
        and list(values) == [str(i + 1) for i in range(len(values))],
        "ambiguous progression",
    )
    fixed(
        m,
        ally_excluded_condition="Incapacitated",
        ally_route_requires_no_disadvantage=True,
        damage_type_source="weapon_damage_type",
        optional=True,
        requires_advantage_unless_ally=True,
        requires_attack_roll_hit=True,
        requires_creature_target=True,
        uses_per_turn=1,
    )
    dist = count(take(m, "ally_distance_ft"))
    choices = take(m, "weapon_choices")
    require(
        choices and set(choices) <= {"Finesse", "Ranged"} and not m, "turn consequence"
    )
    return dict(levels=values, feet=dist, traits=choices)


def compile_offer(g, units, k, schema):
    from .ordinary import form_providers

    root = g.nodes[k]
    menu_roles = form_providers(g, k)
    links = [
        e
        for e in g.edges
        if e["subject"] == k
        and e["predicate"] != "supported_by"
        and e.get("role") not in menu_roles
    ]
    roles = {}
    for e in links:
        require(
            e["predicate"] == "uses_concept" and e.get("role") not in roles,
            "duplicate or unknown role",
        )
        roles[e["role"]] = e["object"]
    require(sorted(roles) == root["roles"], "lost role")
    proof = {}
    for owner in [k, *roles.values()]:
        ids = g.links(owner, "supported_by") & g.evidence.keys()
        require(ids and all(units.get(i) for i in ids), "uncited relationship")
        proof[owner] = sorted(ids)

    # Only reachable relationships participate. Validate both native and new owners.
    def node(role):
        require(role in roles, "missing " + role)
        return g.nodes[roles.pop(role)]

    def clause(role):
        row = node(role)
        m = row["mechanics"]
        require(sorted(m) == row["inventory"], "incomplete " + role)
        return dict(m)

    if "action_kind" in roles:
        from .equipment import compile_table

        delivery = ["weapon", "unarmed"]
        terms = dict(action="Attack", attacks=delivery, **compile_table(roles, node))
    else:
        cost = clause("activation")
        if cost.get("activation") == "replace":
            fixed(
                cost,
                activation="replace",
                action="Attack",
                own_turn=True,
                opportunities=1,
            )
            require(not cost, "replacement remainder")
            tiers = []
            for role in sorted(r for r in roles if r.startswith("attack_tier_")):
                t = node(role)
                require(t["trigger"] == "attack_action_on_own_turn", "trigger")
                tiers.append(
                    {
                        "class": t["owner_class"],
                        "level": count(t["class_level"]),
                        "count": count(t["attack_action_max_attacks"]),
                    }
                )
            cost = dict(
                activation="replace",
                base=count(node("attack_base")["attack_action_max_attacks"]),
                tiers=tiers,
            )
        else:
            fixed(cost, activation="spend", own_turn=True)
            require(
                set(cost) == {"action"}
                and cost["action"] in ("Bonus Action", "Action"),
                "action cost",
            )
            cost.update(activation="spend")
        if "pool" in roles:
            pool = clause("pool")
            require(
                set(pool) == {"key", "capacity", "units", "sides"}
                and isinstance(pool["key"], str)
                and pool["key"],
                "resource",
            )
            require(
                count(pool["units"]) <= count(pool["capacity"])
                and 2 <= count(pool["sides"]) <= 100,
                "capacity",
            )
            cost["resource"] = pool
        recipient = clause("recipient")
        require(
            canonical(recipient)
            in [
                canonical(dict(ally=True)),
                canonical(dict(willing=True, any_signal=["see", "hear"])),
            ],
            "recipient",
        )
        grant = clause("opportunity")
        fixed(grant, reaction=True, immediate=True, optional=True, count=1)
        delivery = take(grant, "attacks")
        require(
            not grant and delivery in (["weapon"], ["weapon", "unarmed"]), "opportunity"
        )
        require(
            node("timing")["mechanics"]["default"] == "immediately_after_trigger"
            and node("trigger")["mechanics"].get("any_turn") is True
            and node("trigger_limit")["mechanics"]
            == dict(reset="start_of_own_turn", resume_interrupted_other_turn=True),
            "reaction clock",
        )
        terms = dict(
            cost=cost, recipient=recipient, action="Reaction", attacks=delivery
        )
        if "hit_pool" in roles:
            m = clause("hit_pool")
            fixed(m, when="hit", scope="granted_attack", die="spent", damage="weapon")
            require(not m and "resource" in cost, "missing paid die")
            terms["on_hit"] = dict(
                dice=cost["resource"]["units"], sides=cost["resource"]["sides"]
            )
        if "roll" in roles:
            m = clause("roll")
            fixed(m, scope="granted_attack", mode="advantage")
            require(not m, "roll remainder")
            terms["advantage"] = True
    bounds = node("range")["mechanics"]
    require(
        bounds
        == dict(
            beyond_long="blocked", beyond_normal="disadvantage", within_normal="normal"
        ),
        "range policy",
    )
    if "recipient_loadout" in roles:
        require(
            "action_kind" in node("recipient_loadout")["roles"], "missing attack source"
        )
        terms["loadout"] = True
    elif "weapons" not in terms:
        terms["weapons"] = {
            role[7:]: weapon(node(role))
            for role in sorted(r for r in roles if r.startswith("weapon_"))
        }
        require(terms["weapons"], "missing weapons")
    if "unarmed" in delivery:
        punch = node("unarmed_damage")["mechanics"]
        require(punch["resolution"] == "attack_roll", "damage only")
        terms["unarmed"] = dict(
            base=count(punch["damage_base"]),
            range=count(node("unarmed_choice")["mechanics"]["distance_ft"]),
            kind="Bludgeoning",
        )
    terms["natural"] = [node(x)["mechanics"] for x in ("miss", "critical")]
    mult = node("critical_damage")["mechanics"]
    require(
        mult["includes_other_attack_dice"] is True
        and mult["modifier_applications"] == 1,
        "critical scope",
    )
    terms["multiplier"] = count(mult["dice_rolls_each"])
    terms["optional"] = turn_rider(node("turn_rider"), node("progression"))
    require(not roles, "unexpected contribution")
    program = dict(schema=schema, ports=dict(offer=terms), held=[])
    return dict(
        program=program,
        proof=[dict(proof=proof, edges=links)],
        sha256=digest(canonical(program)),
    )


def extend(g, units, schema, rows, stops):
    for k, n in sorted(g.nodes.items()):
        if n.get("kind") != "Action" or "roles" not in n:
            continue
        require(k not in stops, "ambiguous identity")
        try:
            rows[k] = compile_offer(g, units, k, schema)
        except (
            Review,
            KeyError,
            TypeError,
            IndexError,
            ValueError,
            AttributeError,
        ) as exc:
            stops[k] = {__name__: str(exc) or "malformed terms"}
        else:
            stops[k] = {}
