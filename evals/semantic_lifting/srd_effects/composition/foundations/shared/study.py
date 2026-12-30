"""Private replay. Compiled decisions and fixture expectations stay separate."""

from pathlib import Path
import os
import json
import sys
import subprocess
import shutil
import importlib
from collections import Counter
import gate
from semantic_lifting.gold_space import project_gold, read_gold
from semantic_lifting.shared_terms import attach, compile_port, ROLE
from semantic_lifting.reviewed import canonical, digest, require, Review
from examples import examples

HERE = Path(__file__).resolve().parent
env = os.environ
buddy = Path(env["U"])


def app(program, queries):
    directory = buddy / ".run/shared-control"
    directory.mkdir(mode=0o700)
    try:
        (directory / "program.json").write_bytes(canonical(program))
        (directory / "cases.json").write_bytes(canonical(queries))
        subprocess.run(
            [
                "./run",
                "app-db",
                "test",
                "tests/application_state/test_shared_controls.py::test_shared_controls",
            ],
            cwd=buddy,
            check=True,
        )
        return gate.load(directory / "results.json")
    finally:
        shutil.rmtree(directory)


def run(out):
    files = dict(
        gold=Path(env["GOLD"]),
        clauses=HERE.parent / "party/clauses.txt",
        population=HERE.parent / "population/expected.sha256",
        catalog=Path(env["BASELINE"]),
        srd=Path(env["SRD"]),
    )
    for k in ("standard", "funding", "economy"):
        files[k] = (
            buddy / "apps/live_control_server/services/attack_bundle" / (k + ".json")
        )
    frozen = {k: gate.digest(v) for k, v in files.items()}

    def construct():
        out.mkdir()

        def save(name, data):
            (out / name).write_bytes(canonical(data))

        raw = files["gold"].read_bytes()
        g, units = read_gold(raw, frozen["gold"])
        definitions = {}
        for group in ("actor", "motion", "impact", "rest"):
            if (HERE / (group + ".py")).exists():
                importlib.import_module(group).attach(definitions)
        attach(g, definitions)
        src = json.loads(raw)["graph"]["sources"]
        rev = project_gold(
            g,
            units,
            release=src["release"],
            overlays=src["overlays"] + [digest(canonical(definitions))],
        )
        proof_graph, _ = read_gold(rev, digest(rev))
        program = compile_port(proof_graph)
        require(program == compile_port(g), "round trip")
        edges = 0
        for i, e in enumerate(proof_graph.edges):
            if e.get("role") != ROLE:
                continue
            e["role"] = "missing"
            try:
                compile_port(proof_graph)
            except Review:
                edges += 1
            else:
                raise AssertionError(e)
            finally:
                e["role"] = ROLE
        save("program.json", program)
        rules = {
            i: set(line.split("|")[2].split())
            for i, line in enumerate(files["clauses"].read_text().splitlines(), 1)
            if line.startswith("all|")
        }
        require(len(rules) == 45, "scope changed")
        from native import life

        cases = examples() + life(files["standard"].parent, out)
        queries = []
        for c in cases:
            k = c["key"]
            require(set(c["clauses"]) <= rules.keys(), k)
            item = dict(key=k, facts=c["facts"])
            patch = dict(
                vitality={"max_hp": "maximum", "hp": "maximum"},
                defense={"ac": "ac"},
                initiative={"init": "init"},
            ).get(k, {})
            item["patch"] = c.get("patch", patch)
            if "recharge" in c:
                item["ledger"] = True
            if "effects" in c:
                item["effects"] = c["effects"]
            if "then" in c:
                item["then"] = [
                    {f: v for f, v in t.items() if f != "expected"} for t in c["then"]
                ]
            queries.append(item)
        save("cases.json", queries)
        # Prevent a truthy case or a new field without an adjudicated expectation
        # from silently expanding coverage. Native prefix tokens are structural.
        exercised = {k: set() for k in definitions}
        for case in cases:
            for step in [case, *case.get("then", [])]:
                if step["expected"] is not None:
                    exercised[step["key"]].update(step["expected"])
        for key, term in definitions.items():
            require(
                set(term["outputs"]) == exercised[key],
                str((key, set(term["outputs"]) ^ exercised[key])),
            )
        results = app(program, queries)
        save("actual.json", results)
        proof = {}
        passed = 0
        for case, result in zip(cases, results, strict=True):
            k = case["key"]
            expected = case["expected"]
            if expected is None:
                require(result == dict(hold=True), str((case, result)))
                continue
            require(
                result.get("proof") == program["ports"]["consequences"][k]["proof"],
                str((case, result)),
            )
            for field, source in case.get("patch", {}).items():
                require(
                    canonical(result["fields"][field])
                    == canonical(result["decision"][source]),
                    field,
                )
            require(result["recovered"] == case.get("recharge"), str((case, result)))
            require(result["revision"] >= 5, "save, undo, resume")
            for v, actual in zip(
                [case, *case.get("then", [])],
                [result["decision"], *result["steps"]],
                strict=True,
            ):
                for field, want in v["expected"].items():
                    require(
                        canonical(actual[field]) == canonical(want), str((v, actual))
                    )
            passed += 1
            for line in case["clauses"]:
                row = proof.setdefault(
                    line, dict(sources=set(), terms=set(), checks=0, tests=[])
                )
                row["sources"].update(definitions[k]["sources"])
                row["terms"].add(k)
                row["checks"] += 1
                row["tests"].append(digest(canonical([case, result])))
        require(proof.keys() == rules.keys(), "incomplete shared scope")
        for line, row in proof.items():
            require(
                rules[line] <= row["sources"], str((line, rules[line] - row["sources"]))
            )
            row.update(sources=sorted(row["sources"]), terms=sorted(row["terms"]))
        require(
            set(definitions)
            == set(c["key"] for c in cases if c["expected"] is not None),
            "unused definition",
        )
        save(
            "trace.json",
            dict(
                covered=proof,
                tests=digest(canonical(cases)),
                artifact=digest(canonical(program)),
                remaining=sorted(rules.keys() - proof.keys()),
                gold=digest(rev),
                counts=dict(Counter(c["key"] for c in cases)),
            ),
        )
        return dict(
            clauses=len(proof),
            edges=edges,
            refusals=len(cases) - passed,
            decisions=passed,
            projections=len(results),
            saved=passed,
            restored=passed,
            continuations=sum(len(r.get("steps", [])) for r in results),
            funded=sum("recharge" in c for c in cases),
        )

    with gate.experiment(
        "h4-shared-obligations",
        HERE / "plan.json",
        HERE.parent / "population/README.md",
        dict(verification="replay"),
        frozen,
        construct=construct,
    ) as receipt:
        print(receipt.stem, gate.load(receipt)["measurements"])


if __name__ == "__main__":
    run(Path(sys.argv[1]))
