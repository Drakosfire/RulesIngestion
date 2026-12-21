"""Single-edition, same-tick simulation of admitted development observations."""
from dataclasses import dataclass, replace
from typing import Literal

from semantic_lifting.clauses import Claim


class Review(ValueError):
    """Do not guess an absent or ambiguous relationship."""


@dataclass(frozen=True)
class Graph:
    claims: tuple[Claim, ...]

    def follow(self, subject, relation, role):
        matches = {(c.value, c.qualifier) for c in self.claims
                   if (c.subject, c.relation, c.role) == (subject, relation, role)}
        if len(matches) != 1:
            raise Review(f"Check {subject} / {relation}")
        return next(iter(matches))


@dataclass(frozen=True)
class Effect:
    id: str
    kind: str
    creator: str


@dataclass(frozen=True)
class Instance:
    owner: str
    holder: str
    condition: str


@dataclass(frozen=True)
class Scene:
    effects: tuple[Effect, ...]
    instances: frozenset[Instance] = frozenset()
    pending: frozenset[tuple[str, str]] = frozenset()
    spent: int = 0
    ended: tuple[str, ...] = ()
    review: frozenset[Instance] = frozenset()

    def __post_init__(self):
        ids = {e.id for e in self.effects}
        if len(ids) != len(self.effects) or ids.intersection(self.ended):
            raise ValueError("Effect IDs must be unique throughout the tick")
        if any(owner not in ids for owner, _ in self.pending):
            raise ValueError("Orphaned save")

    def remove(self, instance):
        return replace(self, instances=self.instances - {instance}, review=self.review - {instance})


Policy = Literal["review", "linked", "deadline"]


def apply_condition(graph: Graph, scene: Scene, instance: Instance, *, policy: Policy = "review"):
    """Addition triggers loss once. Expiry is not its inverse."""
    if policy not in ("review", "linked", "deadline"):
        raise Review("Unknown lifetime policy")
    focus, _ = graph.follow(instance.condition, "breaks", "holder")
    graph.follow(focus, "loss-ends", "creator")
    if any((i.holder, i.condition) == (instance.holder, instance.condition)
           and i.owner != instance.owner for i in scene.instances):
        _, exception = graph.follow("condition", "instances", "holder")
        if exception == f"{instance.condition} exception":
            raise Review("Check stacking exception")
    active = scene.instances | {instance}
    ended = tuple(e.id for e in scene.effects if e.creator == instance.holder
                  and graph.follow(e.kind, "requires", "creator")[0] == focus)
    dependents = frozenset(i for i in active if i.owner in ended)
    if dependents:
        graph.follow("condition", "duration", "holder")
    # A condition's own deadline does not prove early removal. The caller
    # can explore either ruling. Neither becomes a new graph assertion.
    return replace(scene, effects=tuple(e for e in scene.effects if e.id not in ended),
                   ended=scene.ended + ended,
                   pending=frozenset(p for p in scene.pending if p[0] not in ended),
                   instances=active - dependents if policy == "linked" else active,
                   review=scene.review | dependents if policy == "review" else scene.review)


def failed_save(graph: Graph, scene: Scene, owner: str, target: str, *, policy: Policy = "review"):
    """Eligibility and the initial failure are externally adjudicated inputs."""
    if (owner, target) not in scene.pending:
        raise Review("No outstanding save for this target")
    effect = next(e for e in scene.effects if e.id == owner)
    condition, _ = graph.follow(effect.kind, "failed-save", "target")
    resolved = replace(scene, pending=scene.pending - {(owner, target)})
    return apply_condition(graph, resolved, Instance(owner, target, condition), policy=policy)
