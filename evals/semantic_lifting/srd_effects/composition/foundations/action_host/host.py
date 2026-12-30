"""Observe successful provider calls inside Buddy's frozen backend controls."""

import sys
import json
from pathlib import Path
from collections import defaultdict
from functools import wraps
import pytest
from apps.live_control_server.services import (
    activations,
    standard_program as menu,
    standard_actions,
    immediate,
    interventions,
    funding,
    attack_worker,
)
from application_state.combat_encounters.types import CombatEncounterDraft


class Observe:
    def __init__(self):
        self.cases = defaultdict(lambda: defaultdict(set))
        self.n = 0
        self.calls = 0
        self.case = None

    def mark(self, kind, key):
        if key and self.case:
            self.cases[kind][key].add(self.case)

    def pytest_runtest_setup(self, item):
        self.case = item.nodeid

    def pytest_runtest_logreport(self, report):
        if report.skipped:
            raise ValueError(report.nodeid)
        if report.when == "call" and report.passed:
            self.n += 1

    def install(self):
        ask = attack_worker.ask

        def record(data):
            out = ask(data)
            self.calls += 1
            return out

        attack_worker.ask = record

        def watch(owner, member, log, worker=True):
            run = getattr(owner, member)

            @wraps(run)
            def observe(*args, **kwargs):
                before = self.calls
                out = run(*args, **kwargs)
                if not worker or (self.calls > before and attack_worker.ask is record):
                    log(out, *args, **kwargs)
                return out

            setattr(owner, member, observe)

        def settle(out, saved, x, *args, **kwargs):
            if not isinstance(out, CombatEncounterDraft):
                return
            CombatEncounterDraft.model_validate_json(out.model_dump_json(by_alias=True))
            if hasattr(x, "form"):
                self.mark("forms", x.form)
                self.mark("grants", x.grant)
            else:
                self.mark("grants", x.activate)

        def payment(out, saved, row, x, *args, **kwargs):
            if not isinstance(out, CombatEncounterDraft):
                return
            restored = CombatEncounterDraft.model_validate_json(
                out.model_dump_json(by_alias=True)
            )
            event = restored.funding_history[-1]
            if event.cast != x.cast or not event.choice:
                return
            for source in event.sources:
                self.mark("payment", source)
            for debit in event.receipts:
                if debit.remaining < debit.starting:
                    self.mark("spent", debit.pool)

        watch(standard_actions, "settle", settle)
        watch(activations, "settle", settle)
        watch(funding, "settle", payment)
        watch(
            immediate.Direction,
            "commit",
            lambda out, order, *a, **kw: self.mark("committed", order.key),
            False,
        )
        watch(
            interventions,
            "charge",
            lambda out, t, fact, trace: self.mark("charged", fact["grant"]),
            False,
        )


def main(out):
    menu.program()
    grants = activations.profiles()
    installed = dict(
        activated=sorted(grants),
        offers=sorted(immediate.release()["grants"]),
        interventions=sorted(interventions.profiles()),
        funding=sorted(funding.release()[0]),
        alternatives=menu.alternatives(grants),
    )
    observer = Observe()
    observer.install()
    tests = "standard_actions activated funding immediate_attacks interventions equipment_selection"
    code = pytest.main(
        [
            "-q",
            "--tb=short",
            "-p",
            "no:cacheprovider",
            *["tests/test_" + s + ".py" for s in tests.split()],
        ],
        plugins=[observer],
    )
    if code != 0 or not observer.n:
        raise ValueError("incomplete controls")
    import os

    sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "capabilities"))
    from host_replay import exercise

    observer.case = "capabilities/host_replay.py::exercise"
    exercise(json.loads((Path(os.environ["F"]) / "characters.json").read_bytes()))
    scoped = {
        kind: {k: sorted(ids) for k, ids in rows.items()}
        for kind, rows in observer.cases.items()
    }
    out.write_text(
        json.dumps(
            dict(tests=observer.n, installed=installed, observations=scoped),
            sort_keys=True,
            indent=2,
        )
        + "\n"
    )


if __name__ == "__main__":
    main(Path(sys.argv[1]))
