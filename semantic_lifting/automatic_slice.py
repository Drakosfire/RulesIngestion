"""Serialize only the supported two-save profile to the frozen SL3 vocabulary."""
from semantic_lifting.srd_program import Slice, require

STOP = {"damage": "target_takes_damage", "wake_action_5ft": "actor_within_5_ft_spends_action_to_wake_target"}


def lower(facts):
    mode, first, final = facts.validate()
    root = facts.root
    graph = Slice({}, [], facts.evidence)

    def link(s, p, o, **fields):
        graph.edges.append(dict(subject=s, predicate=p, object=o, **fields))

    def concept(s, role, o):
        link(s, "uses_concept", o, role=role)

    def node(name, *sources, **fields):
        require(name not in graph.nodes, "identity collision")
        graph.nodes[name] = fields
        for ref in sorted(set.union(*(facts.support(*pair) for pair in sources))):
            link(name, "supported_by", ref)

    implied = facts.values("entails", final)
    kept = facts.values("persists", final)
    require(len({root, mode, final, *implied}) == 3 + len(implied), "ambiguous roles")
    for name in {mode, final, *implied}:
        graph.nodes[name] = {}
    node(root, ("kind", root), ("maintained_by", root), kind="Spell")
    concept(root, "duration_mode", mode)
    for rule in ("@initial", "@repeat", "@exception", "@stop"):
        link(root, "has_rule", rule)
    node("@initial", ("test_failure", "initial"), ("initial_until", "target"), ("repeat_when", "target"),
         actor="target", trigger="target_selected_for_cast",
         on_failure=[f"grant_{first}_from_cast", "schedule_repeat_at_end_of_targets_next_turn"])
    node("@repeat", ("test_failure", "repeat"), ("repeat_when", "target"),
         ("repeat_until", "target"), ("repeat_success", "target"), ("initial_until", "target"),
         trigger="end_of_targets_next_turn", requires="active_pending_target_effect",
         on_failure=f"grant_{final}_for_duration_subject_to_target_early_end",
         on_success=f"{first}_expires_no_{root}_{final}",
         success_spell_lifecycle=f"not_explicitly_specified_by_{root}_text")
    node("@choice", ("can_choose_failure", "save"), mechanics=dict(result="failure", roll_required=False))
    node("@priority", ("conflict", "exception"), ("priority", "initial"), ("priority", "repeat"))
    node("@exception", ("auto_pass", "initial"), ("auto_pass", "repeat"),
         actor="target", outcome="automatic_success", any_of=sorted(facts.values("auto_pass", "initial")))
    concept("@exception", f"resolves_{root}_save_outcome_priority", "@priority")
    link("@exception", "exception_to", "@choice", scope=f"initial_and_repeat_{root}_save_outcome")
    for stage, condition in (("@initial", first), ("@repeat", final)):
        concept(stage, "failure_condition", condition)
        concept(stage, "choice", "@choice")
        link("@exception", "exception_to", stage, scope="save_outcome")
    node("@release", ("loss_ends", mode), ("breaks", first),
         scope=f"{mode}_dependent_effect", on_end=f"end_effect_requiring_{mode}")
    link("@release", "defines", mode)
    concept("@release", "termination_condition", first)
    node("@event", ("breaks", first), mechanics=dict(end_events=[first]))
    link(mode, "has_rule", "@event")
    concept("@event", "event", first)
    for name in ("@cause", "@glossary"):
        node(name, ("entails", final), ("persists", final))
    graph.nodes["@cause"]["probes"] = [f"stay_{c}_when_{final}_ends" for c in sorted(kept)]
    graph.nodes["@glossary"]["mechanics"] = dict(applies_conditions=sorted(implied),
                                                **{f"{c}_persists": True for c in kept})
    link(final, "has_rule", "@glossary")
    concept("@glossary", "definition", "@cause")
    concept("@cause", "condition", final)
    for c in sorted(implied):
        concept("@cause", "entailed_condition", c)
    node("@stop", ("target_end", root), scope="cast_target",
         any_of=sorted(STOP[c] for c in facts.values("target_end", root)),
         effects=["revoke_grants_from_this_target_effect", "cancel_pending_repeat"])
    return graph
