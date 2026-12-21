"""Synthetic controls independent of the SRD oracle and book."""
from dataclasses import replace

import pytest

from semantic_lifting.composition import Review
from semantic_lifting.effect_program import Cast, Program, Save, Stop, Target


def program():
    return Program("hush", "still", frozenset({("still", "hush"), ("still", "mark")}),
                   frozenset({"mark"}), frozenset({"hush"}), frozenset({"bell"}),
                   frozenset({"initial", "repeat"}), "failure", "channel")


def scene(p=None):
    return Cast(p or program(), "a", {"a": Target(), "b": Target(), "c": Target()})


def test_owner_fails_after_another_target_and_a_success():
    cast = scene()
    cast.apply(Save("initial", "b", "failure"))
    cast.apply(Save("initial", "c", "success"))
    assert cast.maintained
    cast.apply(Save("initial", "a", "failure"))
    assert not cast.maintained
    assert cast.targets["a"].phase == cast.targets["b"].phase == "ended"
    assert cast.targets["c"].phase == "initial_success"
    with pytest.raises(Review):
        cast.apply(Save("repeat", "b", "failure"))


def test_owner_match_alone_cannot_terminate_and_repeat_can():
    cast = scene(replace(program(), breaks=frozenset({"mark"})))
    cast.apply(Save("initial", "a", "failure"))
    assert cast.maintained
    cast.apply(Save("repeat", "a", "failure"))
    assert not cast.maintained
    assert cast.targets["a"].conditions(cast.program) == {"mark"}


def test_target_release_preserves_other_sources():
    cast = scene()
    cast.targets["b"] = Target(external=frozenset({"hush"}))
    for actor in ("b", "c"):
        cast.apply(Save("initial", actor, voluntary=True))
    cast.apply(Stop("bell", "b"))
    assert cast.targets["b"].conditions(cast.program) == {"hush"}
    assert cast.targets["c"].phase == "pending"
    assert cast.maintained
    with pytest.raises(Review):
        cast.apply(Save("repeat", "b", "success"))


def test_cycles_terminate_and_persistence_depends_on_program():
    p = replace(program(), persists=frozenset(), entails=program().entails | {("mark", "still")})
    cast = scene(p)
    cast.apply(Save("initial", "b", "failure"))
    cast.apply(Save("repeat", "b", "failure"))
    assert cast.targets["b"].conditions(p) == {"mark", "still", "hush"}
    cast.apply(Stop("channel"))
    assert not cast.targets["b"].conditions(p)


def test_missing_override_never_silently_chooses_a_result():
    cast = scene(replace(program(), automatic=frozenset({"initial"})))
    cast.apply(Save("initial", "b", "failure"))
    with pytest.raises(Review):
        cast.apply(Save("repeat", "b", automatic=True, voluntary=True))
    assert cast.targets["b"].phase == "pending"


@pytest.mark.parametrize("event", [Save("repeat", "b", "failure"), Save("initial", "z", "success"),
                                   Save("initial", "b"), Stop("bell", "c"), Stop("other")])
def test_bad_events_do_not_advance(event):
    cast = scene()
    with pytest.raises(Review):
        cast.apply(event)
    assert cast == scene()


def test_wrong_archive_before_read_or_score(tmp_path, monkeypatch):
    import sys
    from types import SimpleNamespace
    from scripts import run_srd_effects as runner

    path = tmp_path / "drift.zip"
    path.write_bytes(b"drift")
    output = tmp_path / "report"
    monkeypatch.setenv("DUNGEON_RESEARCH_ROOT", str(tmp_path))
    monkeypatch.setattr(sys, "argv", ["runner", str(path), str(output)])
    monkeypatch.setattr(sys, "path", sys.path.copy())
    catalog = {"srd-effect-replay": {"evidence_sha256": "0" * 64}}
    gate = SimpleNamespace(ROOT=tmp_path, load=lambda _: catalog)
    monkeypatch.setitem(sys.modules, "Research.preflight", SimpleNamespace(gate=gate))
    with pytest.raises(Review, match="archive"):
        runner.main()
    assert not output.exists()


def test_other_graph_can_compile_without_spell_name_or_case_keys():
    from semantic_lifting.srd_program import Slice

    nodes = {
        "veil": dict(kind="Spell"),
        "entry": dict(trigger="target_selected_for_cast", actor="target",
                      on_failure=["grant_hush_from_cast", "schedule_repeat_at_end_of_targets_next_turn"]),
        "again": dict(trigger="end_of_targets_next_turn", requires="active_pending_target_effect",
                      on_failure="grant_still_for_duration_subject_to_target_early_end",
                      on_success="hush_expires_no_veil_still",
                      success_spell_lifecycle="not_explicitly_specified_by_veil_text"),
        "override": dict(outcome="automatic_success", actor="target", any_of=["protected"]),
        "opt": dict(mechanics=dict(result="failure", roll_required=False)),
        "priority": {},
        "sustain": dict(scope="channel_dependent_effect", on_end="end_effect_requiring_channel"),
        "break": dict(mechanics=dict(end_events=["hush"])),
        "rest": dict(probes=["stay_mark_when_still_ends"]),
        "conditions": dict(mechanics=dict(applies_conditions=["Hush", "Mark"], mark_persists=True)),
        "release": dict(scope="cast_target", any_of=["bell"],
                        effects=["revoke_grants_from_this_target_effect", "cancel_pending_repeat"]),
    }
    edges = [dict(subject=k, predicate="supported_by", object="unit") for k in nodes]
    for owner, rules in [("veil", ["entry", "again", "release", "override"]),
                         ("channel", ["break"]), ("still", ["conditions"])]:
        edges.extend(dict(subject=owner, predicate="has_rule", object=r) for r in rules)
    for src, role, dest in [
        ("veil", "duration_mode", "channel"), ("entry", "failure_condition", "hush"),
        ("again", "failure_condition", "still"), ("rest", "condition", "still"),
        ("rest", "entailed_condition", "hush"), ("rest", "entailed_condition", "mark"),
        ("break", None, "hush"), ("conditions", None, "rest"),
        ("override", "resolves_veil_save_outcome_priority", "priority"),
        ("sustain", "termination_condition", "hush"), ("entry", None, "opt"), ("again", None, "opt"),
    ]:
        edges.append(dict(subject=src, predicate="uses_concept", role=role, object=dest))
    edges.append(dict(subject="sustain", predicate="defines", object="channel"))
    for name, scope in [("entry", "save_outcome"), ("again", "save_outcome"),
                        ("opt", "initial_and_repeat_veil_save_outcome")]:
        edges.append(dict(subject="override", predicate="exception_to", object=name, scope=scope))
    graph = Slice(nodes, edges, {"unit": 1})
    compiled, citations = graph.compile()
    assert compiled == program() and citations.keys() == nodes.keys()
    with pytest.raises(Review, match="uncited"):
        replace(graph, evidence={}).compile()
    with pytest.raises(Review, match="exception scope"):
        replace(graph, edges=[e for e in edges if e.get("scope") != "save_outcome"]).compile()
    nodes["break"]["mechanics"]["end_events"] = ["other"]
    with pytest.raises(Review, match="termination event"):
        graph.compile()
