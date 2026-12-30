"""Measure the installed class route inside Buddy's own Python environment."""

from copy import deepcopy
import json
import sys
from pathlib import Path
from collections import defaultdict
import pytest
from apps.live_control_server.services import combat_cast as c, funding


def check(value):
    if not value:
        raise ValueError("host evidence mismatch")


def read(name):
    return json.loads((c.attack_worker.BUNDLE / (name + ".json")).read_bytes())


def grant_probe(action, g):
    # Test permission in isolation, with no assertion of preparation or payment.
    origin = "species" in g
    caster = g.get("caster", "wizard")
    rank = g.get("rank", 20)
    facts = dict(
        action=action,
        caster=caster,
        classes={caster: rank},
        level=rank,
        source=g["source"],
        ability=(g["abilities"][0] if origin else g["ability"])[:3].lower(),
    )
    if origin:
        facts["origin"] = dict(
            species=g["species"],
            scores={a[:3].lower(): 14 for a in g["abilities"]},
            proficiency=6,
            attack=8,
            selected=g["abilities"][0],
            sibling_actions=[],
        )

    def ask(row):
        return c.attack_worker.ask({"permission": row})

    good = ask(facts)
    wrong = ask(dict(facts, source="__unasserted__"))
    check(wrong["status"] == "hold")
    if good["status"] == "qualified":
        expect = dict(g, ability=g["abilities"][0], caster=caster) if origin else g
        check(good["grant"] == expect and good["class_level"] == rank)
    else:
        check(good["status"] == "hold")
    return good.get("reason", good["status"])


def inventory():
    shared = c._attack_catalog()["rows"] + c.save_cast.catalog()
    extra = read("permissions")["actions"]
    added = read("binding")["classes"]
    keys = {r["action"] for r in shared}
    check(len(keys) == len(shared) and (extra.keys() | added.keys()) <= keys)
    offers = {}
    labels = set()
    for row in shared:
        key = row["action"]
        check(row["references"])
        for ref in row["references"]:
            pair = (row["name"], ref)
            check(pair not in labels)
            labels.add(pair)
        verdicts = []
        for source, grants in [
            ("embedded", row["grants"]),
            ("permissions", extra.get(key, [])),
            ("supplement", added.get(key, [])),
        ]:
            for g in grants:
                verdicts.append([source, g["source"], grant_probe(key, g)])
        check(verdicts)
        offers[key] = dict(name=row["name"], checks=verdicts)
    return dict(
        offers=offers,
        funding=sorted({v["action"] for v in funding.release()[1]["choices"].values()}),
    )


class Witnesses:
    """Record only completed handler calls in passing tests, with real worker IO."""

    def __init__(self):
        self.proofs = defaultdict(set)
        self.sources = defaultdict(set)
        self.proposals = defaultdict(set)
        self.passed = 0
        self.calls = 0
        self.current = None

    def pytest_runtest_setup(self, item):
        self.current = item.nodeid

    def pytest_runtest_logreport(self, report):
        check(not report.skipped)
        if report.when == "call" and report.passed:
            self.passed += 1

    def install(self):
        original_ask = c.attack_worker.ask
        original_bind = c.bind
        self.cases = {}
        bindings = {}

        def bind(pair, sheet, attempt):
            bound = original_bind(pair, sheet, attempt)
            bindings[id(bound)] = (bound, pair, sheet)
            return bound

        evaluate = c.evaluate
        handle = c.handle
        pending = {}

        def ask(payload):
            result = original_ask(payload)
            self.calls += 1
            return result

        def observe(saved, attempt, binding):
            before = self.calls
            real = c.attack_worker.ask is ask
            result = evaluate(saved, attempt, binding)
            if real and self.calls > before and result.get("status") == "proposal":
                key = binding[0]["action"]
                self.proposals[key].add(self.current)
                if (
                    not attempt.commit
                    and key not in self.cases
                    and any(
                        event.get("hit") or event.get("life", {}).get("hp", 40) < 40
                        for event in result.get("events", [])
                    )
                    and id(binding) in bindings
                    and "slots" not in binding[0]
                ):
                    _, pair, sheet = bindings[id(binding)]
                    self.cases[key] = deepcopy(
                        (saved, attempt, pair, sheet, self.current)
                    )
                if attempt.commit and attempt.ready is None and id(binding) in bindings:
                    pending[id(attempt)] = (
                        key,
                        binding[1],
                        result["receipt"],
                        result["artifact"],
                    )
            return result

        def save(scope, owner, encounter_id, attempt, authorize, binding_version=None):
            pending.pop(id(attempt), None)
            reply = handle(
                scope, owner, encounter_id, attempt, authorize, binding_version
            )
            proof = pending.pop(id(attempt), None)
            if proof and reply["status"] == "saved":
                key, source, receipt, artifact = proof
                record = c.CombatEncounterRecord.model_validate_json(
                    json.dumps(reply["record"])
                )
                last = record.draft.last_cast
                check(
                    last
                    and not last.undone
                    and str(last.cast) == str(attempt.cast)
                    and last.revision == record.revision == attempt.revision + 1
                    and last.request == c.digest(attempt.model_dump(mode="json"))
                    and last.receipt == receipt
                    and last.artifact == artifact
                )
                self.proofs[key].add(self.current)
                self.sources[key].add(source)
            return reply

        c.bind = bind
        c.attack_worker.ask = ask
        c.evaluate = observe
        c.handle = save

    def replay(self):
        from tests.test_paid_attack import transaction, wizard

        # Use only the published pin from the ordinary transaction fixture.
        pin = wizard()[0].draft.entities[0].player_sheet
        for key in sorted(self.proposals.keys() - self.proofs.keys()):
            saved, attempt, pair, sheet, case = self.cases[key]
            self.current = "replay/" + case
            actors = [e for e in saved.draft.entities if e.id == attempt.actor]
            check(len(actors) == 1 and not actors[0].player_sheet)
            actors[0].player_sheet = pin
            saved.draft.active_turn_entity_id = attempt.actor
            saved = c.CombatEncounterRecord.model_validate_json(
                saved.model_dump_json(by_alias=True)
            )
            attempt.commit = True
            values = [a["value"] for a in attempt.answers]
            attempt.answers = []
            with pytest.MonkeyPatch.context() as patch:
                current, run, _ = transaction(patch, saved, attempt, pair, sheet)
                for value in values:
                    reply = run()
                    check(reply["status"] == "ask")
                    attempt.answers.append(dict(request=reply["request"], value=value))
                reply = run()
                check(
                    reply["status"] == "saved"
                    and current[0].revision == saved.revision + 1
                    and self.current in self.proofs[key]
                )
                check(run() == reply and current[0].revision == saved.revision + 1)


def main(path):
    result = inventory()
    witness = Witnesses()
    witness.install()
    files = "live_attack paid_attack cast_permissions graph_cast roll_cast recipient_cast derived_ac combat_illumination standard_actions funding"
    code = pytest.main(
        [
            "-q",
            "--tb=short",
            "-p",
            "no:cacheprovider",
            *["tests/test_" + s + ".py" for s in files.split()],
        ],
        plugins=[witness],
    )
    check(code == 0 and witness.passed and witness.proofs)
    witness.replay()
    result.update(
        tests=witness.passed,
        proposals={k: len(v) for k, v in witness.proposals.items()},
        sources={k: sorted(v) for k, v in witness.sources.items()},
        commits={k: sorted(v) for k, v in witness.proofs.items()},
    )
    path.write_text(json.dumps(result, sort_keys=True, indent=2) + "\n")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
