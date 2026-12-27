"""Link independently justified, recipient-local contributions to h4.action/1."""

import re

from semantic_lifting import compose, target_scaling
from semantic_lifting.action_factory import casting_terms
from semantic_lifting.damage import Damage, positive
from semantic_lifting.reviewed import canonical, digest, require
from semantic_lifting.srd_program import one

# Select by native mechanical vocabulary. No roster, action name or expected output.
SIGNALS = {
    "grant_resistance",
    "incoming_attacks",
    "choose_skill",
    "save_advantage",
    "source_roles_end",
    "ends_charm_on_caster_side_damage",
    "start_turn_refresh",
}


def applicable(view, owners):
    for o in owners:
        m = view.nodes[o].get("mechanics", {})
        if (
            SIGNALS.intersection(m)
            or {"abilities", "roll_kind", "modifier"} <= m.keys()
        ):
            return True
    return False


def strings(xs):
    require(
        isinstance(xs, list)
        and xs
        and all(isinstance(x, str) and x.strip() for x in xs)
        and len(xs) == len(set(xs)),
        "expected distinct alternatives",
    )
    return sorted(xs)


def collect(r, key, owners):
    compose.verify_owners(r.g, key, owners)
    values = {}
    scope = {}
    refs = set()
    for owner in sorted(owners):
        node = r.node(owner)
        require(
            node.keys()
            <= {
                "id",
                "claim",
                "type",
                "semantics",
                "mechanics",
                "eligible_types",
                "lifetime",
                "recipient",
            }
            and node.get("type") == "Rule",
            "unbound owner fields",
        )
        part = r.mechanics(owner)
        require(
            part and not part.keys() & values.keys(), "duplicate mechanical provider"
        )
        values.update(part)
        for role, value in r.field(owner, "semantics").items():
            require(
                canonical(scope.setdefault(role, value)) == canonical(value),
                "role conflict",
            )
        if "eligible_types" in node:
            require(
                node["eligible_types"] == part.get("choose_one_resistance")
                and node.get("recipient") == "target"
                and node.get("lifetime") == "active_effect",
                "choice conflict",
            )
        refs.update(r.links(owner, "uses_concept"))
    return values, scope, refs - {key} - set(owners)


def condition(r, owners, fields, scope, refs):
    label = one(
        [fields.pop(n) for n in ("condition", "failed_condition") if n in fields],
        "condition",
    )
    subject = one(
        [
            obj
            for o in owners
            for role in ("failed_save_condition", "failed_save_condition_context")
            for obj in r.links(o, "uses_concept", role)
        ],
        "failed save definition",
    )
    require(
        scope.pop("on_failure", None) == "grant_condition"
        and r.field(subject, "condition_label") == label,
        "condition mismatch",
    )
    rule = r.concept(subject, "condition_definition")
    links = r.links(rule, "uses_concept")
    terms = r.mechanics(rule)
    require(
        {subject, "advantage", "ability_check", terms.get("target_rule")} <= links
        and terms.get("blocks_attack") is True
        and terms.get("blocks_damaging_target") is True
        and terms.get("blocks_magical_target") is True
        and terms.get("social_advantage") is True,
        "unresolved restriction",
    )
    refs.difference_update({subject, rule})
    return {
        "label": label,
        "prohibit": ["attack", "damaging", "magical"],
        "interaction": "advantage",
    }


def read_rolls(r, m, s, refs):
    rolls = []
    if "save_advantage" in m:
        match = strings(m.pop("save_advantage"))
        require("advantage" in refs, "unbound save modifier")
        rolls.append(dict(event="save", role="actor", mode="advantage", purposes=match))
    if "incoming_attacks" in m:
        mode = m.pop("incoming_attacks")
        senses = strings(m.pop("excluded_perception", None))
        require(
            mode
            == s.pop("incoming", None)
            == str(m.pop("attack_modifier", None)).lower()
            and mode in {"advantage", "disadvantage"}
            and {
                mode,
                "attack_roll",
                "creature",
                *("glossary_" + x.lower() for x in senses),
            }
            <= refs,
            "perception scope",
        )
        rolls.append(
            dict(event="attack", role="target", mode=mode, except_senses=senses)
        )
        refs.difference_update("glossary_" + x.lower() for x in senses)
    choices = {}
    if "roll_kind" in m:
        require(
            m.pop("roll_kind") == "ability_check" and "ability_check" in refs,
            "check scope",
        )
        if "bonus" in m:
            match = re.fullmatch(r"1d([1-9][0-9]?)", str(m.pop("bonus")))
            require(match and m.pop("choose_skill", None) is True, "skill die")
            skills = {
                k
                for k, n in r.g.nodes.items()
                if "label" in n and r.g.links(k, "uses_concept", "typical_ability")
            }
            choices["skill"] = strings([r.field(x, "label") for x in sorted(skills)])
            rolls.append(
                dict(
                    event="check",
                    role="actor",
                    match="skill",
                    die=positive(int(match[1])),
                )
            )
        if "modifier" in m:
            mode = str(m.pop("modifier")).lower()
            require(
                mode in ("advantage", "disadvantage") and mode in refs, "ability mode"
            )
            choices["ability"] = strings(m.pop("abilities", None))
            rolls.append(dict(event="check", role="actor", match="ability", mode=mode))
    if any(v["event"] == "attack" for v in rolls):
        refs.difference_update({"attack_roll", "creature"})
    if any(v["event"] == "check" for v in rolls):
        refs.discard("ability_check")
    for rule in rolls:
        refs.discard(rule.get("mode"))
    return rolls, choices


def defenses(r, m, refs, ports, choices):
    if "conditions_ended" in m:
        labels = strings(m.pop("conditions_ended"))
        for label in labels:
            term = "glossary_" + label.lower()
            require(term in refs, "removal definition")
            refs.remove(term)
        ports["remove"] = labels
    if "grant_resistance" in m:
        require(
            m.pop("grant_resistance") is True and "damage_resistance" in refs,
            "resistance provider",
        )
        refs.remove("damage_resistance")
        r.node("damage_resistance")
        if "choose_one_resistance" in m:
            choices["damage_type"] = strings(m.pop("choose_one_resistance"))
            ports["resistance"] = dict(choice="damage_type")
        else:
            ports["resistance"] = dict(types=strings(m.pop("resistance", None)))
    if "condition_immunity" in m:
        label = m.pop("condition_immunity")
        term = "glossary_" + str(label).lower()
        require(
            term in refs
            and r.field("condition_immunity", "prevents_condition") is True,
            "immunity policy",
        )
        refs.remove(term)
        ports["immunity"] = [label]


def subscriptions(r, m, refs):
    rules = []
    if "temporary_hp_event" in m:
        require(
            m.pop("temporary_hp_event") == "start_of_targets_turn"
            and m.pop("start_turn_refresh", None) is True
            and m.pop("temporary_hp_source", None)
            == "caster_spellcasting_ability_modifier",
            "temporary grant",
        )
        policy = {"temporary_hit_points", "temp_hp_no_stack", "temp_hp_duration"}
        require(
            policy <= refs
            and r.mechanics("temp_hp_no_stack")["choices"] == ["keep_old", "take_new"],
            "replacement",
        )
        refs.difference_update(policy)
        rules.append(dict(event="turn_start", role="actor", offer="casting_modifier"))
    if "ends_charm_on_caster_side_damage" in m:
        require(
            m.pop("ends_charm_on_caster_side_damage") is True
            and "source_roles_end" not in m,
            "release conflict",
        )
        m["source_roles_end"] = ["caster", "ally"]
    if "source_roles_end" in m:
        sides = strings(m.pop("source_roles_end"))
        require(set(sides) <= {"caster", "ally", "other"}, "source relationship")
        rules.append(
            dict(event="damage", role="target", from_roles=sides, release="recipient")
        )
    return rules


def lower(g, key, units, *, components_only=False):
    r = Damage(g, {})
    root = r.node(key)
    spec, _ = casting_terms(r, key)
    owners = r.links(key, "has_rule")
    m, s, refs = collect(r, key, owners)
    require(
        "mechanics" not in root and root.get("casting_time") == "Action",
        "cast obligations",
    )
    duration = compose.lifetime(r, key, root, units)
    require(
        duration
        and duration["concentration"]
        == ("concentration" in r.links(key, "uses_concept")),
        "maintenance",
    )
    require(
        s.pop("lifetime", "spell_end") == "spell_end"
        and m.pop("ends", "spell_end") == "spell_end",
        "expiry",
    )
    if "hours" in m:
        require(
            positive(m.pop("hours")) * 600 == duration["rounds"],
            "duration disagreement",
        )
    distance = root.get("range")
    recipient = s.pop("recipient", None)
    require(
        recipient in ("selected", "caster")
        and m.pop("recipient", recipient) == recipient,
        "recipient",
    )
    if distance in ("Self", "Touch"):
        require((distance == "Self") == (recipient == "caster"), "origin")
        feet = 0 if distance == "Self" else None
    else:
        feet = positive(m.pop("range_feet", None))
        require(
            distance == f"{feet} feet" and recipient == "selected", "range conflict"
        )
    if "choose_skill" in m:
        require(type(m.get("requires_willing")) is bool, "missing willingness")
    if "requires_touch" in m:
        require(m.pop("requires_touch") is True and distance == "Touch", "touch")
    spec.update(
        duration=duration,
        concentration=duration["concentration"],
        components=root["components"],
        feet=feet,
        recipient=recipient,
    )
    if "base_targets" in m:
        cap = target_scaling.project(g, key)
        spec["capacity"] = {field: m.pop(field) for field in target_scaling.FIELDS}
        require(
            all(spec["capacity"][k] == cap[k] for k in spec["capacity"])
            and m.pop("extra_targets_per_level", cap["extra_targets_per_slot"])
            == cap["extra_targets_per_slot"]
            and s.pop("capacity", "slot") == "slot",
            "scaling",
        )
        refs.discard("spell_higher_slot_level")
        r.node("spell_higher_slot_level")
    if "consumed_gp_minimum" in m:
        cost = positive(m.pop("consumed_gp_minimum"))
        require("M (" in spec["components"], "material")
        spec["material"] = dict(consume=True, minimum_gp=cost)
    require(
        ("GP" in spec["components"].upper()) == ("material" in spec), "material policy"
    )
    selection = dict(
        kind=recipient,
        willing=m.pop("requires_willing", False),
        visible=m.pop("requires_visible", False),
    )
    require(
        all(type(selection[k]) is bool for k in ("willing", "visible")), "eligibility"
    )
    for field in ["type", "target_kind"]:
        if field in m:
            require("creature" not in selection, "duplicate type")
            selection["creature"] = m.pop(field)
    branch = {"entry": {"subject": selection}}
    lane = "automatic"
    if "save" in m:
        lane = "save"
        require("saving_throw" in refs and selection["visible"], "save")
        refs.remove("saving_throw")
        branch["entry"].update(
            ability=m.pop("save"),
            advantage_if_fighting=m.pop("advantage_if_fighting_caster_side", False),
        )
        if branch["entry"]["advantage_if_fighting"]:
            require("advantage" in refs, "save modifier")
            refs.remove("advantage")
        refs.discard("creature")
        branch["condition"] = condition(r, owners, m, s, refs)
        if "attitude" in m:
            branch["attitude"] = m.pop("attitude")
        if "learns_at_spell_end" in m:
            require(m.pop("learns_at_spell_end") is True, "release knowledge")
            branch["awareness"] = True
    if "ability" in branch["entry"]:
        require(
            type(branch["entry"]["advantage_if_fighting"]) is bool
            and isinstance(branch["entry"]["ability"], str),
            "save terms",
        )
    rolls, choices = read_rolls(r, m, s, refs)
    defenses(r, m, refs, branch, choices)
    for field, values in (
        ("choices", choices),
        ("rolls", rolls),
        ("subscriptions", subscriptions(r, m, refs)),
    ):
        if values:
            branch[field] = values
    require(not m and not s and not refs, "unbound obligations")
    require(set(branch) - {"entry", "choices"}, "empty effect")
    entry = branch.pop("entry")
    spec["steps"] = [
        dict(op="linked_action", ports={lane: dict(entry=entry, contributions=branch)})
    ]
    return dict(
        program=spec,
        proof=r.proof,
        edges=sorted(r.edges),
        sha256=digest(canonical(spec)),
    )
