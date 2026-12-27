"""Reopen one area graph, compare every root, and replay through the actual Rust probe."""

import os
import sys
from pathlib import Path
from copy import deepcopy
from semantic_lifting.candidates import indexed
from semantic_lifting.common_terms import with_locations
from semantic_lifting.common_program import compile_all
from semantic_lifting.gold_space import read_gold, project_gold
from semantic_lifting import areas
from semantic_lifting.reviewed import canonical, digest, require, Review
from semantic_lifting.srd_program import Slice
from scripts.common_compile import opaque
from scripts.lifecycle_build import renamed
from ..occurrences import study as old
from ..occurrences.overlay import apply

gate = old.gate
HERE = Path(__file__).resolve().parent
Q = Path(os.environ["Q"])
BASE = old.Y / "transfer17"
PROBE = Q / "target/debug/composition-probe"
FAMILY = "h4-area-composition-edges-"
METRICS = "roots protected opaque accepted refused cases mutations".split()


def pins(stage):
    # Retain all inherited input pins. The implementation and probe are measured anew.
    frozen = old.pins("control")
    previous = gate.load(old.HERE / "transfer.json")["freeze"]
    for key in ("additional-cases.json", "more.json"):
        frozen[key] = gate.digest(old.HERE / key)
    for k, v in frozen.items():
        if k not in ("compiler", "engine"):
            require(v == previous[k], "input drift " + k)
    for k, f in dict(
        reference=BASE,
        previous_graph=BASE.with_suffix(".gold"),
        previous_programs=BASE.with_suffix(".compiled"),
        binary=PROBE,
        protocol=Path(os.environ["OM"]) / "Research/preflight/srd-area-composition.md",
        runner=HERE / "study.py",
        control=HERE / "control.json",
        observations=HERE / "control-cases.json",
    ).items():
        frozen[k] = gate.digest(f)
    require(
        frozen["reference"] == gate.digest(old.HERE / "receipt.json"),
        "unverified reference",
    )
    if stage == "transfer":
        require(
            frozen == gate.load(HERE / "control-plan.json")["freeze"], "consumer drift"
        )
        frozen["transfer"] = gate.digest(HERE / "transfer.json")
        frozen["parent"] = gate.digest(Q / "control17")
    return frozen


def settings(stage, pins):
    if stage == "transfer":
        return {"graph": pins["transfer"]}
    return {
        "implementation": digest(
            canonical([pins[k] for k in ("compiler", "engine", "control")])
        )
    }


def separate(g, proposals):
    """Move geometry or continuous clauses to their own Rule without changing any values."""
    moved = {}
    for src, keys in sorted(proposals.items()):
        (parent,) = [
            e["subject"]
            for e in g.edges
            if e["predicate"] == "has_rule" and e["object"] == src
        ]
        role = "boundary" if "shape" in keys else "continuous"
        dest = src + "_" + role
        require(dest not in g.nodes and keys and len(set(keys)) == len(keys), "split")
        origin = g.nodes[src]
        m = origin["mechanics"]
        require(origin["semantics"]["area_fields"] == sorted(m), "incomplete owner")
        fields = {k: m.pop(k) for k in keys}
        require(m, "empty source")
        origin["semantics"]["area_fields"] = sorted(m)
        g.nodes[dest] = dict(
            id=dest,
            type="Rule",
            mechanics=fields,
            semantics=dict(
                recipient="area", occurrence=role, area_fields=sorted(fields)
            ),
        )
        # Retain links and support on the existing owner. The new owner cites
        # the same primary evidence and context, never another spell's.
        links = [
            dict(e, subject=dest)
            for e in g.edges
            if e["subject"] == src
            and e["predicate"] in ("supported_by", "uses_concept")
        ]
        g.edges.extend(links)
        g.edges.append(dict(subject=parent, predicate="has_rule", object=dest))
        moved[parent] = dest
    require(len(moved) == len(proposals) == 12, "transfer cohort")
    return moved


def publish(stage):
    base = gate.load(BASE)
    gold = BASE.with_suffix(".gold")
    src = gate.load(gold)["graph"]["sources"]
    g, u = read_gold(gold.read_bytes(), base["graph"])
    control = gate.load(HERE / "control.json")
    apply(g, control)
    overlays = [*src["overlays"], digest(canonical(control))]
    moved = {}
    if stage == "transfer":
        data = gate.load(HERE / "transfer.json")
        moved = separate(g, data)
        overlays.append(digest(canonical(data)))
    raw = project_gold(g, u, release=src["release"], overlays=overlays)
    graph, text = read_gold(raw, digest(raw))
    require(text == u and g.evidence == graph.evidence, "source drift")
    return graph, text, raw, moved


def regression(g, u, rows, ids, other, p):
    previous = gate.load(BASE)
    before = gate.load(old.BASE)
    fresh = set(before["new"])
    options = old.prior.timing(g, u, sorted(ids))
    require(
        {
            k: sorted(v["activation"]) if isinstance(v, dict) else v
            for k, v in options.items()
        }
        == before["modes"],
        "timing",
    )
    cases, timing, counts = old.exercise(
        p, rows, other, ids, options, fresh, "transfer"
    )
    require(
        cases == before["cases"]
        and timing == before["timing_cases"]
        and counts == previous["prior_cases"],
        "area drift",
    )
    suites = gate.load(old.HERE / "controls.json") | gate.load(
        old.HERE / "additional-cases.json"
    )
    count = counts["relabeled"] + counts["timing_cases"]
    for k, record in previous["new"].items():
        prog = rows[k]["program"]
        after = old.check(
            p, k, prog, ids[k], other[ids[k]]["program"], old.cases(prog, suites[k])
        )
        require(after | dict(program=rows[k]["sha256"]) == record, "wall drift")
        count += after["relabeled"]
    return count


def adversaries(graph, u, k):
    view = indexed(with_locations(graph))
    total = 0

    def reject():
        nonlocal total
        try:
            areas.lower(view, k, u)
        except Review:
            total += 1
        else:
            raise AssertionError("accepted conflicting obligation")

    for owner in sorted(view.links(k, "has_rule")):
        node = view.nodes[owner]
        for name, bad in [
            ("extra_consequence", True),
            ("base_slot", 8),
            ("unknown_policy", "drop"),
        ]:
            candidate = deepcopy(node)
            candidate["mechanics"][name] = bad
            candidate["semantics"]["area_fields"] = sorted(candidate["mechanics"])
            view.nodes[owner] = candidate
            reject()
        view.nodes[owner] = node
    policy = view.nodes["light_obscured_perception"]
    for field in policy["mechanics"]:
        bad = deepcopy(policy)
        del bad["mechanics"][field]
        view.nodes["light_obscured_perception"] = bad
        reject()
    view.nodes["light_obscured_perception"] = policy
    return total


def run(stage, out):
    prior = gate.load(BASE.with_suffix(".compiled"))
    suites = gate.load(HERE / "control-cases.json")
    (k,) = suites
    g, u, raw, moved = publish(stage)
    rows, stops = compile_all(g, u)
    require(len(stops) == 339 and stops.keys() == prior["stops"].keys(), "denominator")
    require(k in rows, "control held " + str(stops[k]))
    require(rows.keys() == prior["rows"].keys() | {k} and len(rows) == 79, "programs")
    for name in sorted(stops.keys() - {k}):
        require(stops[name] == prior["stops"][name], "refusal changed " + name)
    for name, v in prior["rows"].items():
        now = rows[name]
        require(
            canonical(now["program"]) == canonical(v["program"])
            and now["sha256"] == v["sha256"],
            "changed program " + name,
        )
        if name in moved:
            owner = moved[name]
            require(any(owner in x["proof"] for x in now["proof"]), "unread transfer")
            for a, b in zip(v["proof"], now["proof"], strict=True):
                require(
                    all(b["proof"].get(o) == proof for o, proof in a["proof"].items())
                    and all(tuple(e) in b["edges"] for e in a["edges"]),
                    "lost proof " + name,
                )
        else:
            require(canonical(now) == canonical(v), "changed proof " + name)
    ids, alias = opaque(g, sorted(stops))
    other, _ = compile_all(alias, u)
    expected = renamed(Slice({n: r["program"] for n, r in rows.items()}, [], {}), ids)
    require(
        canonical(expected.nodes)
        == canonical({n: r["program"] for n, r in other.items()}),
        "identity",
    )
    p = dict(probe=PROBE, bundle=old.BUNDLE)
    count = regression(g, u, rows, ids, other, p)
    prog = rows[k]["program"]
    require(
        not prog["held"]
        and prog["duration"] == {"rounds": 100, "concentration": True}
        and prog["feet"] == 300,
        "lifetime",
    )
    record = old.check(
        p, k, prog, ids[k], other[ids[k]]["program"], old.cases(prog, suites[k])
    )
    require(record["accepted"] >= 10 and record["refused"] >= 20, "cases")
    area_keys = {n for n, r in rows.items() if "area" in r["program"]["ports"]}
    require(len(area_keys) == 13 and moved.keys() <= area_keys - {k}, "cohort")
    negative = old.prior.check_graph(g, u, area_keys) + adversaries(g, u, k)
    report = dict(
        graph=digest(raw),
        roots=len(stops),
        records=len(rows),
        prior_cases=count,
        mutations=negative,
        transferred=sorted(moved),
        new={k: record | dict(program=rows[k]["sha256"])},
    )
    if stage == "transfer":
        require(report["new"] == gate.load(Q / "control17")["new"], "changed control")
    old.write(out.with_suffix(".gold"), raw)
    old.write(out.with_suffix(".compiled"), canonical(dict(rows=rows, stops=stops)))
    old.write(out, canonical(report))
    return dict(
        roots=len(stops),
        protected=len(prior["rows"]),
        opaque=len(other),
        accepted=record["accepted"],
        refused=record["refused"],
        cases=count,
        mutations=negative,
        transfer=len(moved),
    )


def main():
    stage = sys.argv[1]
    require(stage in ("control", "transfer"), "stage")
    frozen = pins(stage)

    def construct():
        result = run(stage, Path(sys.argv[2]))
        require(frozen == pins(stage), "drift")
        return result

    with gate.experiment(
        FAMILY + stage,
        HERE / (stage + "-plan.json"),
        BASE if stage == "control" else Q / "control17",
        settings(stage, frozen),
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


if __name__ == "__main__":
    main()
