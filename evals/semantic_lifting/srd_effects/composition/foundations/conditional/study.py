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
from fixtures import population

HERE = Path(__file__).resolve().parent
env = os.environ
buddy = Path(env["U"])


def app(program, queries):
    directory = buddy / ".run/conditional-control"
    directory.mkdir(mode=0o700)
    try:
        (directory / "program.json").write_bytes(canonical(program))
        (directory / "cases.json").write_bytes(canonical(queries))
        subprocess.run(
            [
                "./run",
                "app-db",
                "test",
                "tests/application_state/test_conditional.py::test_conditional",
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
    files.update(
        party=HERE.parent / "party/builds.py",
        compiler=HERE.parents[5] / "semantic_lifting/shared_terms.py",
        rust=Path(env["E"]) / "src/consequences.rs",
    )
    frozen = {k: gate.digest(v) for k, v in files.items()}

    def construct():
        out.mkdir()

        def save(name, data):
            (out / name).write_bytes(canonical(data))

        raw = files["gold"].read_bytes()
        g, units = read_gold(raw, frozen["gold"])
        data = population(g, files["catalog"])
        save("scope.json", data)
        definitions = {}
        cases = []
        for group in ("applicability", "admission", "duration", "sources", "followup"):
            module = importlib.import_module(group)
            module.extend(definitions, data, g.nodes)
            module.cases(cases, data)
        from duration import native

        native(g, units, files["standard"].parent, cases)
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
        for e in proof_graph.edges:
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
            if line.split("|")[0] in ("cast", "light", "initiate")
        }
        require(len(rules) == 8, "scope")
        queries = [
            dict(
                stocks=c["stocks"],
                steps=[
                    {k: v for k, v in step.items() if k not in ("expect", "balance")}
                    for step in c["steps"]
                ],
            )
            for c in cases
        ]
        save("cases.json", queries)
        answers = app(program, queries)
        save("results.json", answers)
        counts = Counter()
        checks = {}
        sources = {i: set() for i in rules}
        exercised = set()
        for case, actual in zip(cases, answers, strict=True):
            for q, r in zip(case["steps"], actual, strict=True):
                k = q["key"]
                if q["expect"] is None:
                    require(r == {"hold": True}, str((case, r)))
                    counts["refusals"] += 1
                    continue
                require(
                    r.get("proof") == program["ports"]["consequences"][k]["proof"],
                    str((q, r)),
                )
                for key, want in q["expect"].items():
                    require(canonical(want) == canonical(r["result"][key]), str((q, r)))
                if "balance" in q:
                    require(q["balance"] == r["balances"], str((q, r)))
                exercised.add(k)
                for i in case["lines"]:
                    sources[i].update(definitions[k]["sources"])
                counts["decisions"] += 1
                counts["reloads"] += 1
                counts["paid"] += bool(q.get("write"))
                counts["continuations"] += bool(q.get("resume") or q.get("read"))
            for i in case["lines"]:
                require(i in rules, i)
                checks.setdefault(i, []).append(digest(canonical([case, actual])))
        require(
            checks.keys() == rules.keys() and exercised == definitions.keys(),
            "coverage",
        )
        for i in checks:
            require(rules[i] <= sources[i], str((i, rules[i] - sources[i])))
        save(
            "trace.json",
            dict(
                gold=digest(rev),
                checks=checks,
                sources={str(i): sorted(sources[i]) for i in rules},
                unclaimed=sorted(rules.keys() - checks.keys()),
                cases=digest(canonical(cases)),
                program=digest(canonical(program)),
            ),
        )
        return dict(
            party=len(data["party"]),
            spells=len(data["spells"]),
            weapons=len(data["weapons"]),
            edges=edges,
            clauses=len(checks),
            **counts,
        )

    with gate.experiment(
        "h4-conditional-obligations",
        HERE / "plan.json",
        HERE.parent / "shared/README.md",
        dict(verification="replay"),
        frozen,
        construct=construct,
    ) as receipt:
        print(receipt.stem, gate.load(receipt)["measurements"])


if __name__ == "__main__":
    run(Path(sys.argv[1]))
