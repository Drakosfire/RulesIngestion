from dataclasses import replace
import pytest

from semantic_lifting.clauses import Claim
from semantic_lifting.composition import Effect, Graph, Scene, Review, failed_save
from semantic_lifting.scenarios import scenarios


def demo():
    edges = [
        ("Mist", "requires", "Focus", "creator"),
        ("Ward", "requires", "Focus", "creator"),
        ("Mist", "failed-save", "Numb", "target"),
        ("Numb", "breaks", "Focus", "holder"),
        ("Focus", "loss-ends", "maintained effect", "creator"),
        ("condition", "instances", "separate", "holder"),
        ("condition", "duration", "imposing effect", "holder"),
    ]
    return Graph(tuple(Claim(i, *row, "", str(i), (0, 1)) for i, row in enumerate(edges)))


def test_anonymous_composition():
    outcomes = scenarios(demo(), "Mist", "Ward")
    assert len(outcomes) == 7 and all(outcomes.values()), outcomes


def test_conflict_missing_holder_and_replay():
    graph = demo()
    scene = Scene((Effect("a", "Mist", "x"),), pending=frozenset({("a", "x")}))
    for changed in (graph.claims + (replace(graph.claims[3], value="Other"),),
                    tuple(replace(c, role="creator") if c.relation == "breaks" else c
                          for c in graph.claims)):
        with pytest.raises(Review):
            failed_save(Graph(changed), scene, "a", "x")
    ended = failed_save(graph, scene, "a", "x")
    with pytest.raises(Review):
        failed_save(graph, ended, "a", "x")
    assert scene.pending and not scene.ended


@pytest.mark.parametrize("relation", ["requires", "failed-save", "breaks", "loss-ends", "duration"])
def test_removing_a_needed_link_refers_without_side_effects(relation):
    incomplete = Graph(tuple(c for c in demo().claims if c.relation != relation))
    scene = Scene((Effect("a", "Mist", "x"),), pending=frozenset({("a", "x")}), spent=1)
    with pytest.raises(Review):
        failed_save(incomplete, scene, "a", "x")
    assert scene.spent == 1 and scene.effects and not scene.instances


def test_two_actors_same_effect_name_and_unrelated_pending_save():
    a, b = Effect("a", "Mist", "one"), Effect("b", "Mist", "two")
    scene = Scene((a, b), pending=frozenset({("a", "one"), ("b", "one")}))
    after = failed_save(demo(), scene, "a", "one")
    assert after.effects == (b,) and after.pending == {("b", "one")}
    assert after.review == after.instances and len(after.review) == 1


def test_unverified_input_never_reads_pages(monkeypatch, tmp_path):
    import sys
    from scripts import run_sleep_composition as runner
    from types import SimpleNamespace

    # Only the owning shared gate can authorize the construction callback.
    def reject(family, manifest, control, actual, frozen, *, check, construct):
        assert family == "sleep-composition" and frozen["book"] != frozen["case"]
        assert not check and callable(construct)
        raise ValueError("Rejected input")

    fake = tmp_path / "other"
    fake.write_bytes(b"not a book")
    monkeypatch.setenv("LOCAL_PHB", str(fake))
    monkeypatch.setenv("DUNGEON_RESEARCH_ROOT", str(tmp_path))
    monkeypatch.setattr(sys, "argv", ["runner", str(tmp_path / "report")])
    monkeypatch.setattr(sys, "path", sys.path.copy())
    monkeypatch.setitem(sys.modules, "Research.preflight",
                        SimpleNamespace(gate=SimpleNamespace(experiment=reject)))
    monkeypatch.setattr(runner, "read_entries", lambda *_: pytest.fail("unverified book"))
    with pytest.raises(ValueError, match="Rejected input"):
        runner.main()
    assert not (tmp_path / "report").exists()
