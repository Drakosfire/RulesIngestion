"""One frozen compiler/evaluator comparison with a single graph intervention."""

import os
import sys
from pathlib import Path

from scripts.compose_cases import replay
from scripts.composition_study import CONTROLS
from scripts.foundation_study import HERE
from scripts.grant_cases import exercise
from scripts.lifecycle_build import renamed
from scripts.projection_probe import indexed
from semantic_lifting.compose import lower
from semantic_lifting.derived_ac import extend
from semantic_lifting.gold_space import project_gold, read_gold
from semantic_lifting.reviewed import canonical, digest, require, Review
from semantic_lifting.srd_program import Slice

ROOT = Path(__file__).resolve().parents[1]
KEY = "spell_invisibility"


def snapshot(gate, om, revision, baseline):
    files = dict(
        revision=revision,
        baseline=baseline,
        protocol=om / "Research/preflight/srd-foundation.md",
        runtime=Path(os.environ["COMPOSE_BIN"]),
    )
    for name in ("allocation", "subscriptions", "life"):
        files[name] = Path(os.environ["BB"]) / (name + ".json")
    frozen = {k: gate.digest(v) for k, v in files.items()}
    paths = [
        p
        for folder in ("semantic_graph", "semantic_lifting", "scripts")
        for p in (ROOT / folder).rglob("*.py")
        if "__pycache__" not in p.parts
    ]
    frozen["implementation"] = digest(
        canonical({str(p.relative_to(ROOT)): gate.digest(p) for p in paths})
    )
    return frozen


def refusal(g, units):
    try:
        lower(indexed(g), KEY, units)
    except Review as e:
        return str(e)
    raise AssertionError("incomplete input accepted")


def negatives(g, units, owner):
    def mutate(**attrs):
        node = dict(g.nodes[owner], **attrs)
        return Slice({**g.nodes, owner: node}, g.edges, g.evidence)

    for section in ("semantics", "mechanics"):
        for field in g.nodes[owner][section]:
            yield mutate(
                **{
                    section: {
                        k: v for k, v in g.nodes[owner][section].items() if k != field
                    }
                }
            )
    terms = g.nodes[owner]["mechanics"]
    for trigger in terms["end_events"]:
        yield mutate(
            mechanics=dict(
                terms, end_events=[v for v in terms["end_events"] if v != trigger]
            )
        )
    yield mutate(mechanics=dict(terms, extra_targets_per_slot=False))
    yield mutate(mechanics=dict(terms, base_slot=terms["base_slot"] + 1))
    yield mutate(mechanics=dict(terms, unknown=True))
    yield Slice(
        g.nodes,
        [*g.edges, dict(subject="other", predicate="has_rule", object=owner)],
        g.evidence,
    )
    for e in g.edges:
        if e["subject"] == owner and (
            e.get("role") == "target_condition"
            or e["object"] == "spell_higher_slot_level"
        ):
            yield Slice(g.nodes, [x for x in g.edges if x != e], g.evidence)
        if e["subject"] == owner and e["predicate"] == "supported_by":
            yield Slice(
                g.nodes,
                g.edges,
                {k: v for k, v in g.evidence.items() if k != e["object"]},
            )


def compare(gate, revision, baseline, patch_path, frozen, out):
    raw = revision.read_bytes()
    g, units = read_gold(raw, frozen["revision"])
    reference = gate.load(baseline)["controls"]

    def controls(graph, units):
        view = indexed(graph)
        rows = {k: lower(view, k, units) for k in sorted(CONTROLS)}
        require(
            canonical(rows) == canonical(reference) and replay(rows) == 42,
            "control regression",
        )

    controls(g, units)
    before = refusal(g, units)
    require(before == "incomplete ownership", "unexpected baseline")
    owner = indexed(g).links(KEY, "has_rule")
    patch = gate.load(patch_path)
    require(
        len(owner) == 1
        and set(patch) == {"owner", "semantics", "parent"}
        and owner == {patch["owner"]}
        and patch["parent"] == frozen["revision"],
        "graph change scope",
    )
    owner = patch["owner"]
    revised = extend(
        g, dict(nodes=[dict(id=owner, semantics=patch["semantics"])], edges=[])
    )
    import json

    source = json.loads(raw)["graph"]["sources"]
    delta = gate.digest(patch_path)
    data = project_gold(
        revised, units, release=source["release"], overlays=[*source["overlays"], delta]
    )
    candidate, units = read_gold(data, digest(data))
    controls(candidate, units)
    row = lower(indexed(candidate), KEY, units)
    failures = [refusal(bad, units) for bad in negatives(candidate, units, owner)]
    require(len(failures) >= 18, "mutation coverage")
    alias = renamed(candidate, {KEY: "opaque", owner: "effect"})
    other = lower(indexed(alias), "opaque", units)
    require(row["program"] == other["program"], "identity coupling")
    count = exercise(KEY, row["program"])
    require(count == exercise("opaque", other["program"]), "opaque execution")
    require(delta == gate.digest(patch_path), "changed treatment")
    with out.open("xb") as f:
        f.write(
            canonical(
                dict(
                    control=before,
                    overlay=delta,
                    revision=digest(data),
                    row=row,
                    negative=failures,
                    cases=count,
                )
            )
        )
    return dict(
        controls=len(CONTROLS),
        replays=42,
        holds=1,
        transfers=1,
        negative=len(failures),
        cases=count,
        opaque=1,
    )


def main():
    om = Path(os.environ["DUNGEON_RESEARCH_ROOT"])
    sys.path.insert(0, str(om))
    from Research.preflight import gate

    revision, baseline = map(Path, sys.argv[1:3])
    frozen = snapshot(gate, om, revision, baseline)

    def run():
        counts = compare(
            gate,
            revision,
            baseline,
            om / "Docs/Plans/RulesGraph/srd-grant-transfer.json",
            frozen,
            Path(sys.argv[3]),
        )
        require(frozen == snapshot(gate, om, revision, baseline), "changed input")
        return counts

    with gate.experiment(
        "srd-grant-transfer",
        HERE / "transfer.json",
        revision,
        dict(composition="clauses", roles="bound"),
        frozen,
        check=len(sys.argv) == 3,
        construct=run,
    ) as receipt:
        if receipt:
            print(receipt.stem, gate.load(receipt)["measurements"])


if __name__ == "__main__":
    main()
