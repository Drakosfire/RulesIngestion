"""Behavior probes. No source names or claim construction in this module."""
from dataclasses import replace

from semantic_lifting.composition import Effect, Graph, Instance, Review, Scene, apply_condition, failed_save


def scenarios(graph: Graph, spell: str, summon: str):
    caster = Effect("a", spell, "one")
    companion = Effect("b", summon, "two")
    source = Scene((caster,), pending=frozenset({("a", "one"), ("a", "two")}), spent=1)
    other = failed_save(graph, source, "a", "two")
    self_first = failed_save(graph, source, "a", "one")
    last = failed_save(graph, other, "a", "one")
    linked = failed_save(graph, other, "a", "one", policy="linked")
    deadline = failed_save(graph, other, "a", "one", policy="deadline")
    both = replace(source, effects=(caster, companion))
    interrupted = failed_save(graph, both, "a", "two")
    condition, _ = graph.follow(spell, "failed-save", "target")
    independent = Instance("external", "two", condition)
    direct = apply_condition(graph, Scene((companion,)), independent)
    overlap = apply_condition(graph, other, independent)
    cleaned = failed_save(graph, overlap, "a", "one", policy="linked")
    removed = direct.remove(independent)
    incomplete = Graph(tuple(c for c in graph.claims if c.relation != "breaks"))
    try:
        failed_save(incomplete, source, "a", "one")
        referred = False
    except Review:
        referred = True
    return {
        "self": self_first.ended == last.ended == ("a",) and not self_first.pending
                and not last.pending and last.spent == 1 and not linked.instances
                and len(deadline.instances) == 2 and not deadline.effects,
        "other": other.effects == (caster,) and other.pending == {("a", "one")}
                 and other.instances == {Instance("a", "two", condition)},
        "other-focus": interrupted.effects == (caster,) and interrupted.ended == ("b",)
                       and interrupted.instances == other.instances,
        "summon": direct.ended == ("b",) and direct.instances == {independent},
        "overlap": cleaned.instances == {independent} and not cleaned.effects,
        "remove": not removed.effects and not removed.instances and removed.ended == ("b",),
        "unresolved": referred and last.review == last.instances and len(last.review) == 2
                      and not linked.review and not deadline.review,
    }
