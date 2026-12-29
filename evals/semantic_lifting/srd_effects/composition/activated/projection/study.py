"""Rebuild from frozen Gold. The prior option list is used only for scoring."""

from pathlib import Path
from tempfile import TemporaryDirectory
import json
import shutil
import sys
import gate
from semantic_lifting import activated, economy
from semantic_lifting.feature_projection import derive
from semantic_lifting.gold_space import read_gold, project_gold
from semantic_lifting.reviewed import canonical, digest, require, Review
from evals.semantic_lifting.srd_effects.composition.activated.study import (
    HERE,
    BASE,
    GOLD,
    BUNDLE,
    PREV,
    WORKER,
    overlay,
    trial,
    exercise,
)

ROOT = Path(__file__).parent


def generate(path, output):
    raw = GOLD.read_bytes()
    src = json.loads(raw)["graph"]["sources"]
    g, u = read_gold(raw, gate.load(BASE)["graph"])
    economy.bind(g)
    pins = src["overlays"] + [gate.digest(economy.__file__)]
    for name in ("precision.json", "guided.json"):
        overlay(g, u, PREV / name)
        pins.append(gate.digest(PREV / name))
    paid = HERE / "footwork.json"
    root = overlay(g, u, paid)
    pins.append(gate.digest(paid))
    projected = project_gold(g, u, release=src["release"], overlays=pins)
    require(digest(projected) == gate.load(HERE / "control.json")["graph"], "parent")
    rules = gate.load(path)
    policy = gate.load(BUNDLE / "economy.json")
    grants = {root: activated.compile_grant(g, root, policy)}
    sources = {root: dict(source=rules.pop(root), digest=grants[root]["digest"])}
    for key, binding in rules.items():
        outputs, records = derive(g, key, binding, policy)
        require(outputs and not grants.keys() & outputs.keys(), "incomplete")
        grants.update(outputs)
        sources.update(records)
    pins.append(gate.digest(path))
    rebuilt = project_gold(g, u, release=src["release"], overlays=pins)
    g, _ = read_gold(rebuilt, digest(rebuilt))
    for key in grants:
        require(activated.compile_grant(g, key, policy) == grants[key], "round trip")
    prior = gate.load(HERE / "transfer-programs.json")["grants"]
    require(prior[root] == grants[root], "paid grant changed")
    controls = gate.load(HERE / "transfer-gold.json")
    refused = 0
    for c in controls:
        native = c["native"]
        if "hold" in c:
            try:
                derive(
                    g,
                    native,
                    dict(
                        title="probe",
                        bodies=["probe"],
                        reference="probe",
                        **{
                            "class": next(
                                k
                                for k in g.links(native, "uses_concept")
                                if k in {"fighter", "monk"}
                            )
                        },
                    ),
                    policy,
                )
            except Review as exc:
                require(
                    str(exc)
                    in (
                        "trigger and scoped movement required",
                        "bundled consequences or payment",
                    ),
                    str(exc),
                )
                refused += 1
            else:
                raise AssertionError("incorrectly admitted")
        elif native in rules:
            (one,) = [k for k in grants if k.startswith(native + ".")]
            require(
                grants[one]["program"]["ports"] == prior[c["id"]]["program"]["ports"],
                "port regression",
            )
    data = canonical(dict(grants=grants))
    with TemporaryDirectory() as tmp:
        folder = Path(tmp)
        for p in BUNDLE.glob("*.json"):
            if p.name != "activated.json":
                shutil.copy(p, folder / p.name)
        (folder / "activated.json").write_bytes(data)
        results, items, rejected = trial(
            policy, folder, lambda ask: exercise(ask, grants)
        )
    output.write_bytes(data)
    output.with_suffix(".sources").write_bytes(canonical(sources))
    output.with_suffix(".receipt").write_bytes(
        canonical(
            dict(
                graph=digest(rebuilt),
                programs=digest(data),
                sources=digest(canonical(sources)),
                results=results,
                preserved_items=items,
                held=refused,
                rejected=rejected,
            )
        )
    )
    return dict(
        prior=items, options=len(grants) - 1, refused=refused, replays=len(results)
    )


if __name__ == "__main__":
    frozen = dict(
        gold=gate.digest(GOLD),
        worker=gate.digest(WORKER),
        compiler=gate.digest(activated.__file__),
        prior=gate.digest(HERE / "transfer-programs.json"),
        policy=gate.digest(BUNDLE / "economy.json"),
    )
    path = ROOT / (sys.argv[1] + ".json")
    with gate.experiment(
        "h4-sheet-capability",
        ROOT / "plan.json",
        HERE / "transfer.json",
        dict(projection="derived"),
        frozen,
        construct=lambda: generate(path, Path(sys.argv[2])),
    ) as receipt:
        print(receipt.stem, gate.load(receipt)["measurements"])
