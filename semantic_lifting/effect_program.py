"""Offline, single maintained cast. All target facts and clock events are supplied."""
from dataclasses import dataclass, field, replace
from typing import Literal

from semantic_lifting.composition import Review


@dataclass(frozen=True)
class Program:
    first: str
    repeat: str
    entails: frozenset[tuple[str, str]]
    persists: frozenset[str]
    breaks: frozenset[str]
    stops: frozenset[str]
    automatic: frozenset[str]
    voluntary_result: str
    maintenance: str

    def closure(self, grants):
        result = set(grants)
        todo = list(result)
        while todo:
            current = todo.pop()
            for cause, consequence in self.entails:
                if cause == current and consequence not in result:
                    result.add(consequence)
                    todo.append(consequence)
        return frozenset(result)


@dataclass(frozen=True)
class Target:
    phase: str = "not_resolved"
    external: frozenset[str] = frozenset()
    granted: frozenset[str] = frozenset()

    def conditions(self, program):
        return program.closure(self.external | self.granted)

    def release(self, program, phase):
        retained = program.closure(self.granted) & program.persists
        return Target(phase, self.external | retained)


@dataclass(frozen=True)
class Save:
    stage: Literal["initial", "repeat"]
    target: str
    result: str | None = None
    automatic: bool = False
    voluntary: bool = False


@dataclass(frozen=True)
class Stop:
    cause: str
    target: str | None = None


@dataclass
class Cast:
    program: Program
    owner: str
    targets: dict[str, Target]
    maintained: bool = True
    trace: list[tuple[str, str]] = field(default_factory=list)

    def end(self):
        self.maintained = False
        for key, state in self.targets.items():
            if state.granted or state.phase == "unspecified":
                self.targets[key] = state.release(self.program, "ended")
        self.trace.append(("maintenance ended", self.owner))

    def apply(self, event: Save | Stop):
        if not self.maintained:
            raise Review("Inactive cast")
        p = self.program
        if isinstance(event, Stop) and event.cause == p.maintenance and event.target is None:
            self.end()
            return
        if event.target not in self.targets:
            raise Review("Unknown target")
        state = self.targets[event.target]
        if isinstance(event, Stop):
            if event.cause not in p.stops or not state.granted:
                raise Review("No matching active target grant")
            self.targets[event.target] = state.release(p, "ended")
            self.trace.append(("target ended", event.target))
            return
        if {"initial": "not_resolved", "repeat": "pending"}.get(event.stage) != state.phase:
            raise Review("Save is not due")
        if event.automatic:
            if event.stage not in p.automatic:
                raise Review("No applicable exception")
            outcome = "success"
        else:
            outcome = p.voluntary_result if event.voluntary else event.result
        if outcome not in ("success", "failure"):
            raise Review("Missing or invalid save decision")
        initial = event.stage == "initial"
        if not initial:
            state = state.release(p, "unspecified")
        if outcome == "success":
            phase = ("automatic_success" if event.automatic else "initial_success") if initial else "unspecified"
            state = replace(state, phase=phase)
        else:
            grant = p.first if initial else p.repeat
            state = replace(state, phase="pending" if initial else "sustained",
                            granted=frozenset({grant}))
        self.targets[event.target] = state
        self.trace.append((state.phase, event.target))
        # A condition acts on its holder. Releasing a grant never restores maintenance.
        holder = self.targets.get(self.owner)
        if holder and holder.conditions(p) & p.breaks:
            self.end()
