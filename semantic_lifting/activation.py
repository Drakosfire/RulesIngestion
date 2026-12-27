"""Read casting alternatives independently of the effect clock and its recipients."""

import re
from semantic_lifting.damage import Damage
from semantic_lifting.action_factory import casting_terms
from semantic_lifting.reaction import project_window
from semantic_lifting.reviewed import require


def long_cast(r, minutes):
    term = r.mechanics("spell_long_cast")
    seconds = r.mechanics("combat_round_duration").get("approx_seconds")
    require(
        term.get("minimum_minutes") == 1
        and term.get("each_caster_turn_action") == "Magic"
        and term.get("requires_concentration") is True
        and term.get("break_result") == "fails"
        and term.get("retry") == "start_over"
        and term.get("slot_expended_on_break") is False
        and type(seconds) is int
        and seconds > 0
        and 60 % seconds == 0,
        "unbound extended casting",
    )
    return dict(
        turns=minutes * 60 // seconds,
        action=term["each_caster_turn_action"],
        focus=True,
    )


def project(r, key, units):
    r.node("spell_casting_time")
    header = r.field(key, "casting_time")
    require(isinstance(header, str), "casting header")
    base = header.removesuffix(" or Ritual")
    if base.startswith("Reaction,"):
        gate = r.mechanics("spell_casting_time_triggers")
        require(
            gate.get("reaction_requires_entry_trigger") is True and base == header,
            "reaction policy",
        )
        # A label is insufficient to bind a pending interrupt.
        require("reaction_event" in r.node(key), "unbound reaction trigger")
        window = project_window(r.g, key, units)
        r.proof.update(window["proof"])
        return dict(reaction={k: window[k] for k in ("event", "timing", "refresh")})
    if base == "Bonus Action" or base.startswith("Bonus Action,"):
        policy = r.mechanics("bonus_action_timing")
        require(
            base == header
            and policy.get("own_turn_only") is True
            and policy.get("blocked_when_cannot_act") is True
            and policy.get("default") == "choose_on_own_turn"
            and r.mechanics("bonus_action_grant").get("requires_explicit_grant") is True
            and r.mechanics("bonus_action_limit").get("max_per_own_turn") == 1
            and r.mechanics("spell_casting_time_triggers").get(
                "bonus_action_requires_trigger_if_entry_specifies"
            )
            is True,
            "bonus policy",
        )
        term = dict(action="Bonus Action", turns=0)
        if base != "Bonus Action":
            m = re.fullmatch(
                r"Bonus Action, which you take immediately after hitting a (target|creature) with a (Melee weapon or an Unarmed Strike|weapon)",
                base,
            )
            require(m, "unbound bonus event")
            term.update(
                after="hit",
                creature=m[1] == "creature",
                kinds=["weapon"] if m[2] == "weapon" else ["melee_weapon", "unarmed"],
            )
        return dict(bonus=term)
    minutes = 0
    if base == "Action":
        modes = dict(action=dict(action="Magic", turns=0))
    else:
        m = re.fullmatch(r"([1-9][0-9]*) (minute|hour)s?", base)
        require(m, "unbound casting alternative")
        minutes = int(m[1]) * (60 if m[2] == "hour" else 1)
        modes = dict(extended=long_cast(r, minutes))
    if header != base:
        ritual = r.mechanics("spell_ritual_general")
        require(
            ritual.get("slots_spent") == 0
            and ritual.get("requires_ritual_tag") is True
            and ritual.get("prepared_by_default") is True
            and ritual.get("additional_minutes") == 10,
            "ritual policy",
        )
        modes["ritual"] = dict(
            **long_cast(r, minutes + ritual["additional_minutes"]),
            prepared=True,
            slots=0,
        )
    return modes


def component(g, key, units):
    r = Damage(g, {})
    spec, _ = casting_terms(r, key)
    spec.update(
        activation=project(r, key, units),
        schema="h4.action/1",
        ports={"activation": {}},
        held=["effect"],
    )
    return dict(program=spec, proof=r.proof, edges=sorted(r.edges))
