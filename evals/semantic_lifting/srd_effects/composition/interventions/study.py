"""Run from the registered shared economy parent with private evidence kept local."""

import json, os, shutil, subprocess, sys
from pathlib import Path
from tempfile import TemporaryDirectory
import gate
from semantic_lifting import interventions as compiler, economy
from semantic_lifting.gold_space import project_gold, read_gold
from semantic_lifting.reviewed import digest, canonical, require, Review
from evals.semantic_lifting.srd_effects.composition.direction.facts import bind
from evals.semantic_lifting.srd_effects.composition.economy.study import (
    BASE,
    GOLD,
    BUNDLE,
    WORKER,
    trial,
    verify,
)

HERE = Path(__file__).parent
BOOK = Path(os.environ["PHB"])


def overlay(g, u, path):
    data = gate.load(path)
    pages = []
    for n in data["pages"]:
        raw = subprocess.check_output(
            ["pdftotext", "-f", str(n), "-l", str(n), str(BOOK), "-"]
        )
        text = " ".join(raw.decode().split())
        pages.append(
            (
                dict(
                    artifact="local:" + gate.digest(BOOK),
                    pdf_page=n,
                    content_hash=digest(text.encode()),
                    page_fingerprint=digest(raw),
                ),
                text,
            )
        )
    require(data["name"] in " ".join(t for _, t in pages), "unverified chapter")
    bind(g, u, data, dict(handbook=pages))
    return data["id"]


def build(paths):
    raw = GOLD.read_bytes()
    src = json.loads(raw)["graph"]["sources"]
    g, u = read_gold(raw, gate.load(BASE)["graph"])
    economy.bind(g)
    pins = src["overlays"] + [gate.digest(economy.__file__)]
    parent = project_gold(g, u, release=src["release"], overlays=pins)
    require(
        digest(parent) == gate.load(HERE.parent / "economy/result.json")["graph"],
        "changed economy graph",
    )
    roots = [overlay(g, u, p) for p in paths]
    updated = project_gold(
        g, u, release=src["release"], overlays=pins + list(map(gate.digest, paths))
    )
    g, u = read_gold(updated, digest(updated))
    grants = {k: compiler.compile_grant(g, k) for k in roots}
    removed = 0
    for e in list(g.edges):
        if e["subject"] in roots and e["predicate"] == "uses_concept":
            g.edges.remove(e)
            try:
                compiler.compile_grant(g, e["subject"])
            except Review:
                removed += 1
            else:
                raise AssertionError(e)
            finally:
                g.edges.append(e)
    for root in roots:
        targets = {
            e["role"]: e["object"]
            for e in g.edges
            if e["subject"] == root and e["predicate"] == "uses_concept"
        }
        for role, field, value in [
            ("miss", "hits", True),
            ("critical", "critical", False),
            ("window", "optional", 1),
            ("limit", "per_attack", True),
            ("limit", "group", 1),
            ("pool", "units", True),
        ]:
            m = g.nodes[targets[role]]["mechanics"]
            prev = m[field]
            m[field] = value
            try:
                compiler.compile_grant(g, root)
            except Review:
                pass
            else:
                raise AssertionError(role)
            finally:
                m[field] = prev
        for r in ("miss", "critical"):
            edge = next(
                e
                for e in g.edges
                if e["subject"] == targets[r]
                and e["predicate"] == "exception_to"
                and e["object"] == "attack_hit"
            )
            g.edges.remove(edge)
            try:
                compiler.compile_grant(g, root)
            except Review:
                pass
            else:
                raise AssertionError(r)
            finally:
                g.edges.append(edge)
    return dict(grants=grants), digest(updated), removed


def exercise(send, grants):
    from copy import deepcopy

    samples = []

    def forward(x):
        if not samples and x.get("intent") == "attack":
            samples.append(deepcopy(x))
        return send(item=x)

    prior = verify(forward, gate.load(BUNDLE / "items.json"), True)
    require(prior == gate.load(BASE)["proof"], "item regression")
    observations = {}
    refused = 0
    for k, g in grants.items():
        port = g["program"]["ports"]["intervention"]
        variable = port["add"] == "paid_die"
        x = deepcopy(samples[0])
        fact = x["intervention"] = dict(
            actor="user", grant=k, pool=port["payment"]["key"], remaining=2, used=False
        )

        def stage(*answers, expected):
            y = deepcopy(x)
            for a in answers:
                ask = send(item=y)
                require(ask["status"] == "ask", str(ask)[:240])
                y["answers"].append(dict(request=ask["request"], value=a))
            r = send(item=y)
            require(
                r.get("decision", {}).get("kind", r["status"]) == expected,
                str((answers, expected, r))[:400],
            )
            require(send(item=y) == r, "retry changed")
            return r

        offer = stage([6], expected="intervention")
        require(
            offer["decision"]["needed"] == 3 and offer["decision"]["total"] == 12,
            "initial roll",
        )
        passed = stage([6], [0], expected="settled")
        require(
            "impact" not in passed["strike"] and "intervention" not in passed, "decline"
        )
        accept = [1, 3] if variable else [1]
        stage([6], accept, expected="damage")
        changed = stage([6], accept, [3], expected="settled")
        trace = changed["intervention"]
        require(
            trace["remaining"] == 1
            and trace["total"] == (15 if variable else 22)
            and changed["strike"]["after"]["state"]["hp"] == 33
            and changed["ledger"] == passed["ledger"]
            and changed["ledger"]["stock"]["user"]["ammo"]["Bolt"] == 1,
            "double charge or incorrect adjustment",
        )
        observations[k] = digest(canonical([passed, changed]))
        stage([1], expected="settled")
        stage([20], expected="damage")
        stage([10], expected="damage")
        x["snapshot"]["actors"]["other"]["ac"] = 34
        stage([6], expected="settled")
        x["snapshot"]["actors"]["other"]["ac"] = 15
        for invalid in ([0, 1], [1, 11], [2], []):
            stage([6], invalid, expected="invalid")
            refused += 1
        y = deepcopy(x)
        y["answers"] = [
            dict(request=stage(expected="attack")["request"], value=[5]),
            dict(request=offer["request"], value=accept),
        ]
        require(send(item=y)["status"] == "invalid", "stale miss")
        fact["remaining"] = 0
        stage([6], expected="settled")
        fact.update(remaining=1, used=True)
        stage([6], expected="invalid")
        fact.update(used=False, actor="other")
        stage([6], expected="invalid")
        if variable:
            fact.update(actor="user", remaining=None)
            stage([6], [1, 0, 2], expected="invalid")
            r = stage([6], [1, 3, 1], expected="settled")
            require(
                r["intervention"]["remaining"] == 2 and "impact" not in r["strike"],
                "paid miss",
            )
    return observations, len(prior), refused


def construct():
    if transfer:
        control = gate.load(parent)
        require(
            control["worker"] == gate.digest(WORKER)
            and control["scenarios"] == gate.digest(__file__)
            and control["compiler"] == gate.digest(compiler.__file__),
            "changed control consumers",
        )
    entries, graph, count = build(paths)
    with TemporaryDirectory() as tmp:
        folder = Path(tmp)
        for p in BUNDLE.glob("*.json"):
            if p.name != "interventions.json":
                shutil.copy(p, folder / p.name)
        data = canonical(entries)
        (folder / "interventions.json").write_bytes(data)
        results, prior, refused = trial(
            gate.load(BUNDLE / "economy.json"),
            folder,
            lambda ask: exercise(ask, entries["grants"]),
        )
        if transfer:
            require(
                gate.load(parent)["outcomes"].items() <= results.items()
                and len(results) == 2,
                "lost parent",
            )
            require(frozen["worker"] == gate.digest(WORKER), "consumer drift")
        out = Path(sys.argv[2])
        out.write_bytes(
            canonical(
                dict(
                    graph=graph,
                    release=digest(data),
                    worker=gate.digest(WORKER),
                    outcomes=results,
                    compiler=gate.digest(compiler.__file__),
                    scenarios=gate.digest(__file__),
                )
            )
        )
        out.with_suffix(".bundle").write_bytes(data)
        return dict(prior=prior, changed=len(results), omissions=count, refused=refused)


if __name__ == "__main__":
    stage = sys.argv[1]
    require(stage in ("control", "transfer"), "stage")
    transfer = stage == "transfer"
    paths = [HERE / "precision.json"]
    parent = HERE.parent / "economy/result.json"
    frozen = dict(
        gold=gate.digest(GOLD),
        items=gate.digest(BUNDLE / "items.json"),
        source=gate.digest(BOOK),
    )
    if transfer:
        paths.append(HERE / "guided.json")
        parent = HERE / "control.json"
        frozen.update(
            compiler=gate.digest(compiler.__file__),
            worker=gate.digest(WORKER),
            runner=gate.digest(__file__),
            control=gate.digest(paths[0]),
        )
    with gate.experiment(
        "h4-provisional-" + stage,
        HERE / (stage + "-plan.json"),
        parent,
        dict(intervention="two" if transfer else "optional"),
        frozen,
        check=len(sys.argv) == 2,
        construct=construct,
    ) as receipt:
        if receipt:
            print(receipt.stem, gate.load(receipt)["measurements"])
