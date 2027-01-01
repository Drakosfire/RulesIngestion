"""One execution schema. The compiler consumes relationships, never a release list."""

from copy import deepcopy
from semantic_lifting.common_terms import providers
from semantic_lifting.reviewed import canonical, digest, require

SCHEMA = "h4.action/1"


def extract(source, keys):
    return {k: source.pop(k) for k in keys.split() if k in source}


def combine(left, right):
    """Duplicate providers must agree down to the leaf, including its type."""
    if isinstance(left, dict) and isinstance(right, dict):
        return {
            **left,
            **{k: combine(left[k], v) if k in left else v for k, v in right.items()},
        }
    require(canonical(left) == canonical(right), "conflicting mechanical claims")
    return left


def attack(fields):
    entry = extract(fields, "count critical natural")
    entry["kind"] = fields.pop("delivery", "ranged")
    pool = dict(
        kind=fields.pop("kind"), count=fields.pop("dice"), sides=fields.pop("sides")
    )
    {"dice": pool, "count": entry}[fields.pop("scale")]["growth"] = fields.pop("growth")
    branch = dict(
        entry=entry,
        pool=pool,
        roll=extract(fields, "modes opposed signed minimum ability feature source"),
    )
    if hit := fields.pop("on_hit", None):
        branch["next" if hit["kind"] == "next_attack" else "on_hit"] = hit
    branch.update(extract(fields, "miss delayed"))
    return branch


def saving_damage(fields, selection):
    d = dict(fields.pop("damage"))
    require(
        d.pop("op") == "save_damage" and d.pop("resolution") == "saving_throw",
        "save entry",
    )
    ability = fields.pop("ability")
    require(d.pop("ability") == ability, "ability")
    subject = dict(
        kind=selection.get(
            "shape", "sphere" if "radius" in selection else selection["target"]
        )
    )
    if "radius" in selection or "extent" in selection:
        subject["radius"] = selection.get("radius", selection.get("extent"))
    entry = dict(
        ability=ability.title(),
        subject=subject,
        scope=d.pop("scope"),
        **extract(d, "direct selection visible perception type_save alternative"),
    )
    success = d.pop("success")
    require(
        success == {"kind": "none"} or success == {"kind": "floor", "divisor": 2},
        "fraction",
    )
    pool = dict(
        kind=d.pop("damage_type"),
        count=d.pop("base"),
        sides=d.pop("sides"),
        divisor=success.get("divisor"),
        growth=d.pop("growth"),
        **extract(d, "pools mixed"),
    )
    branch = dict(
        entry=entry,
        pool=pool,
        **extract(d, "delayed area_effect consequences object_damage on_death terrain"),
    )
    if following := d.pop("on_failure", None):
        require(following["kind"] == "next_attack", "unbound failure")
        branch["next"] = following
    require(not d, "unused damage terms")
    return branch


def runtime_terms(row):
    (step,) = row["steps"]
    f = dict(step)
    op = f.pop("op")
    spec = extract(
        f, "price level turn_limit components casting_time concentration material"
    )
    if op == "attack":
        spec["turn_limit"] = f.pop("limit", None)
    if "base_targets" in f:
        spec["capacity"] = dict(
            base_slot=spec["level"], **extract(f, "base_targets extra_targets_per_slot")
        )
    if "seconds" in f:
        spec["duration"] = dict(
            concentration=spec["concentration"], **extract(f, "seconds rounds")
        )
    selection = extract(
        f,
        "visible target range range_feet radius radius_feet maximum_targets shape extent maximum_cubes width requires_willing creature_type cone_feet",
    )
    if selection:
        spec["selection"] = selection
    if op == "attack":
        ports = dict(attack=attack(f))
    elif op == "save_damage":
        ports = dict(save=saving_damage(f, selection))
    elif op == "save_condition":
        failure = dict(f.pop("on_failure"))
        boundary = failure.pop("until")
        require(
            failure.pop("cannot_see") is True
            and failure.pop("automatic_failure") == "ability_checks_requiring_sight",
            "sense",
        )
        mode = failure.pop("opposed_mode")
        definition = dict(lost="sight", fails_checks_requiring="sight", **failure)
        ports = dict(
            save=dict(
                entry=dict(
                    ability=f.pop("ability"),
                    subject=dict(kind="cone", radius=selection["cone_feet"]),
                ),
                grant=dict(
                    clock=dict(until=boundary), definition=definition, opposed_mode=mode
                ),
            )
        )
    elif op == "lifecycle":
        cycle = row["lifecycle"]
        start = cycle["stages"][cycle["entry"]]
        require(
            extract(f, "ability exceptions")
            == {k: start[k] for k in ("ability", "exceptions")},
            "stage entry",
        )
        ports = dict(
            save=dict(
                entry=dict(
                    ability=start["ability"],
                    subject=dict(kind=selection["target"], radius=selection["radius"]),
                    exceptions=start["exceptions"],
                ),
                stages=cycle["stages"],
                initial=cycle["entry"],
                implies=cycle["implies"],
                maintenance=cycle["maintenance"],
                stops=cycle["stops"],
            )
        )
    else:
        branch = {}
        if "save" in f and (ability := f.pop("save")):
            branch["entry"] = dict(
                ability=ability,
                subject=dict(kind="selected", visible=selection["visible"]),
            )
        if "ability" in f:
            spec["casting"] = extract(f, "ability caster")
        if "removal" in f:
            branch["remove"] = f.pop("removal")
        if "policy" in f:
            kind = "temporary" if "extra_per_slot" in f else "restore"
            branch[kind] = extract(
                f,
                "base growth sides flat increment policy restore_temporary modifiers extra_per_slot",
            )
        if "change" in f:
            branch["grant"] = f.pop("change")
        if "modifier" in f:
            branch["derive"] = f.pop("modifier")
        if "signed_die" in f:
            branch["roll"] = extract(f, "rolls signed_die")
        if "on_failure" in f:
            branch["grant"] = dict(
                definition=f.pop("on_failure"), clock=spec["duration"]
            )
        branch.update(extract(f, "ranking retry"))
        require(set(branch) - {"entry", "ranking", "retry"}, "unbound effect")
        ports = {"save" if "entry" in branch else "automatic": branch}
    require(not f, "unconsumed fields " + str(sorted(f)))
    return dict(**spec, ports=ports)


def research_terms(row):
    p = deepcopy(row["program"])
    steps = p.pop("steps")
    first = steps[0]
    op = first["op"]
    if op == "linked_action":
        ports = first["ports"]
    elif op == "save_grant":
        require(first["choice"] == "caster_per_recipient_before_roll", "choice")
        ports = dict(
            save=dict(
                entry=dict(
                    ability=first["ability"],
                    subject=dict(kind="selected", visible=first["visible_required"]),
                ),
                grant=dict(conditions=first["conditions"], clock=p["duration"]),
                retry=first["retry"],
            )
        )
    elif op == "save":
        require(
            len(steps) == 2
            and first["recipients"] == "target"
            and steps[1]["when"] == "save_result",
            "reaction scope",
        )
        d = steps[1]
        ports = dict(
            save=dict(
                entry=dict(ability=first["ability"], subject=dict(kind="event_source")),
                pool=extract(d, "kind count sides divisor growth"),
            )
        )
    elif op == "grant":
        del first["op"]
        ports = dict(automatic=dict(grant=first))
    elif op == "stabilize":
        del first["op"]
        ports = dict(automatic=dict(stabilize=first))
    else:
        require(
            all(s["op"] in ("replace_hp", "negate") for s in steps),
            "unbound transition",
        )
        ports = dict(automatic=dict(intercept=steps))
    if "pool" in ports.get("save", {}):
        d = ports["save"]["pool"]
        if type(d.get("growth")) is int:
            d["growth"] = (
                dict(basis="slot", base=p["level"], increment=d["growth"])
                if d["growth"]
                else dict(basis="fixed", base=p["level"])
            )
    return dict(**p, ports=ports)


def compile_all(graph, units):
    live, outcomes, holds = providers(graph, units)
    rows = {}
    for key in sorted(live.keys() | outcomes.keys()):
        root = graph.nodes[key]
        p = {}
        proof = []
        if key in live:
            p = runtime_terms(live[key])
            proof.append(live[key])
        if key in outcomes:
            row = outcomes[key]
            p = combine(p, research_terms(row))
            proof.append(row)
        p.update(schema=SCHEMA)
        p.setdefault("held", [])
        p.setdefault("concentration", False)
        p.setdefault("components", root.get("components"))
        p.setdefault("casting_time", root.get("casting_time"))
        if "feet" not in p:
            raw = root.get("range", "")
            if raw.endswith(" feet") and raw.split()[0].isdigit():
                p["feet"] = int(raw.split()[0])
            elif raw == "Self":
                p["feet"] = 0
            else:
                p["feet"] = None
        require(
            p["level"] == root["level"] and all(t["proof"] for t in proof),
            "missing proof",
        )
        owners = [dict(proof=t["proof"], edges=t["edges"]) for t in proof]
        rows[key] = dict(program=p, proof=owners, sha256=digest(canonical(p)))
    from semantic_lifting import offers

    offers.extend(graph, units, SCHEMA, rows, holds)
    from semantic_lifting import items

    items.extend(graph, units, SCHEMA, rows, holds)
    from semantic_lifting import owned_strikes

    owned_strikes.extend(graph, units, SCHEMA, rows, holds)
    from semantic_lifting import repeated_offers

    repeated_offers.extend(graph, units, SCHEMA, rows, holds)
    return rows, holds
