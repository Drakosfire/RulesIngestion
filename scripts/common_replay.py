"""Run the H5 compatibility surface from common programs, retaining release pins."""

import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
from scripts.common_scan import reference, terms
from semantic_lifting.reviewed import canonical, digest, require


def batch(paths, programs, **request):
    return json.loads(
        subprocess.check_output(
            [paths["probe"], paths["bundle"], digest(canonical(programs))],
            input=canonical(dict(programs=programs, **request)),
        )
    )


def bind(paths, rows, dest):
    complete = {k: r["program"] for k, r in rows.items() if not r["program"]["held"]}
    bindings = batch(paths, complete, bind=True)
    live = reference(paths["bundle"])
    require(set(bindings) == set(live), "binding inventory")
    for k, v in bindings.items():
        actual = terms(live[k])
        require(
            v == actual,
            "binding mismatch "
            + k
            + " "
            + str(
                {
                    f: (v.get(f), actual.get(f))
                    for f in v.keys() | actual.keys()
                    if v.get(f) != actual.get(f)
                }
            ),
        )
    for f in paths["bundle"].glob("*.json"):
        if f.stem not in ("factory", "attacks") and f.stem not in live:
            shutil.copy(f, dest / f.name)
            continue
        artifact = json.loads(f.read_bytes())
        for route in artifact["decision"]["routes"]:
            if f.stem in live:
                step = bindings[f.stem]["damage"]
            else:
                step = dict(bindings[route["id"]])
                if "program" in route["steps"][0]:
                    step["program"] = route["steps"][0]["program"]
            route["steps"] = [step]
        require(
            canonical(artifact) == f.read_bytes().strip(), "release drift " + f.stem
        )
        (dest / f.name).write_bytes(canonical(artifact))
    return bindings


def qualify(paths, out):
    rows = json.loads(paths["programs"].read_bytes())["rows"]
    with tempfile.TemporaryDirectory() as name:
        dest = Path(name) / "attack_bundle"
        dest.mkdir()
        for f in paths["bundle"].parent.glob("*.sha256"):
            shutil.copy(f, dest.parent / f.name)
        bindings = bind(paths, rows, dest)
        buddy = paths["bundle"].parents[3]
        log = out.with_suffix(".requests")
        env = dict(
            os.environ,
            BUDDY_ATTACK_WORKER=str(paths["worker"]),
            PYTHONPATH=os.pathsep.join([str(buddy), os.environ.get("PYTHONPATH", "")]),
        )
        subprocess.run(
            [
                buddy / ".venv/bin/python",
                Path(__file__).with_name("common_worker.py"),
                dest,
                paths["attacks"],
                paths["bundle"],
                log,
            ],
            cwd=buddy,
            env=env,
            check=True,
        )
        calls = json.loads(log.read_bytes())
        require(calls, "no worker data")
        settled = proposals(calls)
        key, trace = lifecycle(paths, rows, dest)
        require(
            set(settled) == bindings.keys() - {key},
            "missing settlement " + str(set(bindings) - set(settled)),
        )
    return dict(
        bindings={k: digest(canonical(v)) for k, v in bindings.items()},
        calls=len(calls),
        settled=settled,
        stages={key: trace},
    ), dict(
        baseline=len(bindings), worker=len(calls), settled=len(settled), lifecycle=14
    )


def proposals(calls):
    from collections import Counter

    settled = Counter()
    for q, r in calls:
        if "settle_damage" in q:
            continue
        if r.get("status") == "proposal":
            if "answers" in q:
                key = q["snapshot"]["review"]["grant"]["action"]
            else:
                key = (q.get("roll_cast") or q["save_quote"])["action"]
        elif r.get("proposal") and r.get("settled") is True:
            if "save_damage" in q:
                key = q["save_damage"]["cast"]["action"]
            else:
                key = q["save_condition"]["cast"]["grant"]["action"]
        else:
            continue
        settled[key] += 1
    return dict(settled)


def lifecycle(paths, rows, dest):
    prior = paths["lifecycle"]
    artifact = json.loads((prior / "base.json").read_bytes())
    key = artifact["rule_id"]
    cycle = artifact["decision"]["lifecycle"]
    branch = rows[key]["program"]["ports"]["save"]
    cycle.update(
        entry=branch["initial"],
        **{k: branch[k] for k in ("stages", "implies", "maintenance", "stops")},
    )
    require(
        canonical(artifact) == (prior / "base.json").read_bytes().strip(),
        "lifecycle drift",
    )
    file = dest.parent / "lifecycle.json"
    file.write_bytes(canonical(artifact))
    observed = json.loads(
        subprocess.check_output([paths["effect"], file, prior / "base.requests"])
    )
    require(
        len(observed) == 14
        and canonical(observed)
        == canonical(json.loads((prior / "base.trace").read_bytes())),
        "lifecycle replay",
    )
    return key, digest(canonical(observed))
