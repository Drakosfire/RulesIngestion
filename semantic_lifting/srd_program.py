"""Decode one reviewed SRD graph profile. Refuse unsupported or ambiguous joins."""
from dataclasses import dataclass

from semantic_lifting.composition import Review
from semantic_lifting.effect_program import Program


def require(ok, why):
    if not ok:
        raise Review(why)


def one(values, why):
    items = set(values)
    require(len(items) == 1, why)
    return items.pop()


@dataclass
class Slice:
    nodes: dict
    edges: list
    evidence: dict

    def links(self, subject, predicate, role=None):
        return {e["object"] for e in self.edges if e["subject"] == subject
                and e["predicate"] == predicate and (role is None or e.get("role") == role)}

    def concept(self, subject, role):
        return one(self.links(subject, "uses_concept", role), role)

    def compile(self):
        nodes = self.nodes
        root = one((k for k, n in nodes.items() if n.get("kind") == "Spell"), "spell")
        rules = self.links(root, "has_rule")
        first = one((r for r in rules if nodes[r].get("trigger") == "target_selected_for_cast"), "initial")
        repeat = one((r for r in rules if nodes[r].get("trigger") == "end_of_targets_next_turn"), "repeat")
        initial = self.concept(first, "failure_condition")
        final = self.concept(repeat, "failure_condition")
        require(nodes[first]["actor"] == "target" and
                nodes[first]["on_failure"] == [f"grant_{initial}_from_cast",
                                               "schedule_repeat_at_end_of_targets_next_turn"],
                "initial grant or clock")
        step = nodes[repeat]
        require(step["requires"] == "active_pending_target_effect" and
                step["on_failure"] == f"grant_{final}_for_duration_subject_to_target_early_end" and
                step["on_success"] == f"{initial}_expires_no_{root}_{final}" and
                step["success_spell_lifecycle"] == f"not_explicitly_specified_by_{root}_text",
                "unsupported repeat lifecycle")
        exception = one((r for r in rules if nodes[r].get("outcome") == "automatic_success"), "exception")
        scopes = {(e["object"], e.get("scope")) for e in self.edges
                  if e["subject"] == exception and e["predicate"] == "exception_to"}
        voluntary = one((k for k, scope in scopes if scope == f"initial_and_repeat_{root}_save_outcome"),
                        "voluntary priority")
        priority = self.concept(exception, f"resolves_{root}_save_outcome_priority")
        require(nodes[exception]["actor"] == "target" and nodes[exception]["any_of"] and
                nodes[voluntary]["mechanics"] == {"result": "failure", "roll_required": False}
                and all(voluntary in self.links(r, "uses_concept") for r in (first, repeat)),
                "voluntary outcome")
        automatic = frozenset(label for label, rule in (("initial", first), ("repeat", repeat))
                              if (rule, "save_outcome") in scopes)
        require(len(automatic) == 2, "incomplete exception scope")

        mode = self.concept(root, "duration_mode")
        lifecycle = one((k for k in nodes if mode in self.links(k, "defines")
                         and nodes[k].get("scope") == f"{mode}_dependent_effect"), "maintenance")
        require(nodes[lifecycle]["on_end"] == f"end_effect_requiring_{mode}", "maintenance release")
        condition = self.concept(lifecycle, "termination_condition")
        # Same join as Precision L's consequence index, scoped to this duration mode.
        end_rule = one((r for r in self.links(mode, "has_rule")
                        if condition in nodes[r].get("mechanics", {}).get("end_events", [])
                        and condition in self.links(r, "uses_concept")), "termination event")
        cause = one((r for r in nodes if final in self.links(r, "uses_concept", "condition")
                     and self.links(r, "uses_concept", "entailed_condition")), "condition grant")
        implied = self.links(cause, "uses_concept", "entailed_condition")
        glossary = one((r for r in self.links(final, "has_rule") if cause in self.links(r, "uses_concept")
                        and "applies_conditions" in nodes[r].get("mechanics", {})), "condition glossary")
        mechanics = nodes[glossary]["mechanics"]
        require(implied == {c.casefold() for c in mechanics["applies_conditions"]}, "entailment drift")
        persists = frozenset(c for c in implied if mechanics.get(f"{c}_persists") is True)
        require(persists == {c for c in implied if f"stay_{c}_when_{final}_ends" in nodes[cause]["probes"]},
                "persistence drift")
        stop = one((r for r in rules if nodes[r].get("scope") == "cast_target"), "target end")
        require(set(nodes[stop]["effects"]) == {"revoke_grants_from_this_target_effect", "cancel_pending_repeat"},
                "target cleanup")
        used = {root, first, repeat, exception, voluntary, priority, lifecycle, end_rule, cause, glossary, stop}
        refs = {r: self.links(r, "supported_by") for r in used}
        require(all(ids and ids <= self.evidence.keys() for ids in refs.values()), "uncited rule")
        program = Program(initial, final, frozenset((final, c) for c in implied), persists,
                          frozenset({condition}), frozenset(nodes[stop]["any_of"]), automatic,
                          nodes[voluntary]["mechanics"]["result"], mode)
        return program, refs
