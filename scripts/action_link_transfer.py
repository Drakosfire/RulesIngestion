"""Reopen both arms. Compare the same 339 identities and replay the compiled rows."""

import csv
import json
import os
import sys
from copy import deepcopy
from pathlib import Path
from scripts import action_link_cases as cases, linked_transfer as previous
from scripts.lifecycle_build import renamed
from scripts.projection_probe import indexed
from semantic_lifting.action_links import lower
from semantic_lifting.derived_ac import extend
from semantic_lifting.gold_space import project_gold, read_gold
from semantic_lifting.reviewed import canonical, digest, require, Review
from semantic_lifting.srd_program import Slice

FAMILY = "srd-attack-links"
PLAN = previous.PLAN.with_name("action_links.json")
CAT = PLAN.parents[2] / "spell_coverage/results"


def inputs(om):
    folder = om / "Docs/Plans/RulesGraph"
    return dict(
        design_attack=om / "Research/preflight/srd-attack-links.md",
        attacks=folder / "srd-attacks.json",
        modifier=folder / "srd-next-attack.json",
        entry=folder / "srd-action-controls.json",
        binding=folder / "srd-action-transfer.json",
        catalog=CAT / "composition.csv",
        closure=CAT / "closure.csv",
    )


def frozen(gate, om, revision, baseline, reference, linked):
    pins = previous.frozen(gate, om, revision, baseline, reference)
    pins.update({k: gate.digest(v) for k, v in inputs(om).items()})
    return dict(pins, linked=gate.digest(linked))


def foundation(gate, om, revision, pins):
    prior = previous.prior.inputs(om)
    files = previous.inputs(om)
    first, choices, terms = [gate.load(prior[k]) for k in ("prior", "delta", "sight")]
    raw = revision.read_bytes()
    g, units = read_gold(raw, pins["revision"])
    meta = json.loads(raw)["graph"]["sources"]
    nodes = [
        dict(id=first["owner"], semantics=first["semantics"]),
        *choices["nodes"],
        *[n for n in terms["nodes"] if n["id"] in choices["imports"]],
    ]
    g = extend(g, dict(nodes=nodes, edges=choices["edges"]))
    for name in ("controls", "treatment"):
        g = extend(g, gate.load(files[name]))
    overlays = [
        *meta["overlays"],
        *[pins[k] for k in ("prior", "sight", "delta", "controls", "treatment")],
    ]
    return g, units, meta["release"], overlays


def classify(g, units, ids):
    holds, rows = {}, {}
    view = indexed(g)
    for key in ids:
        try:
            rows[key] = lower(view, key, units)
        except Review as reason:
            holds[key] = str(reason)
    return rows, holds


def refusals(g, units, patch):
    key = cases.DRAIN
    e = patch["nodes"][0]["id"]

    def altered(node):
        return Slice({**g.nodes, e: node}, g.edges, g.evidence)

    variants = [
        Slice(g.nodes, [v for v in g.edges if v != edge], g.evidence)
        for edge in patch["edges"]
    ]
    for field in sorted(patch["nodes"][0].keys() - {"id"}):
        node = dict(g.nodes[e])
        del node[field]
        variants.append(altered(node))
    for field in sorted(g.nodes[e]["mechanics"]):
        node = deepcopy(g.nodes[e])
        del node["mechanics"][field]
        variants.append(altered(node))
    variants.extend(
        [
            altered(dict(g.nodes[e], recovery_basis="rolled")),
            altered(dict(g.nodes[e], hidden_effect=True)),
            Slice(
                g.nodes,
                [
                    v
                    for v in g.edges
                    if not (v["subject"] == e and v["predicate"] == "supported_by")
                ],
                g.evidence,
            ),
            Slice(
                g.nodes,
                [*g.edges, dict(subject="other", object=e, predicate="has_rule")],
                g.evidence,
            ),
        ]
    )
    errors = []
    for v in variants:
        _, held = classify(v, units, [key])
        require(key in held, "incomplete graph accepted " + str(len(errors)))
        errors.append(held[key])
    return errors


def compare(gate, om, revision, baseline, reference, linked, pins):
    retained = previous.compare(gate, om, revision, baseline, reference, pins)
    require(canonical(retained) == linked.read_bytes(), "linked outcome regression")
    parent = retained["treatment"]["revision"]
    files = inputs(om)
    catalog = {
        r["spell"]: r for r in csv.DictReader(files["catalog"].read_text().splitlines())
    }
    obligations = {
        r["spell"]: r for r in csv.DictReader(files["closure"].read_text().splitlines())
    }
    g, units, release, changes = foundation(gate, om, revision, pins)
    ids = sorted(k for k, node in g.nodes.items() if node.get("kind") == "Spell")
    require(
        len(ids) == 339
        and set(ids) == catalog.keys()
        and catalog[cases.DRAIN]["status"] == "held"
        and cases.DRAIN in obligations,
        "catalog mismatch",
    )

    def publish():
        return project_gold(g, units, release=release, overlays=changes)

    require(digest(publish()) == parent, "parent drift")
    for name in ("attacks", "modifier"):
        data = gate.load(files[name])
        g = extend(g, data)
        changes.append(pins[name])
    arms = {}
    compiled = {}
    for name in ("entry", "binding"):
        patch = gate.load(files[name])
        require(patch["parent"] == parent, "stale delta")
        g = extend(g, patch)
        changes.append(pins[name])
        raw = publish()
        g, text = read_gold(raw, digest(raw))
        view = previous.with_locations(g)
        rows, holds = classify(view, text, ids)
        required = set(cases.CONTROLS) | set(previous.BASE) | {previous.oracle.ILLUSION}
        if name == "binding":
            required.add(cases.DRAIN)
        require(
            required == rows.keys(),
            str({k: holds.get(k) for k in required - rows.keys()})
            + " extras "
            + str(sorted(rows.keys() - required)),
        )
        require("dispel_spell_darkness" in holds[previous.oracle.SUN], "missing hold")
        rows[previous.oracle.SUN] = lower(
            indexed(view), previous.oracle.SUN, text, components_only=True
        )
        programs = {k: row["program"] for k, row in rows.items()}
        arm = arms[name] = dict(
            graph=digest(raw),
            holds=holds,
            programs={k: v["sha256"] for k, v in rows.items()},
            controls=cases.attacks({}, programs),
            independent=cases.independent(programs),
        )
        # Reuse the entire save oracle against the new program representation.
        arm["saves"] = previous.oracle.controls({}, programs)
        arm["sun"] = previous.oracle.sunlight(
            previous.oracle.SUN, programs[previous.oracle.SUN], "blinded"
        )
        arm["illusion"] = previous.oracle.illusion(
            previous.oracle.ILLUSION,
            programs[previous.oracle.ILLUSION],
            previous.oracle.ILLUSION + "_effect",
        )
        compiled[name] = rows
        actions = sorted(
            set(cases.CONTROLS) | ({cases.DRAIN} if name == "binding" else set())
        )
        identities = sorted(
            set(actions)
            | {
                e["object"]
                for e in g.edges
                if e["subject"] in actions and e["predicate"] == "has_rule"
            }
        )
        aliases = {k: "q" + str(i) for i, k in enumerate(identities)}
        opaque = indexed(renamed(view, aliases))
        alt = {aliases[k]: lower(opaque, aliases[k], text)["program"] for k in actions}
        require(all(alt[aliases[k]] == programs[k] for k in actions), "name dependence")
        require(cases.attacks(aliases, alt) == arm["controls"], "opaque attack drift")
        if name == "binding":
            arm["negative"] = refusals(view, text, patch)
            arm["transfer"] = cases.drain(cases.DRAIN, programs[cases.DRAIN])
            require(
                cases.drain(aliases[cases.DRAIN], alt[aliases[cases.DRAIN]])
                == arm["transfer"],
                "opaque transfer",
            )
    left, right = arms.values()
    require(
        set(left["holds"]) - set(right["holds"]) == {cases.DRAIN}
        and all(left["holds"].get(k) == v for k, v in right["holds"].items()),
        "classification drift",
    )
    require(
        all(compiled["binding"][k] == row for k, row in compiled["entry"].items()),
        "program drift",
    )
    for k in ("controls", "saves", "sun", "illusion", "independent"):
        require(left[k] == right[k], "replay drift")
    return dict(parent=parent, arms=arms, transfer=compiled["binding"][cases.DRAIN])


def main():
    om = Path(os.environ["DUNGEON_RESEARCH_ROOT"])
    sys.path.insert(0, str(om))
    from Research.preflight import gate

    args = [gate, om, *map(Path, sys.argv[1:5])]
    pins = frozen(*args)

    def run():
        result = compare(*args, pins)
        require(pins == frozen(*args), "changed inputs")
        with Path(sys.argv[5]).open("xb") as f:
            f.write(canonical(result))
        b = result["arms"]["binding"]
        return dict(
            scanned=339,
            prior=1,
            controls=len(b["controls"]),
            save_controls=len(b["saves"]) + 2,
            synthetic=b["independent"],
            opaque=6,
            transfer=1,
            graph_refusals=len(b["negative"]),
            accepted=b["transfer"]["positive"],
            refused=b["transfer"]["negative"],
        )

    with gate.experiment(
        FAMILY,
        PLAN,
        args[2],
        {"bindings": pins["binding"]},
        pins,
        check=len(sys.argv) == 5,
        construct=run,
    ) as receipt:
        if receipt:
            print(receipt.stem, gate.load(receipt)["measurements"])


if __name__ == "__main__":
    main()
