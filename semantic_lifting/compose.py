"""Offline mechanical composition. Native ownership is exhaustive, never a hint."""

import re

from semantic_lifting import save_grant, outcomes

from semantic_lifting.action_factory import casting_terms
from semantic_lifting.grant_clauses import clauses
from semantic_lifting.damage import Damage, positive
from semantic_lifting.elapsed_speed import duration
from semantic_lifting.activation import project
from semantic_lifting.reaction import project_window
from semantic_lifting.reviewed import require, canonical, digest
from semantic_lifting.srd_program import one


def consume(fields, expected):
    require(
        set(fields) == set(expected.split()),
        "unsupported or missing roles: "
        + str(sorted(set(fields) ^ set(expected.split()))),
    )


def lifetime(r, key, root, units):
    value = root["duration"]
    if value == "Instantaneous":
        return None
    # Some joined units also contain the first body sentence. Only split
    # after the complete typed header and a sentence-initial capital.
    header = "Duration: " + value
    local = {}
    for ref in r.proof[key]:
        text = units[ref]
        m = re.search(r"(?:^|\s)" + re.escape(header) + r"(?= [A-Z]|$)", text)
        if m:
            local[ref] = text[: m.end()]
    bound = duration(r.g, key, local)
    r.proof.update(bound["proof"])
    require(bound["maximum"] == bound["concentration"], "duration policy")
    return dict(rounds=bound["rounds"], concentration=bound["concentration"])


def contribution(r, owner, roles, attrs, concepts):
    """Qualify the granted condition independently of its lifetime."""
    rule = roles["maintains"]
    semantics = r.field(rule, "semantics")
    consume(
        semantics, "condition outgoing incoming exception conceal_equipment prevents"
    )
    label = r.concept(owner, "target_condition")
    require(
        attrs["condition"].lower() == label.removeprefix("glossary_"),
        "inconsistent grant",
    )
    require(label == semantics["condition"] and label in concepts, "condition link")
    r.node(label)
    links = r.links(rule, "uses_concept")
    require({label, semantics["incoming"], semantics["outgoing"]} <= links, "scope")
    require(
        semantics["exception"] == "observer_sees"
        and semantics["prevents"] == "requires_sight"
        and semantics["conceal_equipment"] is True,
        "visibility policy",
    )
    initiative = r.field(rule, "mechanics.initiative_roll_modifier")
    require(initiative in links, "initiative sign")
    return dict(op="grant", initiative=initiative, **semantics)


def intercept(roles, attrs):
    consume(roles, "recipient before")
    require(attrs.get("ends_ward") is True, "nonconsuming replacement")
    event = roles["before"]
    if event == "drop_to_zero":
        consume(attrs, "ends_ward trigger_hp replacement_hp")
        require(
            type(attrs["trigger_hp"]) is int and attrs["trigger_hp"] == 0, "trigger"
        )
        return dict(op="replace_hp", before=event, hp=positive(attrs["replacement_hp"]))
    consume(attrs, "ends_ward negates_effect requires_no_damage")
    require(
        event == "instant_death"
        and attrs["negates_effect"] is True
        and attrs["requires_no_damage"] is True,
        "unsupported negation",
    )
    return dict(op="negate", before=event, damage=False)


def transition(r, roles, attrs, concepts):
    consume(roles, "recipient transition")
    consume(attrs, "condition target_hp requires_not_dead range_by_level")
    target = roles["transition"]
    require(target in concepts and attrs["requires_not_dead"] is True, "target")
    policy = r.mechanics(target)
    consume(
        policy,
        "hp remains_unconscious stop_on_damage untreated_recovery untreated_recovery_hp",
    )
    require(
        type(attrs["target_hp"]) is int
        and attrs["target_hp"] == policy["hp"]
        and policy["remains_unconscious"] is True
        and policy["stop_on_damage"] is True
        and attrs["condition"] == "Stable",
        "unsupported state",
    )
    require(
        all(type(v) is int and v > 0 for v in attrs["range_by_level"].values()),
        "tier distances",
    )
    tiers = {str(positive(int(k))): v for k, v in attrs["range_by_level"].items()}
    require("1" in tiers and len(tiers) == len(attrs["range_by_level"]), "tiers")
    return dict(
        op="stabilize",
        alive=True,
        at_hp=attrs["target_hp"],
        range_by_level=tiers,
        recovery=policy["untreated_recovery"],
        regain=positive(policy["untreated_recovery_hp"]),
    )


def damage_terms(attrs):
    """Normalize typed dice keys independently of event and recipients."""
    field = one(
        (k[5:] for k in attrs if re.fullmatch(r"base_(?:[a-z]+_)?d[0-9]+", k)),
        "base dice",
    )
    flavor, _, size = field.rpartition("d")
    kind = flavor[:-1].title() if flavor else attrs.get("damage_type")
    require(isinstance(kind, str) and kind, "damage type")
    growth = "extra_" + field + "_per_slot"
    base = "base_" + field
    require(growth in attrs, "unbound growth")
    consumed = {base, growth}
    if not flavor:
        consumed.add("damage_type")
    return consumed, dict(
        kind=kind,
        sides=positive(int(size)),
        count=positive(attrs[base]),
        growth=positive(attrs[growth]),
    )


def combined_damage(r, owner, roles, attrs, concepts, spec):
    steps = []
    fields = {"range_feet"}
    used = {"recipient"}
    require(attrs.get("range_feet") == spec["feet"], "range conflict")
    if "attack" in roles:
        used.update(["attack", "natural"])
        fields.update(["attack_target_kind", "hit_damage"])
        require(
            roles["attack"] == "ranged"
            and "natural" in roles
            and attrs.get("attack_target_kind") == "creature"
            and r.concept(owner, "ranged_spell_attack") == "glossary_spell_attack",
            "attack",
        )
        natural = [r.mechanics(k) for k in roles["natural"]]
        require(
            len(natural) == 2
            and {x["natural_roll"] for x in natural} == {1, 20}
            and all(
                "attack_hit" in r.links(k, "exception_to") for k in roles["natural"]
            ),
            "natural outcomes",
        )
        m = re.fullmatch(
            r"([1-9][0-9]*)d([1-9][0-9]*) ([A-Za-z]+)", attrs.get("hit_damage", "")
        )
        require(m, "hit dice")
        steps += [
            dict(op="attack", natural=natural),
            dict(
                op="damage",
                when="hit",
                kind=m[3],
                count=positive(int(m[1])),
                sides=positive(int(m[2])),
            ),
        ]
    if "save_recipients" in roles:
        fields.update(["base_slot", "save"])
        used.update(["save_recipients", "success"])
        require(
            "saving_throw" in concepts
            and attrs.get("base_slot") == spec["level"]
            and "save" in attrs,
            "save terms",
        )
        if steps:
            used.add("save_after")
            require(roles.get("save_after") == "attack_resolved", "ambiguous sequence")
        recipients = roles["save_recipients"]
        require(recipients in ("target", "target_and_neighbors"), "save scope")
        radius = None
        if recipients == "target_and_neighbors":
            fields.add("burst_distance_feet")
            radius = positive(attrs.get("burst_distance_feet"))
        divisor = None
        if roles.get("success") == "divide":
            require("fraction_round_down" in concepts, "rounding")
            fields.add("success_divisor")
            divisor = positive(attrs.get("success_divisor"))
        else:
            require(roles.get("success") == "none", "save branch")
        consumed, dice = damage_terms(attrs)
        fields.update(consumed)
        steps += [
            dict(
                op="save", recipients=recipients, radius=radius, ability=attrs["save"]
            ),
            dict(op="damage", when="save_result", divisor=divisor, **dice),
        ]
    require(
        steps and used == set(roles) and fields == set(attrs), "unconsumed damage terms"
    )
    return steps


def verify_owners(g, key, owners):
    """A reference to another root does not transfer ownership."""
    references = {
        e["subject"]
        for e in g.edges
        if e["object"] == key
        and e["predicate"] == "uses_concept"
        and "semantics" in g.nodes.get(e["subject"], {})
    }
    parents = {o: [] for o in references}
    for e in g.edges:
        if e["predicate"] == "has_rule" and e["object"] in parents:
            parents[e["object"]].append(e["subject"])
    require(
        all(len(v) == 1 and v[0] in g.nodes for v in parents.values()),
        "ambiguous or orphan owner",
    )
    require(
        {o for o, v in parents.items() if v == [key]} == set(owners),
        "incomplete ownership",
    )


def lower(g, key, units, *, components_only=False):
    r = Damage(g, {})
    root = r.node(key)
    spec, _ = casting_terms(r, key)
    owners = sorted(r.links(key, "has_rule"))
    require(owners, "missing owned rules")
    verify_owners(g, key, owners)
    life = lifetime(r, key, root, units)
    spec["duration"] = life
    spec["concentration"] = bool(life and life["concentration"])
    require(
        spec["concentration"] == ("concentration" in r.links(key, "uses_concept")),
        "maintenance",
    )
    if root["casting_time"] == "Action":
        spec["window"] = None
    elif "reaction_event" in root:
        window = project_window(g, key, units)
        r.proof.update(window["proof"])
        spec["window"] = window["event"]
        spec.update(timing=window["timing"], refresh=window["refresh"])
    else:
        project(r, key, units)
        require(False, "unbound effect after casting terms")
    distance = root["range"]
    linked = any("delivery" in r.field(k, "semantics") for k in owners)
    if distance == "Self" and linked:
        spec["feet"] = 0
    else:
        require(
            distance == "Touch" or re.fullmatch("[1-9][0-9]* feet", distance), "range"
        )
        spec["feet"] = None if distance == "Touch" else int(distance.split()[0])
    spec["components"] = root["components"]
    if linked:
        ports, held = outcomes.compile_terms(r, key, owners, spec)
        require(not held or components_only, "unresolved obligations: " + str(held))
        spec["held"] = held
        steps = [dict(op="linked_save", ports=ports)]
    elif any("on_failure" in r.field(k, "semantics") for k in owners):
        steps = [save_grant.lower(r, key, owners, spec)]
    else:
        steps = ordinary_steps(r, key, owners, spec, life)
    spec["steps"] = steps
    return dict(
        program=spec,
        proof=r.proof,
        edges=sorted(r.edges),
        sha256=digest(canonical(spec)),
    )


def ordinary_steps(r, key, owners, spec, life):
    terms = set()
    steps = []
    for owner in owners:
        roles = r.field(owner, "semantics")
        attrs = r.mechanics(owner)
        concepts = r.links(owner, "uses_concept")
        require(key in concepts, "orphan")
        require("recipient" in roles, "recipient role")
        terms.add(roles["recipient"])
        if "transition" in roles:
            steps.append(transition(r, roles, attrs, concepts))
        elif "maintains" in roles:
            spec.update(clauses(r, key, owner, roles, attrs))
            steps.append(contribution(r, owner, roles, attrs, concepts))
        elif "before" in roles:
            steps.append(intercept(roles, attrs))
        elif "save_recipients" in roles or "attack" in roles:
            steps.extend(combined_damage(r, owner, roles, attrs, concepts, spec))
        else:
            require(False, "unknown consequence")
    spec["recipient"] = one(terms, "ambiguous binding")
    require(
        spec["recipient"] == ("event_source" if spec["window"] else "selected"),
        "binding",
    )
    if len(owners) > 1:
        require(
            all("before" in s for s in steps)
            and len({s["before"] for s in steps}) == len(steps),
            "unresolved order",
        )
        steps.sort(key=lambda s: s["before"])
    require(
        all(bool(life) == ("before" in s or s["op"] == "grant") for s in steps),
        "lifetime",
    )
    return steps
