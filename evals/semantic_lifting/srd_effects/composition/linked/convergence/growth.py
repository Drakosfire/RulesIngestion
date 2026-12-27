"""One lossless Gold rename. Reuse the frozen evaluator and every earlier oracle."""

import os
import re
import sys
from pathlib import Path

from scripts.common_compile import opaque
from scripts.lifecycle_build import renamed
from semantic_lifting.candidates import indexed
from semantic_lifting.common_program import compile_all
from semantic_lifting.common_terms import with_locations
from semantic_lifting.gold_space import read_gold, project_gold
from semantic_lifting.reviewed import canonical, digest, require, Review
from semantic_lifting.srd_program import Slice
from semantic_lifting import subscriptions
from .. import study as s

gate = s.gate
HERE = s.HERE
STAGE = "light-convergence-transfer"
BASE = s.OUT / (STAGE + "17")
FAMILY = s.FAMILY + "growth-canonical"
METRICS = s.METRICS + ["aliases", "routes"]


def normalize(fields):
    edits = {}
    for name in sorted(fields):
        match = re.fullmatch(r"extra_([a-z]+)_(d\d+)_per_slot", name)
        if not match:
            continue
        kind, die = match.groups()
        if (
            fields.get("damage_type", "").lower() != kind
            or f"base_{kind}_{die}" not in fields
        ):
            continue
        target = f"extra_{die}_per_slot"
        require(
            target not in fields and target not in edits.values(), "competing growth"
        )
        edits[name] = target
    for old, new in edits.items():
        fields[new] = fields.pop(old)
    return edits


def pins():
    current = s.pins(STAGE)
    require(
        current == gate.load(HERE / (STAGE + "-plan.json"))["freeze"], "consumer drift"
    )
    x = dict(
        current,
        adapter=gate.digest(Path(__file__)),
        decision=gate.digest(
            Path(os.environ["OM"]) / "Research/preflight/srd-linked-growth.md"
        ),
    )
    for ext in ("", ".gold", ".compiled"):
        x["prior" + ext] = gate.digest(BASE.with_suffix(ext))
        require(
            x["prior" + ext] == gate.digest((s.OUT / (STAGE + "71")).with_suffix(ext)),
            "prior pair",
        )
    return x


def settings(f):
    return dict(graph=digest(canonical([f["prior.gold"], f["adapter"]])))


def probes(g, u, keys):
    """First stops only. Never admit an owner on the strength of a routing probe."""
    view = indexed(with_locations(g))
    decisions = {}
    for k in sorted(keys):
        owners = view.links(k, "has_rule")
        original = {o: view.nodes[o] for o in owners}
        results = {}
        for mode in ("hit", "grant", "light"):
            for o, node in original.items():
                view.nodes[o] = {
                    **node,
                    "semantics": node.get("semantics", {}) | dict(domain=mode),
                }
            try:
                subscriptions.lower(view, k, u)
            except Review as err:
                results[mode] = str(err)
            else:
                results[mode] = "projected only"
            finally:
                view.nodes.update(original)
        decisions[k] = results
    return decisions


def run(out):
    previous = gate.load(BASE)
    ref = gate.load(BASE.with_suffix(".compiled"))
    raw = BASE.with_suffix(".gold").read_bytes()
    src = gate.load(BASE.with_suffix(".gold"))["graph"]["sources"]
    g, u = read_gold(raw, previous["graph"])
    edits = {}
    targets = set(previous["held"])
    for k in sorted(targets):
        for o in sorted(g.links(k, "has_rule")):
            node = g.nodes[o]
            m = node.get("mechanics", {})
            changed = normalize(m)
            if changed:
                require(
                    g.links(o, "supported_by") & g.evidence.keys(), "growth citation"
                )
                node["semantics"]["linked_fields"] = sorted(m)
                edits[k] = changed
    raw = project_gold(
        g,
        u,
        release=src["release"],
        overlays=src["overlays"] + [digest(canonical(edits))],
    )
    reopened, text = read_gold(raw, digest(raw))
    require(text == u and reopened.evidence == g.evidence, "source drift")
    g = reopened
    rows, stops = compile_all(g, u)
    require(stops.keys() == ref["stops"].keys() and len(stops) == 339, "roots")
    delta = rows.keys() - ref["rows"].keys()
    require(
        delta <= edits.keys()
        and all(v == ref["stops"][k] for k, v in stops.items() if k not in edits),
        "unrelated decision",
    )
    require(
        all(canonical(rows.get(k)) == canonical(v) for k, v in ref["rows"].items()),
        "prior rows",
    )
    ids, alias = opaque(g, sorted(stops))
    other, _ = compile_all(alias, u)
    expected = renamed(Slice({k: v["program"] for k, v in rows.items()}, [], {}), ids)
    require(
        canonical(expected.nodes)
        == canonical({k: v["program"] for k, v in other.items()}),
        "opaque programs",
    )
    p = dict(probe=s.PROBE, bundle=s.old.BUNDLE)
    prior = s.regress(g, u, rows, ids, other, p)
    suites = {}
    for module in s.MODULES.values():
        suites.update(module.controls() | module.candidates())
    proofs = {}
    mutations = 0
    for k in sorted(previous["qualified"].keys() | delta):
        require(not rows[k]["program"]["held"] and k in suites, "oracle")
        proofs[k] = s.behavior(p, k, rows[k], ids, other, suites[k])
        if k not in delta:
            require(previous["qualified"][k] == proofs[k], "prior replay")
        mutations += s.mutate(g, u, k)
    paths = probes(g, u, targets)
    require(
        all(
            "projected only" not in v.values()
            for k, v in paths.items()
            if k not in delta
        ),
        "unexpected diagnostic projection",
    )
    held = {
        k: stops[k].get(subscriptions.__name__, "no independent event owner")
        for k in sorted(targets - delta)
    }
    result = dict(
        graph=digest(raw),
        roots=len(stops),
        records=len(rows),
        prior=prior,
        qualified=proofs,
        new=sorted(delta),
        mutations=mutations,
        held=held,
        aliases=edits,
        routes=paths,
    )
    s.old.write(out.with_suffix(".gold"), raw)
    s.old.write(out.with_suffix(".compiled"), canonical(dict(rows=rows, stops=stops)))
    s.old.write(out, canonical(result))
    return dict(
        roots=len(stops),
        records=len(rows),
        protected=len(ref["rows"]),
        opaque=len(other),
        prior=prior["cases"],
        mutations=mutations,
        settled=sum(v["accepted"] for v in proofs.values()),
        refused=sum(v["refused"] for v in proofs.values()),
        attempted=len(targets),
        aliases=len(edits),
        routes=len(paths) * 3,
        gained=len(delta),
    )


def main():
    f = pins()

    def construct():
        result = run(Path(sys.argv[1]))
        require(pins() == f, "drift")
        return result

    with gate.experiment(
        FAMILY,
        HERE / "growth-plan.json",
        BASE,
        settings(f),
        f,
        check=len(sys.argv) == 1,
        construct=construct,
    ) as receipt:
        if receipt:
            print(
                receipt.stem,
                gate.digest(sys.argv[1]),
                gate.load(receipt)["measurements"],
            )


if __name__ == "__main__":
    main()
