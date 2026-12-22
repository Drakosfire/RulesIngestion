"""Score the same constructed projections. Expected decisions stay outside the engine."""

import json
import os
import subprocess
from copy import deepcopy
from pathlib import Path

from semantic_lifting.reviewed import canonical, digest, require


def replay(out, cases):
    binary = Path(os.environ["CARGO_TARGET_DIR"]) / "release/applicability"
    path = out / "trial.json"
    records = []
    rejected = 0

    def trial(snapshot, targets=("a", "b", "c"), saved=()):
        return {
            "snapshot": snapshot,
            "expected": digest(canonical(snapshot)),
            "caster": "caster",
            "scopes": {t: "character" for t in targets},
            "ledger": [],
            "cast": {
                "id": "cast",
                "ruleset": "srd-5.2.1",
                "action": "spell_acid_splash",
                "level": {"character": 5},
                "targets": list(targets),
                "saves": [
                    {"target": t, "success": t in saved} for t in reversed(targets)
                ],
                "faces": [5, 6],
            },
        }

    def call(batch, error=None, program="spell_acid_splash"):
        nonlocal rejected
        path.write_bytes(canonical(batch))
        p = subprocess.run(
            [binary, out, out / (program + ".json"), path],
            capture_output=True,
            check=False,
        )
        if error:
            require(
                p.returncode == 1 and error.encode() in p.stderr and not p.stdout,
                str(p),
            )
            rejected += 1
            return None
        require(p.returncode == 0, p.stderr.decode())
        result = json.loads(p.stdout)
        require(result["snapshot"] == batch["expected"], "wrong snapshot")
        require(
            (result["proposal"] is None) == bool(result["report"]["missing"]),
            "partial proposal",
        )
        records.append(result)
        return result

    def targets(result):
        return result["proposal"]["allocation"]["targets"]

    for key, amount in (("base", 5), ("dual", 5), ("other", 11), ("ended", 11)):
        result = call(trial(cases[key]))
        hits = targets(result)
        require([hits[k]["taken"] for k in "abc"] == [11, amount, 0], str((key, hits)))
        require(
            len(hits["b"]["matched"]) == {"base": 1, "dual": 2}.get(key, 0),
            "grant count",
        )
        require(
            hits["c"]["reason"] == "immune"
            and hits["c"]["before"]["defenses"][0]["source"].find("sha256:") >= 0,
            "statblock provenance",
        )
        if key == "base":
            require(result == call(trial(cases[key])), "unstable retry")
            require(
                any(
                    d["actor"] == "a"
                    and d["source"] == "ward"
                    and d["decision"] == "excluded"
                    and d["reason"] == "actor"
                    for d in result["report"]["decisions"]
                ),
                "target exclusion",
            )
        if key == "other":
            require(
                any(
                    d["actor"] == "b" and d["reason"] == "damage_type"
                    for d in result["report"]["decisions"]
                ),
                "type exclusion",
            )

    for key, expected in [
        ("unknown", "defense_coverage"),
        ("unbound", "action"),
        ("choice", "choice"),
        ("unsupported", "eligible_choice"),
        ("qualifier", "qualifiers"),
        ("bypass", "bypasses"),
        ("unread", "feature"),
    ]:
        value = call(trial(cases[key]))
        require(
            [item["fact"] for item in value["report"]["missing"]] == [expected],
            str((key, value["report"]["missing"])),
        )
        require(not value["report"]["maintenance"], "partial")
    require(
        targets(call(trial(cases["unknown"], saved=["a"])))["a"]["reason"]
        == "save_prevented",
        "successful save",
    )
    require(
        targets(call(trial(cases["choice"], targets=["a"])))["a"]["taken"] == 11,
        "unrelated choice",
    )

    for key, kind in [
        ("protected", "protected"),
        ("ordinary", "check"),
        ("foreign", "check"),
        ("different", "check"),
        ("down", "end"),
        ("lethal", "end"),
    ]:
        value = call(trial(cases[key]))
        status = value["report"]["maintenance"]["maintained"]
        require(status["kind"] == kind, str((key, status)))
        require(targets(value)["a"]["taken"] == 11, "exception must not prevent damage")
        if kind == "check":
            require(
                status["ability"] == "constitution" and status["dc"] == 10,
                "ordinary save",
            )
        if kind == "end":
            cause = "dies" if key == "lethal" else "incapacitated"
            require(
                status["cause"] == cause
                and value["proposal"]["life"]["a"]["dead"] == (cause == "dies"),
                "terminal precedence",
            )
            require(
                any(
                    d["actor"] == "a" and d["reason"] == "cause"
                    for d in value["report"]["decisions"]
                ),
                "exception scope",
            )
    require(
        call(trial(cases["protected"], saved=["a"]))["report"]["maintenance"][
            "maintained"
        ]["kind"]
        == "unchanged",
        "no damage",
    )
    for field, replacement in [
        ("ledger", ["cast"]),
        ("caster", "absent"),
        ("expected", "stale"),
        ("scopes", {}),
    ]:
        batch = trial(cases["base"])
        batch[field] = replacement
        call(batch, "InvalidRequest")
    switched = call(trial(cases["base"], targets=("c", "b", "a")))
    require(
        [targets(switched)[k]["taken"] for k in "abc"] == [11, 5, 0], "target order"
    )
    stale = deepcopy(trial(cases["protected"]))
    stale["snapshot"]["revision"] += 1
    call(stale, "InvalidRequest")
    call(trial(cases["base"]), "InvalidArtifact", "spell_circle_of_death")
    art = json.loads((out / "selectors.json").read_bytes())
    del art["canonical_sha256"]
    art["decision"]["routes"][0]["steps"][0]["selectors"].pop()
    art["canonical_sha256"] = digest(canonical(art))
    original = (out / "selectors.json").read_bytes()
    try:
        (out / "selectors.json").write_bytes(canonical(art))
        call(trial(cases["base"]), "InvalidArtifact")
    finally:
        (out / "selectors.json").write_bytes(original)
    print(
        "records",
        len(records),
        digest(canonical(records)),
        "rejections",
        rejected,
        "binary",
        digest(binary.read_bytes()),
    )
