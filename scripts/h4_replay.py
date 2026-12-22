"""Private H4 development replay. All decision logic runs in the Rust consumer."""

from copy import deepcopy
from tempfile import TemporaryDirectory
from pathlib import Path
import json
import subprocess
from scripts import run_srd_effects, sl10
from semantic_lifting.reviewed import build, canonical, digest, require


def controls(state):
    """Deliberately modified copies. Never publish them as a reviewed SRD."""
    for key in ("missing", "conflict", "unbound", "formula", "renamed", "no_save"):
        g, p = deepcopy(state["graph"]), deepcopy(state["profile"])
        if key == "missing":
            del g.nodes["wizard_ability"]["ability"]
        if key == "conflict":
            p_edge = next(
                e
                for e in g.edges
                if e["subject"] == "initiate_spell" and e.get("role") == "option_pool"
            )
            g.edges.append(dict(p_edge, object="conflicting_pool"))
        if key == "unbound":
            g.edges = [
                e
                for e in g.edges
                if not (
                    e["subject"] == "initial_save" and e.get("role") == "save_ability"
                )
            ]
        if key == "formula":
            g.nodes["spell_save_dc"]["mechanics"]["base"] += 1
        if key in ("renamed", "no_save"):
            # Change display and list labels together, preserving stable identity.
            row = next(
                row
                for row in g.nodes["wizard_list"]["rows"]
                if row[0] == g.nodes["sleep"]["name"]
            )
            row[0] = g.nodes["sleep"]["name"] = "Nightfall"
        if key == "no_save":
            step = next(s for s in p["shared"]["steps"] if s[0] == "check_needed")
            step[:] = ["check_needed", "copy", False]
        p["review"] = dict(p["review"], scope="synthetic regression only", control=key)
        revision = digest(canonical([p, g.nodes, g.edges]))
        yield key, build(g, p, revision, state["artifact"]["evidence"]["pdf"])


def facts(sheet, case):
    feat = case["feat_choices"] or {}
    scores = {
        k: v + sheet["adjustments"].get(k, 0)
        for k, v in zip(
            ("STR", "DEX", "CON", "INT", "WIS", "CHA"),
            sheet["base_scores"],
            strict=True,
        )
    }
    return {
        "actor": "Mira",
        "target": "recipient",
        "action": "sleep",
        "selected": None,
        "level": sheet["level"],
        "class_level": sheet["level"],
        "class": sheet["class"],
        "background": sheet["background"],
        "scores": scores,
        "book": case["spellbook"],
        "prepared": case["wizard_preparation"],
        "cantrips": feat.get("cantrips"),
        "choice": feat.get("spell"),
        "ability": feat.get("ability"),
        "slots": 1,
        "free": 1,
        "target_traits": {"does_not_sleep": False, "immune_to_exhaustion": False},
        "eligible": True,
        "casting_gates": True,
    }


def replay(state, z, out, binary, control_binary):
    require(__debug__, "Reference probes require assertions")
    with TemporaryDirectory(dir=out) as scratch:
        original = sl10.mira(z, Path(scratch))
    worker = {}
    run_srd_effects.construct(z, worker)
    cases = json.loads(z.read("rules_graph/" + run_srd_effects.MEMBERS["cases"]))
    if isinstance(cases, dict):
        cases = cases["cases"]
    reference = run_srd_effects.score(worker, cases)
    require(
        all(r["match"] and r["renamed"] for r in reference.values()), "Sleep reference"
    )
    print("references", len(reference), {k: len(v) for k, v in original.items()})
    fixture = json.loads(z.read("rules_graph/srd-mira-gold.json"))["fixture"]
    rows = fixture["cases"]
    require(len(rows) == 4, "Mira inventory")
    artifact = state["artifact"]

    def run(label, program, trial, engine, reject=False):
        path = out / (label + ".artifact")
        path.write_bytes(canonical(program))
        requests = out / (label + ".requests")
        requests.write_bytes(
            canonical([dict(ruleset_id=artifact["ruleset_id"], facts=f) for f in trial])
        )
        cmd = [engine, path, requests]
        response = subprocess.run(cmd, capture_output=True)
        if reject:
            require(
                response.returncode and b"InvalidArtifact" in response.stderr, label
            )
            return
        require(response.returncode == 0, response.stderr.decode())
        require(subprocess.check_output(cmd) == response.stdout, "replay " + label)
        (out / (label + ".trace")).write_bytes(response.stdout)
        return json.loads(response.stdout)

    wiz, feat = "wizard_preparation", "magic_initiate"
    base = next(facts(fixture, c) for c in rows if c["id"] == "both_sources")

    def select(grant=feat, **kwargs):
        return {**base, "selected": grant, **kwargs}

    batch = [facts(fixture, c) for c in rows]
    extra = {
        "class": select(wiz),
        "feat": select(),
        "feat_with_bad_preparation": dict(
            next(facts(fixture, c) for c in rows if c["id"] == "feat_only"),
            selected=feat,
        ),
        "class_only": select(wiz, choice="Other"),
        "ability_change": select(ability="CHA"),
        "same": select(ability="INT"),
        "actor": select(actor="Other"),
        "exhausted": select(slots=0, free=0),
        "only_free": select(slots=0),
        "only_slot": select(free=0),
        "unknown": select("other"),
        "bad_choice": select(ability="STR"),
        "wrong_scope": select(level=2),
        "ambiguous": select(scores={"INT": 17}),
        "immune": select(
            target_traits=dict(base["target_traits"], immune_to_exhaustion=True)
        ),
        "unknown_target": select(target_traits={}),
        "ineligible": select(eligible=False),
        "gates": select(casting_gates=False),
        "impossible_stock": select(slots=99),
        "other_action": select(action="unbound"),
        "bad_book": select(wiz, book=["x"] * 6),
        "bad_origin": select(background="other"),
        "duplicate": select(cantrips=["Light", "Light"]),
    }
    answers = run("baseline", artifact, batch + list(extra.values()), binary)
    checks = {}
    for case, r in zip(rows, answers[:4], strict=True):
        expect = case["observed"]
        observed = [
            dict(spell="Sleep", source=o["grant"], ability=o["ability"], dc=o["dc"])
            for o in r["options"]
        ]
        checks[case["id"]] = (
            observed == expect["sleep_cast_options"] and r["save"] is None
        )
        if expect["invalid_wizard_choices"]:
            checks[case["id"] + " book"] = (
                r["routes"][0]["status"] == "ineligible"
                and r["routes"][0]["trace"]["preparation_ok"] is False
            )
    actual = dict(zip(extra, answers[4:], strict=True))
    for k, dc in (
        ("class", 13),
        ("feat", 11),
        ("feat_with_bad_preparation", 11),
        ("class_only", 13),
        ("ability_change", 10),
        ("same", 13),
        ("actor", 11),
        ("only_free", 11),
        ("only_slot", 11),
    ):
        f = extra[k]
        checks[k] = actual[k]["save"] == dict(
            actor=f["actor"],
            target=f["target"],
            action=f["action"],
            grant=f["selected"],
            ability="wisdom",
            dc=dc,
        )
    checks["distinct"] = (
        len(actual["same"]["options"]) == 2 and len(actual["only_free"]["options"]) == 1
    )
    for status, names in dict(
        exhausted=["exhausted"],
        unknown_grant=["unknown"],
        ineligible=["bad_choice", "bad_book", "bad_origin", "duplicate"],
        unresolved=[
            "wrong_scope",
            "ambiguous",
            "unknown_target",
            "impossible_stock",
            "other_action",
        ],
        no_request=["immune", "ineligible", "gates"],
    ).items():
        for k in names:
            checks[k] = actual[k]["status"] == status and actual[k]["save"] is None
    for name in ("unreviewed", "corrupt", "rehashed"):
        bad = deepcopy(artifact)
        if name == "unreviewed":
            bad["review"]["disposition"] = "pending"
        else:
            bad["decision"]["routes"][0]["values"]["spell_save_dc.mechanics.base"] += 5
        if name != "corrupt":
            del bad["canonical_sha256"]
            bad["canonical_sha256"] = digest(canonical(bad))
        run(name, bad, [base], binary, True)
        checks[name] = True
    checks["trace"] = all(
        r["artifact"] == artifact["canonical_sha256"]
        and r["inputs"] == data
        and r["bindings"] == artifact["decision"]["binds"]
        and all(
            proof["instructions"] == source["steps"]
            and proof["fields"] == source["values"]
            and proof["edges"] == source["edges"]
            and proof["proof"] == source["proof"]
            and proof["requirements"] == source["checks"]
            and all(
                set(ids) <= r["evidence"]["units"].keys()
                for ids in proof["proof"].values()
            )
            for proof, source in zip(
                r["routes"], artifact["decision"]["routes"], strict=True
            )
        )
        for data, r in zip(batch + list(extra.values()), answers, strict=True)
    )
    checks["class alone"] = len(actual["class_only"]["options"]) == 1
    if control_binary:
        checks["identical evaluator"] = (
            run("same_engine", artifact, batch + list(extra.values()), control_binary)
            == answers
        )
        for key, variant in controls(state):
            variants = [select(wiz), select()]
            if key in ("renamed", "no_save"):
                variants = json.loads(
                    json.dumps(variants)
                    .replace('"Sleep"', '"Nightfall"')
                    .replace('"Mira"', '"Other"')
                )
            run("untrusted-" + key, variant, variants, binary, True)
            a, b = run(key, variant, variants, control_binary)
            if key == "missing":
                ok = a["status"] == "unresolved" and b["save"] == actual["feat"]["save"]
            elif key == "conflict":
                ok = (
                    b["status"] == "unresolved" and a["save"] == actual["class"]["save"]
                )
            elif key == "unbound":
                ok = a["status"] == b["status"] == "unresolved" and not a["options"]
            elif key == "no_save":
                ok = (
                    a["status"] == b["status"] == "no_request"
                    and not a["save"]
                    and not b["save"]
                )
            else:
                ok = [x["save"]["dc"] for x in (a, b)] == (
                    [14, 12] if key == "formula" else [13, 11]
                )
            checks[key] = ok
    summary = dict(
        checks=checks,
        artifact=artifact["canonical_sha256"],
        trace=digest((out / "baseline.trace").read_bytes()),
        engine=digest(binary.read_bytes()),
        controls=digest(control_binary.read_bytes()) if control_binary else None,
    )
    (out / "report.json").write_bytes(canonical(summary))
    failures = [name for name, ok in checks.items() if not ok]
    print("checks", len(checks), "failures", failures, "trace", summary["trace"])
    require(not failures, "see private traces")
