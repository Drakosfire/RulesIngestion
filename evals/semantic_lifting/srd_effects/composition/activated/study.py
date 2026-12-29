"""Reconstruct the reviewed parent and run paired trials with unchanged consumers."""

from pathlib import Path
from tempfile import TemporaryDirectory
import json, os, sys, shutil
import gate
from semantic_lifting import activated as compiler, economy
from semantic_lifting.gold_space import project_gold, read_gold
from semantic_lifting.reviewed import digest, canonical, require, Review
from evals.semantic_lifting.srd_effects.composition.interventions.study import (
    overlay,
    BOOK,
)
from evals.semantic_lifting.srd_effects.composition.economy.study import (
    BASE,
    GOLD,
    BUNDLE,
    WORKER,
    trial,
    verify,
    actor,
)

HERE = Path(__file__).parent
PREV = HERE.parent / "interventions"


def alias(g, data):
    native = data["native"]
    key = data["id"]
    require(
        key not in g.nodes and native in g.nodes and g.links(native, "supported_by"),
        "unknown grant",
    )
    roles = dict(
        activation=native, budget="bonus_action_grant", movement="glossary_disengage"
    )
    if "selection" in data:
        roles["selection"] = part = key + "_choice"
        require(part not in g.nodes, "duplicate option")
        g.nodes[part] = dict(
            id=part,
            type="Rule",
            inventory=["choice"],
            mechanics=dict(choice=data["selection"]),
        )
    g.nodes[key] = dict(
        id=key, type="Concept", kind="Action", name=data["name"], roles=sorted(roles)
    )
    for k in [key] + ([part] if "selection" in data else []):
        for uid in sorted(g.links(native, "supported_by")):
            g.edges.append(dict(subject=k, predicate="supported_by", object=uid))
    for role, obj in sorted(roles.items()):
        g.edges.append(
            dict(subject=key, predicate="uses_concept", object=obj, role=role)
        )
    return key


def build(paths):
    raw = GOLD.read_bytes()
    src = json.loads(raw)["graph"]["sources"]
    g, u = read_gold(raw, gate.load(BASE)["graph"])
    economy.bind(g)
    pins = src["overlays"] + [gate.digest(economy.__file__)]
    for file in ["precision.json", "guided.json"]:
        overlay(g, u, PREV / file)
        pins.append(gate.digest(PREV / file))

    def project():
        return project_gold(g, u, release=src["release"], overlays=pins)

    require(
        digest(project()) == gate.load(PREV / "transfer.json")["graph"],
        "parent graph changed",
    )
    roots = [overlay(g, u, paths[0])]
    expected = {}
    for path in paths[1:]:
        for d in gate.load(path):
            roots.append(alias(g, d))
            if "hold" in d:
                expected[roots[-1]] = d["hold"]
    pins.extend(map(gate.digest, paths))
    updated = project()
    g, u = read_gold(updated, digest(updated))
    grants = {}
    removed = 0
    for k in roots:

        def compile_one():
            return compiler.compile_grant(g, k, gate.load(BUNDLE / "economy.json"))

        try:
            grants[k] = compile_one()
        except Review as exc:
            require(k in expected and expected[k] == str(exc), str((k, exc)))
            continue
        require(k not in expected, "unexpected admission")
        for e in list(g.edges):
            if e["subject"] == k and e["predicate"] == "uses_concept":
                g.edges.remove(e)
                try:
                    compile_one()
                except Review:
                    removed += 1
                else:
                    raise AssertionError(e)
                finally:
                    g.edges.append(e)
    return dict(grants=grants), digest(updated), removed


def exercise(send, grants):
    prior = verify(lambda x: send(item=x), gate.load(BUNDLE / "items.json"), True)
    require(prior == gate.load(BASE)["proof"], "item regression")
    results = {}
    refused = 0
    for k, g in grants.items():
        port = g["program"]["ports"]["activate"]
        pay = port.get("payment")
        q = actor(k, "Fighter:5", *([pay["feature"]] if pay else []))

        def choices(**override):
            return send(economy=dict(q, **override))["choices"]

        for change in (
            dict(features=[]),
            dict(owner="other"),
            dict(features=q["features"] + ["incapacitated"]),
        ):
            require(not choices(**change)[k], "ineligible")
            refused += 1
        charges = choices()[k][0]["receipts"]
        require(
            sorted((r["pool"], r["units"]) for r in charges)
            == sorted([(port["budget"], 1)] + ([(pay["pool"], 1)] if pay else [])),
            "payment",
        )
        after = choices(event="next", receipts=charges)
        require(
            not after[k]
            and after["Attack"]
            and after["respond"] == []
            and choices(event="again", receipts=charges, trigger="hit")["respond"],
            "wrong allowance",
        )

        def project(ended=False, restarted=False, face=5 if pay else None):
            x = dict(grant=k, face=face, ended=ended, restarted=restarted)
            a = send(activate=x)
            require(send(activate=x) == a, "retry")
            return a

        for bad in [0, 9, None] if pay else [1]:
            require(project(face=bad).get("status") != "projected", "bad face")
            refused += 1
        a, b, c = project(), project(True), project(True, True)
        require(
            a["proof"] == g["digest"]
            and a["effects"]
            == [dict(kind="nonprovoking", until="turn_end", value=None)] + b["effects"]
            and b["effects"]
            == ([dict(kind="armor", until="next_start", value=5)] if pay else [])
            and c["effects"] == [],
            "wrong boundary",
        )
        results[k] = digest(canonical([a, b, c, charges]))
    return results, len(prior), refused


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
            if p.name != "activated.json":
                shutil.copy(p, folder / p.name)
        data = canonical(entries)
        (folder / "activated.json").write_bytes(data)
        results, prior, refused = trial(
            gate.load(BUNDLE / "economy.json"),
            folder,
            lambda ask: exercise(ask, entries["grants"]),
        )
        if transfer:
            require(
                gate.load(parent)["outcomes"].items() <= results.items()
                and len(results) == 3,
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
    paths = [HERE / "footwork.json"]
    parent = PREV / "transfer.json"
    frozen = dict(
        gold=gate.digest(GOLD),
        items=gate.digest(BUNDLE / "items.json"),
        source=gate.digest(BOOK),
    )
    if transfer:
        paths.append(HERE / "transfer-gold.json")
        parent = HERE / "control.json"
        frozen.update(
            compiler=gate.digest(compiler.__file__),
            worker=gate.digest(WORKER),
            runner=gate.digest(__file__),
            control=gate.digest(paths[0]),
        )
    with gate.experiment(
        "h4-activated-" + stage,
        HERE / (stage + "-plan.json"),
        parent,
        dict(activation="two" if transfer else "composed"),
        frozen,
        check=len(sys.argv) == 2,
        construct=construct,
    ) as receipt:
        if receipt:
            print(receipt.stem, gate.load(receipt)["measurements"])
