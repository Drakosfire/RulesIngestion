"""Paired offline H4 comparison. Only reopened revisions reach the compiler."""

import json
import os
import sys
from pathlib import Path

from scripts import grant_transfer as previous
from scripts.compose_cases import replay
from scripts.composition_study import CONTROLS
from scripts.grant_cases import exercise as invisible
from scripts.lifecycle_build import renamed
from scripts.projection_probe import indexed
from scripts.save_grant_cases import exercise
from semantic_lifting.compose import lower
from semantic_lifting.derived_ac import extend
from semantic_lifting.gold_space import project_gold, read_gold
from semantic_lifting.reviewed import canonical, digest, require, Review
from semantic_lifting.srd_program import Slice

FAMILY = "srd-save-grants"
KEY = "spell_blindness_deafness"
SIGHT = "blinded"
HEARING = "glossary_deafened"
PLAN = previous.HERE / "save_grants.json"


def inputs(om):
    folder = om / "Docs/Plans/RulesGraph"
    return dict(
        protocol=om / "Research/preflight/srd-save-grants.md",
        prior=folder / "srd-grant-transfer.json",
        sight=folder / "srd-save-condition.json",
        delta=folder / "srd-save-grants.json",
    )


def frozen(gate, om, revision, baseline, reference):
    facts = previous.snapshot(gate, om, revision, baseline)
    facts.update({k: gate.digest(v) for k, v in inputs(om).items()})
    facts["reference"] = gate.digest(reference)
    return facts


def refuse(graph, units):
    try:
        lower(indexed(graph), KEY, units)
    except Review as e:
        return str(e)
    raise AssertionError("accepted incomplete graph")


def omissions(g, delta):
    for item in delta["nodes"] + [
        {"id": delta["imports"][0], "cannot_see": True, "automatic_failure": True}
    ]:
        k = item["id"]
        for f in item.keys() - {"id"}:
            yield Slice(
                {**g.nodes, k: {a: b for a, b in g.nodes[k].items() if a != f}},
                g.edges,
                g.evidence,
            )
    for edge in g.edges:
        if edge.get("role") in {
            "condition_definition",
            "caster_chosen_condition",
        } and edge["subject"] in {SIGHT, HEARING, KEY + "_effect"}:
            yield Slice(g.nodes, [e for e in g.edges if e != edge], g.evidence)
    k = KEY + "_effect"
    for extra in (
        dict(unknown=True),
        dict(success_ends_on_target=False),
        dict(choices=["Blinded"]),
    ):
        node = dict(g.nodes[k], mechanics=dict(g.nodes[k]["mechanics"], **extra))
        yield Slice({**g.nodes, k: node}, g.edges, g.evidence)
    yield Slice(
        g.nodes,
        [*g.edges, dict(subject="other", predicate="has_rule", object=k)],
        g.evidence,
    )
    yield Slice(
        g.nodes,
        [
            e
            for e in g.edges
            if not (e["subject"] == k and e["predicate"] == "supported_by")
        ],
        g.evidence,
    )


def compare(gate, om, revision, baseline, reference, pins):
    raw = revision.read_bytes()
    g, units = read_gold(raw, pins["revision"])
    meta = json.loads(raw)["graph"]["sources"]
    files = inputs(om)
    prior = gate.load(files["prior"])
    patch = gate.load(files["delta"])
    require(patch["parent"] == prior["parent"] == pins["revision"], "source parent")
    ref = gate.load(reference)
    old = gate.load(baseline)["controls"]

    def reopen(view, changes):
        data = project_gold(
            view, units, release=meta["release"], overlays=[*meta["overlays"], *changes]
        )
        candidate, text = read_gold(data, digest(data))
        view = indexed(candidate)
        rows = {k: lower(view, k, text) for k in sorted(CONTROLS)}
        last = lower(view, previous.KEY, text)
        require(
            canonical(rows) == canonical(old)
            and canonical(last) == canonical(ref["row"]),
            "artifact drift",
        )
        require(
            replay(rows) == 42 and invisible(previous.KEY, last["program"]) == 21,
            "control regression",
        )
        return candidate, text, digest(data)

    prior_graph = extend(
        g, dict(nodes=[dict(id=prior["owner"], semantics=prior["semantics"])], edges=[])
    )
    a, text, parent = reopen(prior_graph, [pins["prior"]])
    require(
        parent == ref["revision"] and refuse(a, text) == "incomplete ownership",
        "baseline",
    )
    imports = [
        n for n in gate.load(files["sight"])["nodes"] if n["id"] in patch["imports"]
    ]
    require(len(imports) == len(patch["imports"]) == 1, "definition import")
    updated = extend(a, dict(nodes=patch["nodes"] + imports, edges=patch["edges"]))
    b, text, after = reopen(updated, [pins["prior"], pins["sight"], pins["delta"]])
    row = lower(indexed(b), KEY, text)
    result = exercise(KEY, row["program"], SIGHT, HEARING)
    names = {
        k: "x" + str(i)
        for i, k in enumerate(
            [
                KEY,
                KEY + "_effect",
                KEY + "_upcast",
                SIGHT,
                HEARING,
                "glossary_blinded_effect",
                "glossary_deafened_effect",
            ]
        )
    }
    alias = lower(indexed(renamed(b, names)), names[KEY], text)
    require(
        exercise(names[KEY], alias["program"], names[SIGHT], names[HEARING]) == result,
        "identity coupling",
    )
    negative = sorted(refuse(bad, text) for bad in omissions(b, patch))
    require(len(negative) >= 15, "missing negative checks")
    return dict(before=parent, after=after, row=row, negative=negative, cases=result)


def main():
    om = Path(os.environ["DUNGEON_RESEARCH_ROOT"])
    sys.path.insert(0, str(om))
    from Research.preflight import gate

    args = [gate, om, *map(Path, sys.argv[1:4])]
    pins = frozen(*args)

    def run():
        result = compare(*args, pins)
        require(pins == frozen(*args), "changed inputs")
        with Path(sys.argv[4]).open("xb") as f:
            f.write(canonical(result))
        return dict(
            controls=6,
            replays_per_arm=63,
            baseline_hold=1,
            opaque=1,
            negative=len(result["negative"]),
            **result["cases"],
        )

    with gate.experiment(
        FAMILY,
        PLAN,
        args[2],
        {"bindings": pins["delta"]},
        pins,
        check=len(sys.argv) == 4,
        construct=run,
    ) as receipt:
        if receipt:
            print(receipt.stem, gate.load(receipt)["measurements"])


if __name__ == "__main__":
    main()
