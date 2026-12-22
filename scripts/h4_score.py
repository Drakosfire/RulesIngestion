"""Offline reviewer. Only loaded after the requested program is compiled."""

import json
import subprocess
from copy import deepcopy
from io import BytesIO
from zipfile import ZipFile

from semantic_lifting.reviewed import canonical, digest, require


def run(out, engine, artifact, batch, label, reject=False):
    program = out / (label + ".program")
    program.write_bytes(canonical(artifact))
    requests = out / (label + ".requests")
    inputs = [
        {k: v for k, v in row.items() if k in artifact["inputs"]} for row in batch
    ]
    requests.write_bytes(
        canonical(
            [{"ruleset_id": artifact["ruleset_id"], "facts": row} for row in inputs]
        )
    )
    cmd = [engine, program, requests]
    result = subprocess.run(cmd, capture_output=True, check=False)
    if reject:
        require(result.returncode and b"InvalidArtifact" in result.stderr, label)
        return
    require(result.returncode == 0, result.stderr.decode())
    require(result.stdout == subprocess.check_output(cmd), "non-determinism")
    (out / (label + ".trace")).write_bytes(result.stdout)
    rows = json.loads(result.stdout)
    for req, res in zip(inputs, rows, strict=True):
        require(
            res["inputs"] == req
            and res["artifact"] == artifact["canonical_sha256"]
            and res["bindings"] == artifact["decision"]["binds"]
            and res["evidence"] == artifact["evidence"],
            "identity",
        )
        for source, proof in zip(
            artifact["decision"]["routes"], res["routes"], strict=True
        ):
            require(
                all(
                    canonical(proof[a]) == canonical(source[b])
                    for a, b in (
                        ("instructions", "steps"),
                        ("fields", "values"),
                        ("edges", "edges"),
                        ("requirements", "checks"),
                        ("proof", "proof"),
                    )
                ),
                "trace",
            )
            for name, *_ in source["steps"]:
                refs = source["checks"]["sources"][name]
                require(
                    refs
                    and all(
                        source["proof"][key]
                        and set(source["proof"][key]) <= res["evidence"]["units"].keys()
                        for key in refs
                    ),
                    "source",
                )
    return rows


def score(raw, graph, out, engine, default, artifact, variants):
    from scripts.h4_replay import facts

    with ZipFile(BytesIO(raw)) as z:
        fixture = json.loads(z.read("rules_graph/srd-mira-gold.json"))["fixture"]
    names = {
        v["name"]: k
        for k, v in graph.nodes.items()
        if v.get("kind") == "Spell" and v.get("name")
    }
    wiz, feat = "wizard_prepare", "initiate_spell"
    source = {"wizard_preparation": wiz, "magic_initiate": feat}

    def normalize(case):
        row = facts(fixture, case)
        for k in ("prepared", "book", "cantrips"):
            row[k] = [names[name] for name in row[k] or []]
        row.update(choice=names.get(row["choice"]), turn_spends=0, instances=1)
        return row

    cases = fixture["cases"]
    batch = {c["id"]: normalize(c) for c in cases}
    base = batch["both_sources"]
    action = artifact["rule_id"]
    controls = bool(variants)

    def choose(grant=feat, **opts):
        return {**base, "action": action, "selected": grant, "choice": action, **opts}

    batch.update(
        wizard=choose(wiz),
        feat=choose(),
        rename=choose(actor="Other"),
        ability=choose(ability="CHA"),
        same=choose(ability="INT"),
        only_slot=choose(free=0),
        only_free=choose(slots=0),
        spent=choose(turn_spends=1),
        empty=choose(slots=0, free=0),
        unknown=choose("other"),
        invalid=choose(ability="STR"),
        scope=choose(level=2),
        score=choose(scores={"INT": 17}),
        immune=choose(
            target_traits={"immune_to_exhaustion": True, "does_not_sleep": False}
        ),
        missing_traits=choose(target_traits={}),
        ineligible=choose(eligible=False),
        gates=choose(casting_gates=False),
        stock=choose(slots=99),
        other=choose(action="other"),
        book=choose(wiz, book=["x"] * 6),
        origin=choose(background="other"),
        duplicate=choose(cantrips=["spell_light"] * 2),
        multiple=choose(instances=2),
        spent_slot=choose(wiz, turn_spends=1),
        class_alone=choose(wiz, choice="other"),
        adjusted=choose(wiz, scores={"INT": 14, "WIS": 13}),
    )
    if not controls:
        batch = {k: v for k, v in batch.items() if k not in {c["id"] for c in cases}}
    else:
        batch.update(bad_preparation=dict(batch["feat_only"], selected=feat))

    def evaluate(a, requests, key):
        run(out, default, a, requests, key + "-default", True)
        return run(out, engine, a, requests, key)

    actual = dict(
        zip(batch, evaluate(artifact, list(batch.values()), "baseline"), strict=True)
    )
    checks = {}
    if controls:
        for case in cases:
            row = actual[case["id"]]
            wanted = case["observed"]["sleep_cast_options"]
            checks[case["id"]] = row["save"] is None and sorted(
                (r["grant"], r["ability"], r["dc"]) for r in row["options"]
            ) == sorted((source[r["source"]], r["ability"], r["dc"]) for r in wanted)
            if case["observed"]["invalid_wizard_choices"]:
                checks[case["id"] + " book"] = (
                    next(r for r in row["routes"] if r["grant"] == wiz)["status"]
                    == "ineligible"
                )
    for key, dc in {
        "wizard": 13,
        "feat": 11,
        "rename": 11,
        "ability": 10,
        "same": 13,
        "only_slot": 11,
        "only_free": 11,
        "spent": 11,
        "class_alone": 13,
        "adjusted": 12,
        **(
            {"bad_preparation": 11}
            if controls
            else {"immune": 11, "missing_traits": 11}
        ),
    }.items():
        f = batch[key]
        checks[key] = actual[key]["save"] == {
            "action": action,
            "actor": f["actor"],
            "target": f["target"],
            "grant": f["selected"],
            "dc": dc,
            "ability": "wisdom" if controls else "constitution",
        }
    checks["distinct"] = len(actual["same"]["options"]) == 2 and all(
        len(actual[k]["options"]) == 1 for k in ("only_free", "class_alone", "spent")
    )
    for status, keys in {
        "exhausted": ["empty", "spent_slot"],
        "unknown_grant": ["unknown"],
        "ineligible": ["invalid", "book", "origin", "duplicate"],
        "unresolved": ["scope", "score", "stock", "other", "multiple"]
        + (["missing_traits"] if controls else []),
        "no_request": ["ineligible", "gates"] + (["immune"] if controls else []),
    }.items():
        for key in keys:
            checks[key] = (
                actual[key]["status"] == status and actual[key]["save"] is None
            )
    for label in ("unreviewed", "corrupt", "rehashed"):
        bad = deepcopy(artifact)
        if label == "unreviewed":
            bad["review"]["disposition"] = "pending"
        else:
            bad["decision"]["routes"][0]["steps"].pop()
        if label != "corrupt":
            del bad["canonical_sha256"]
            bad["canonical_sha256"] = digest(canonical(bad))
        run(out, engine, bad, [choose()], label, True)
        checks[label] = True
    for key, program in variants.items():
        a, b = evaluate(program, [choose(wiz), choose()], key)
        pair = [r["save"]["dc"] if r["save"] else r["status"] for r in (a, b)]
        checks[key] = (
            pair
            == {
                "missing": ["unresolved", 11],
                "cycle": ["unresolved", 11],
                "conflict": [13, "unresolved"],
                "unbound": ["unresolved", "unresolved"],
                "formula": [14, 12],
                "terms": [11, 9],
                "redirect": [11, 11],
                "renamed": [13, 11],
                "tier": ["exhausted", 11],
            }[key]
        )
        if key == "terms":
            checks["different program"] = all(
                r["steps"] != original["steps"]
                for r, original in zip(
                    program["decision"]["routes"],
                    artifact["decision"]["routes"],
                    strict=True,
                )
            )
    report = {
        "checks": checks,
        "engine": digest(engine.read_bytes()),
        "artifact": artifact["canonical_sha256"],
        "trace": digest((out / "baseline.trace").read_bytes()),
    }
    (out / "report.json").write_bytes(canonical(report))
    failed = [k for k, v in checks.items() if not v]
    print("checks", len(checks), "failed", failed, report["trace"])
    require(not failed, "decision regression")
