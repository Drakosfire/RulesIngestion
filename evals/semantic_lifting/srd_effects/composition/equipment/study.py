"""A paired comparison on the exact two-grant parent. Keep raw evidence local."""

import os
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from semantic_lifting.common_program import compile_all
from semantic_lifting.gold_space import read_gold, project_gold
from semantic_lifting.reviewed import require, canonical, digest
from scripts.common_compile import opaque
from ..direction import study as prior
from . import evidence, overlay, cases

gate = prior.gate
HERE = Path(__file__).parent
OUT = Path(os.environ["EQ"])
BASE = prior.OUT / "transfer17"
METRICS = "spells grants records attacks refused masteries removed new".split()


def parent(stage):
    require(stage in ("control", "transfer"), "stage")
    return BASE if stage == "control" else OUT / "control17"


def pins(stage):
    f = prior.pins("control")
    bu = Path(os.environ["BU"])
    for p in [
        *HERE.glob("*.py"),
        HERE / "relations.json",
        gate.ROOT / "srd-context-equipment.md",
        bu / "src/contracts/character_interpretation.py",
        *(bu / "apps/live_control_server/services").glob("character_*.py"),
        Path("semantic_lifting/equipment.py"),
        Path("semantic_lifting/offers.py"),
    ]:
        f["equipment-" + p.name] = gate.digest(p)
    for ext in ("", ".compiled", ".gold"):
        p = BASE.with_suffix(ext)
        require(
            gate.digest(p) == gate.digest(p.with_name("transfer71" + ext)),
            "paired parent",
        )
        f["direction" + ext] = gate.digest(p)
    if stage == "transfer":
        require(f == gate.load(HERE / "control-plan.json")["freeze"], "consumer drift")
        p = parent(stage)
        require(gate.digest(p) == gate.digest(OUT / "control71"), "control drift")
    return f


def setting(stage, f):
    return (
        dict(graph=digest(canonical([stage, f])))
        if stage == "transfer"
        else dict(implementation=digest(canonical(f)))
    )


def run(stage, out):
    transfer = stage == "transfer"
    config = gate.load(HERE / "relations.json")
    last = gate.load(BASE)
    require(
        gate.digest(BASE) == gate.digest(prior.HERE / "transfer-receipt.json"),
        "wrong reference",
    )
    g, u = read_gold(BASE.with_suffix(".gold").read_bytes(), last["graph"])
    src = gate.load(BASE.with_suffix(".gold"))["graph"]["sources"]
    arms = [
        gate.load(prior.HERE / (name + ".json")) for name in ("control", "transfer")
    ]
    overlay.apply(g, config, arms, transfer)
    raw = project_gold(
        g,
        u,
        release=src["release"],
        overlays=src["overlays"] + [digest(canonical([config, stage]))],
    )
    g, u = read_gold(raw, digest(raw))
    rows, stops = compile_all(g, u)
    ids = [config["root"], *[a["id"] for a in arms]]
    require(
        all(k in rows and not rows[k]["program"]["held"] for k in ids),
        str([stops.get(k) for k in ids]),
    )
    ref = gate.load(BASE.with_suffix(".compiled"))
    require(
        rows.keys() - ref["rows"].keys() == {ids[0]} and len(stops) == 342, "inventory"
    )
    for k, v in ref["rows"].items():
        if k not in ids:
            require(canonical(rows[k]) == canonical(v), "changed " + k)
    require(all(stops[k] == v for k, v in ref["stops"].items()), "changed holds")
    names, hidden = opaque(g, ids)
    renamed, _ = compile_all(hidden, u)
    programs = {k: rows[k]["program"] for k in ids}
    require(
        all(renamed[names[k]]["program"] == v for k, v in programs.items()),
        "opaque mismatch",
    )
    sheets = [
        evidence.read(prior.facts.inputs()[name], name) for name in ("fighter", "rogue")
    ]
    f = prior.facts.profile(prior.facts.evidence())
    paths = dict(probe=prior.PROBE, bundle=prior.fx.s.old.BUNDLE)
    proof = cases.verify(paths, programs, ids, sheets, f, transfer)
    require(
        proof
        == cases.verify(
            paths,
            {names[k]: v for k, v in programs.items()},
            list(names.values()),
            sheets,
            f,
            transfer,
        ),
        "renamed outcome",
    )
    removed = sum(prior.remove_roles(g, u, k) for k in ids)
    if transfer:
        control = gate.load(parent(stage))
        require(
            control["trials"].items() <= proof["trials"].items(), "control regression"
        )
    with TemporaryDirectory(dir=OUT) as tmp:
        dest = Path(tmp) / "reference"
        prior.run("transfer", dest)
        for ext in ("", ".compiled", ".gold"):
            require(
                gate.digest(BASE.with_suffix(ext))
                == gate.digest(dest.with_suffix(ext)),
                "prior drift",
            )
    result = dict(
        **proof,
        graph=digest(raw),
        removed=removed,
        prior=gate.digest(BASE),
        programs={k: rows[k]["sha256"] for k in ids},
    )
    prior.fx.s.old.write(out, canonical(result))
    prior.fx.s.old.write(out.with_suffix(".gold"), raw)
    prior.fx.s.old.write(
        out.with_suffix(".compiled"), canonical(dict(rows=rows, stops=stops))
    )
    return dict(
        spells=339,
        grants=len(last["proofs"]),
        records=sum(len(x["rows"]) for x in sheets),
        attacks=proof["cases"] - proof["refused"],
        refused=proof["refused"],
        masteries=6,
        removed=removed,
        new=len(proof["trials"]) - (6 if transfer else 0),
    )


if __name__ == "__main__":
    stage = sys.argv[1]
    frozen = pins(stage)
    plan = HERE / (stage + "-plan.json")

    def construct():
        result = run(stage, Path(sys.argv[2]))
        require(pins(stage) == frozen, "changed during run")
        return result

    with gate.experiment(
        "h4-equipment-"
        + setting(stage, frozen)[next(iter(setting(stage, frozen)))][:10]
        + "-"
        + stage,
        plan,
        parent(stage),
        setting(stage, frozen),
        frozen,
        check=len(sys.argv) == 2,
        construct=construct,
    ) as receipt:
        if receipt:
            print(
                receipt.stem,
                gate.digest(sys.argv[2]),
                gate.load(receipt)["measurements"],
            )
