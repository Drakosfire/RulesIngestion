"""Gated comparison over the last complete spell proof. No public source payloads."""

import os
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from semantic_lifting.common_program import compile_all
from semantic_lifting.gold_space import read_gold, project_gold
from semantic_lifting.reviewed import canonical, digest, require, Review
from semantic_lifting.offers import compile_offer
from scripts.common_compile import opaque
from ..context import study as fx
from . import facts
from .replay import verify

HERE = Path(__file__).parent
OUT = Path(os.environ["D"])
PROBE = OUT / "target/debug/composition-probe"
gate = fx.gate
BASE = fx.OUT / "integration17"
METRICS = (
    "spells protected previous_cases new qualified settled refused deletions".split()
)


def parent(stage):
    require(stage in ("control", "transfer"), "stage")
    return BASE if stage == "control" else OUT / "control17"


def pins(stage):
    pins = fx.pins("enclosures")
    for p in [
        *HERE.glob("*.py"),
        *fx.HERE.glob("*.py"),
        HERE / "control.json",
        HERE / "transfer.json",
        gate.ROOT / "srd-context-direction.md",
    ]:
        k = "study-" + p.name if p.parent == fx.HERE else "offer-" + p.name
        pins[k] = gate.digest(p)
    for name, p in facts.inputs().items():
        pins["input-" + name] = gate.digest(p)
    for label, base in [
        ("baseline", BASE),
        ("previous", parent(stage)),
        ("replay", fx.parent("integration")),
    ]:
        for ext in ("", ".gold", ".compiled"):
            h = gate.digest(base.with_suffix(ext))
            require(
                h
                == gate.digest(base.with_name(base.name[:-2] + "71").with_suffix(ext)),
                "unpaired parent",
            )
            pins[label + ext] = h
    pins["executable"] = gate.digest(PROBE)
    if stage == "transfer":
        old = gate.load(HERE / "control-plan.json")["freeze"]
        require(
            {k for k in pins.keys() | old.keys() if old.get(k) != pins.get(k)}
            <= {"previous", "previous.gold", "previous.compiled"},
            "consumer or oracle drift",
        )
    return pins


def setting(stage, f):
    return {
        "graph" if stage == "transfer" else "implementation": digest(
            canonical([stage, f])
        )
    }


def repeat():
    # Replay the original 339, including every submitted hold and failed mutation.
    with TemporaryDirectory(dir=OUT) as folder:
        dest = Path(folder) / "baseline"
        old = fx.PROBE
        try:
            fx.PROBE = PROBE
            fx.run("integration", dest)
        finally:
            fx.PROBE = old
        for ext in ("", ".gold", ".compiled"):
            require(
                gate.digest(dest.with_suffix(ext))
                == gate.digest(BASE.with_suffix(ext)),
                "prior drift " + ext,
            )


def remove_roles(g, u, k):
    count = 0
    for i in reversed(range(len(g.edges))):
        if g.edges[i]["subject"] != k or g.edges[i]["predicate"] != "uses_concept":
            continue
        e = g.edges.pop(i)
        try:
            compile_offer(g, u, k, "h4.action/1")
        except Review:
            count += 1
        else:
            require(False, "lost relationship accepted")
        finally:
            g.edges.insert(i, e)
    require(count == len(g.nodes[k]["roles"]), "unverified relationship")
    return count


def run(stage, out):
    prior = parent(stage)
    last = gate.load(prior)
    ref = gate.load(prior.with_suffix(".compiled"))
    src = gate.load(prior.with_suffix(".gold"))["graph"]["sources"]
    g, u = read_gold(prior.with_suffix(".gold").read_bytes(), last["graph"])
    refs = facts.evidence()
    sheet = facts.profile(refs)
    patches = [gate.load(HERE / "control.json")]
    if stage == "transfer":
        patches.append(gate.load(HERE / "transfer.json"))
    new = patches[-1]["id"]
    facts.bind(g, u, patches[-1], refs)
    raw = project_gold(
        g,
        u,
        release=src["release"],
        overlays=src["overlays"] + [digest(canonical(patches[-1]))],
    )
    g, u = read_gold(raw, digest(raw))
    rows, stops = compile_all(g, u)
    require(
        rows.keys() - ref["rows"].keys() == {new},
        "activation stop " + str(stops.get(new)),
    )
    require(
        stops.keys() == ref["stops"].keys() | {new}
        and all(stops[k] == v for k, v in ref["stops"].items()),
        "changed decision",
    )
    for root, old in ref["rows"].items():
        require(canonical(rows[root]) == canonical(old), "changed program " + root)
    keys = [x["id"] for x in patches]
    names, hidden = opaque(g, keys)
    aliases, _ = compile_all(hidden, u)
    paths = dict(probe=PROBE, bundle=fx.s.old.BUNDLE)
    proofs = {}
    negatives = 0
    for i, patch in enumerate(patches):
        k = patch["id"]
        spec = rows[k]["program"]
        require(
            aliases[names[k]]["program"] == spec and not spec["held"], "renaming drift"
        )

        def execute(key):
            return verify(
                paths,
                {key: spec, "spell_slow": rows["spell_slow"]["program"]},
                key,
                sheet,
                i > 0,
            )

        proof = execute(k)
        require(proof == execute(names[k]), "renamed result drift")
        negatives += remove_roles(g, u, k)
        proofs[k] = dict(
            **proof,
            program=rows[k]["sha256"],
            sources=sorted(patch["sources"]),
            name=patch["name"],
            kind=patch["kind"],
        )
    if stage == "transfer":
        require(
            last["proofs"].items() <= proofs.items()
            and len({p["name"] for p in patches}) == 1
            and len({p["program"] for p in proofs.values()}) == 2,
            "transfer drift",
        )
    repeat()
    result = dict(
        spells=339,
        baseline=gate.digest(BASE),
        new=new,
        graph=digest(raw),
        proofs=proofs,
        deletions=negatives,
    )
    for ext, data in [
        (".gold", raw),
        (".compiled", canonical(dict(rows=rows, stops=stops))),
        ("", canonical(result)),
    ]:
        fx.s.old.write(out.with_suffix(ext), data)
    baseline = gate.load(BASE)
    cases = baseline["prior"]["cases"] + sum(
        x["relabeled"] for x in baseline["qualified"].values()
    )
    require(cases == 1307 and len(stops) == 339 + len(patches), "denominator")
    return dict(
        spells=339,
        protected=len(ref["rows"]),
        previous_cases=cases,
        new=1,
        qualified=len(proofs),
        settled=sum(v["settled"] for v in proofs.values()),
        refused=sum(v["refused"] for v in proofs.values()),
        deletions=negatives,
    )


def main():
    stage = sys.argv[1]
    f = pins(stage)

    def construct():
        got = run(stage, Path(sys.argv[2]))
        require(f == pins(stage), "drift")
        return got

    with gate.experiment(
        "h4-direction-v2-" + stage,
        HERE / (stage + "-plan.json"),
        parent(stage),
        setting(stage, f),
        f,
        check=len(sys.argv) == 2,
        construct=construct,
    ) as receipt:
        if receipt:
            print(
                receipt.stem,
                gate.digest(sys.argv[2]),
                gate.load(receipt)["measurements"],
            )


if __name__ == "__main__":
    main()
