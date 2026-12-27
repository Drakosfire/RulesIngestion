"""Frozen H4 comparison. Only reopened source revisions reach the compiler."""

import json
import os
import sys
from pathlib import Path

from scripts import save_grant_transfer as prior, linked_cases as oracle
from scripts.lifecycle_build import renamed
from scripts.projection_probe import indexed
from semantic_lifting.compose import lower
from semantic_lifting.derived_ac import extend
from semantic_lifting.gold_space import project_gold, read_gold
from semantic_lifting.reviewed import canonical, digest, require, Review
from semantic_lifting.srd_program import Slice

FAMILY = "srd-linked-outcomes-v4"
PLAN = prior.PLAN.with_name("linked.json")
PAIR = (oracle.SUN, oracle.ILLUSION)
BASE = (oracle.COLOR, oracle.CIRCLE)


def inputs(om):
    folder = om / "Docs/Plans/RulesGraph"
    return dict(
        design=om / "Research/preflight/srd-linked-outcomes.md",
        controls=folder / "srd-linked-controls.json",
        treatment=folder / "srd-linked-transfer.json",
    )


def frozen(gate, om, revision, baseline, reference):
    pins = prior.frozen(gate, om, revision, baseline, reference)
    pins.update({k: gate.digest(v) for k, v in inputs(om).items()})
    re = Path(os.environ["RE"])
    paths = [*re.glob("src/**/*.rs"), re / "Cargo.lock", re / "Cargo.toml"]
    pins["engine"] = digest(
        canonical({str(p.relative_to(re)): gate.digest(p) for p in paths})
    )
    return pins


def with_locations(graph):
    """Keep co-cited PDF locators only when every owner has verified text there."""
    from collections import defaultdict
    import re

    pages = defaultdict(set)
    owners = defaultdict(set)
    for e in graph.edges:
        if e["predicate"] != "supported_by":
            continue
        k = e["object"]
        if k in graph.evidence:
            pages[e["subject"]].add(graph.evidence[k]["pdf_page"])
        elif k.startswith("pdf:"):
            owners[k].add(e["subject"])
    refs = graph.evidence.copy()
    for locator, subjects in owners.items():
        m = re.fullmatch(r"pdf:[0-9a-f]{64}:([1-9][0-9]*):[0-9a-f]{64}", locator)
        if m and all(int(m[1]) in pages[k] for k in subjects):
            refs[locator] = dict(locator=locator, pdf_page=int(m[1]))
    return Slice(graph.nodes, graph.edges, refs)


def refuse(g, key, units, partial=False):
    try:
        lower(indexed(g), key, units, components_only=partial)
    except Review as e:
        return str(e)
    raise AssertionError("accepted " + key)


def negatives(g, units, delta):
    errors = []
    for node in delta["nodes"]:
        owner = node["id"]
        key = next(
            e["subject"]
            for e in g.edges
            if e["predicate"] == "has_rule" and e["object"] == owner
        )
        roles = node["semantics"]
        for field in sorted(roles):
            terms = {k: v for k, v in roles.items() if k != field}
            mod = dict(g.nodes[owner], semantics=terms)
            errors.append(
                refuse(
                    Slice({**g.nodes, owner: mod}, g.edges, g.evidence),
                    key,
                    units,
                    True,
                )
            )
        bad = dict(g.nodes[owner], semantics=dict(roles, unknown=True))
        errors.append(
            refuse(
                Slice({**g.nodes, owner: bad}, g.edges, g.evidence), key, units, True
            )
        )
        errors.append(
            refuse(
                Slice(
                    g.nodes,
                    [
                        *g.edges,
                        dict(subject="other", predicate="has_rule", object=owner),
                    ],
                    g.evidence,
                ),
                key,
                units,
                True,
            )
        )
    return sorted(errors)


def isolation(p):
    """Synthetic consumer removals, excluded from graph transfer counts."""
    from copy import deepcopy

    key = oracle.SUN
    q = oracle.request(key, 8, "sphere")
    q.update(components_only=True, damage=[2] * 12)

    def observe(remove):
        program = deepcopy(p)
        for port in remove:
            del program["steps"][0]["ports"][port]
        request = q.copy()
        if "pool" in remove:
            del request["damage"]
        return oracle.batch(key, program, dict(single=request), {}, True)[0]["single"]

    both = observe([])
    grant = observe(["pool"])
    damage = observe(["grant", "retry"])
    require(
        grant["active"] == both["active"]
        and not grant["impacts"]
        and not damage["active"]
        and damage["impacts"] == both["impacts"]
        and grant["applied"] == both["applied"],
        "consumer coupling",
    )
    return 2


def compare(gate, om, revision, baseline, reference, pins):
    history = prior.compare(gate, om, revision, baseline, reference, pins)
    files = prior.inputs(om)
    initial = gate.load(files["prior"])
    sensory = gate.load(files["delta"])
    imports = [
        n for n in gate.load(files["sight"])["nodes"] if n["id"] in sensory["imports"]
    ]
    raw = revision.read_bytes()
    g, units = read_gold(raw, pins["revision"])
    meta = json.loads(raw)["graph"]["sources"]
    g = extend(
        g,
        dict(
            nodes=[
                dict(id=initial["owner"], semantics=initial["semantics"]),
                *sensory["nodes"],
                *imports,
            ],
            edges=sensory["edges"],
        ),
    )
    changes = [*meta["overlays"], pins["prior"], pins["sight"], pins["delta"]]

    def publish(view):
        return project_gold(view, units, release=meta["release"], overlays=changes)

    parent = digest(publish(g))
    require(parent == history["after"], "wrong parent")
    ref = gate.load(reference)
    old = gate.load(baseline)["controls"]
    source = g
    reports = {}
    for stage in ("controls", "treatment"):
        delta = gate.load(inputs(om)[stage])
        require(delta["parent"] == parent, "review parent drift")
        changes.append(pins[stage])
        raw = publish(extend(source, delta))
        source, text = read_gold(raw, digest(raw))
        g = with_locations(source)
        view = indexed(g)
        rows = {k: lower(view, k, text) for k in sorted(prior.CONTROLS)}
        last = lower(view, prior.previous.KEY, text)
        choice = lower(view, prior.KEY, text)
        require(
            canonical(rows) == canonical(old)
            and canonical(last) == canonical(ref["row"])
            and canonical(choice) == canonical(history["row"]),
            "control drift",
        )
        require(
            prior.replay(rows) == 42
            and prior.invisible(prior.previous.KEY, last["program"]) == 21
            and prior.exercise(prior.KEY, choice["program"], prior.SIGHT, prior.HEARING)
            == history["cases"],
            "replay drift",
        )
        checks = sorted(prior.refuse(bad, text) for bad in prior.omissions(g, sensory))
        require(checks == history["negative"], "omissions drift")
        report = reports[stage] = dict(
            revision=digest(raw), negative=negatives(g, text, delta)
        )
        examples = BASE if stage == "controls" else (*BASE, *PAIR)
        if stage == "controls":
            report["before"] = [refuse(g, k, text, True) for k in PAIR]
            require(report["before"] == ["incomplete ownership"] * 2, "wrong baseline")
        else:
            report["full"] = refuse(g, oracle.SUN, text)
            require("dispel_spell_darkness" in report["full"], "unexpected full hold")
        identities = [
            *examples,
            *(k + "_effect" for k in examples),
            oracle.CIRCLE + "_upcast",
            oracle.ILLUSION + "_upcast",
            "blinded",
            "glossary_blinded_effect",
        ]
        for tag, names in (
            ("ordinary", {}),
            ("opaque", {k: "v" + str(i) for i, k in enumerate(identities)}),
        ):
            index = indexed(renamed(g, names)) if names else view
            rows = {
                names.get(k, k): lower(
                    index, names.get(k, k), text, components_only=k == oracle.SUN
                )
                for k in examples
            }
            programs = {k: r["program"] for k, r in rows.items()}
            summary = report[tag] = oracle.controls(names, programs)
            if not names:
                report["compiled"] = rows
            if stage == "treatment":
                sun, pk = [names.get(k, k) for k in PAIR]
                summary["sun"] = oracle.sunlight(
                    sun, programs[sun], names.get("blinded", "blinded")
                )
                summary["illusion"] = oracle.illusion(
                    pk,
                    programs[pk],
                    names.get(oracle.ILLUSION + "_effect", oracle.ILLUSION + "_effect"),
                )
                if not names:
                    report["isolation"] = isolation(programs[sun])
    a, b = reports.values()
    require(all(a["compiled"][k] == b["compiled"][k] for k in BASE), "control change")
    return dict(
        parent=parent,
        prior_cases=history["cases"],
        prior_negatives=len(history["negative"]),
        **reports,
    )


def main():
    om = Path(os.environ["DUNGEON_RESEARCH_ROOT"])
    sys.path.insert(0, str(om))
    from Research.preflight import gate

    args = [gate, om, *map(Path, sys.argv[1:4])]
    pins = frozen(*args)

    def run():
        result = compare(*args, pins)
        require(frozen(*args) == pins, "input drift")
        with Path(sys.argv[4]).open("xb") as f:
            f.write(canonical(result))
        a, b = result["controls"], result["treatment"]
        s = b["ordinary"]
        return dict(
            controls=7,
            replays_per_arm=63,
            baseline_hold=len(a["before"]),
            opaque=len(b["opaque"]),
            negative=len(a["negative"]) + len(b["negative"]),
            sun=s["sun"]["positive"],
            illusion=s["illusion"]["positive"],
            refusals=sum(v["negative"] for v in s.values()),
            isolation=b["isolation"],
            full_hold=int(bool(b["full"])),
        )

    with gate.experiment(
        FAMILY,
        PLAN,
        args[2],
        {"bindings": pins["treatment"]},
        pins,
        check=len(sys.argv) == 4,
        construct=run,
    ) as receipt:
        if receipt:
            print(receipt.stem, gate.load(receipt)["measurements"])


if __name__ == "__main__":
    main()
