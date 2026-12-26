"""Offline H4 admission. No rule text or score label enters execution."""

import csv
import json
import os
import sys
from pathlib import Path

from mechanical_definitions.touch_export import joined
from scripts.h4_transfer import descriptor
from scripts.lifecycle_build import renamed
from scripts.projection_probe import indexed
from semantic_lifting.compose import lower
from semantic_lifting.decision_graph import project
from semantic_lifting.derived_ac import extend
from semantic_lifting.reviewed import canonical, digest, require, Review
from semantic_lifting.srd_program import Slice

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "evals/semantic_lifting/srd_effects"
HERE = DATA / "composition"


def inputs(om, archive, baseline):
    tables = DATA / "spell_coverage/results"
    return dict(
        archive=archive,
        baseline=baseline,
        inventory=tables / "current.csv",
        cohort=tables / "closure.csv",
        protocol=om / "Research/preflight/srd-composition.md",
        reaction=om / "Docs/Plans/RulesGraph/srd-reaction-eligibility.json",
    )


CONTROLS = set(
    "spell_spare_the_dying spell_ice_knife spell_death_ward spell_greater_invisibility spell_hellish_rebuke".split()
)


def provenance(paths):
    current = {
        r["spell"]: r["status"]
        for r in csv.DictReader(paths["inventory"].read_text().splitlines())
    }
    prior = json.loads(paths["baseline"].read_bytes())
    hashes = {k: v for k, v in prior["retained"].items() if v}
    hashes.update({k: digest(canonical(v)) for k, v in prior["routes"].items()})
    require(
        len(current) == 339 and len(hashes) == 46 and all(hashes.values()), "portfolio"
    )
    for group, keys in [
        ("constructed", hashes),
        ("held", prior["held"]),
        ("partial", prior["partial"]),
    ]:
        require(
            set(keys) == {k for k, v in current.items() if v == group},
            "control drift " + group,
        )
    group = {
        r["spell"]
        for r in csv.DictReader(paths["cohort"].read_text().splitlines())
        if r["review"] == "composition"
    }
    require(len(group) == 41 and CONTROLS <= group <= set(prior["held"]), "cohort")
    return current, hashes, group - CONTROLS


def source(paths):
    raw = paths["archive"].read_bytes()
    graph, _ = project(raw, descriptor(raw))
    graph = extend(graph, json.loads(paths["reaction"].read_bytes()))
    return graph, joined(paths["archive"])


def add_roles(graph, patch, archive):
    require(
        patch["version"] == 1 and patch["archive"] == digest(archive.read_bytes()),
        "edition",
    )
    return extend(
        graph,
        dict(
            nodes=[dict(id=k, semantics=v) for k, v in patch["semantics"].items()],
            edges=[],
        ),
    )


def negative(graph, key, units):
    try:
        lower(graph, key, units)
    except Review:
        return 1
    raise AssertionError("unexpected admission " + key)


def qualify(paths, patch):
    current, hashes, rest = provenance(paths)
    graph, units = source(paths)
    roots = {k for k, v in graph.nodes.items() if v.get("kind") == "Spell"}
    require(roots == set(current), "roots")
    baseline = indexed(graph)
    for k in CONTROLS:
        negative(baseline, k, units)
    graph = add_roles(graph, patch, paths["archive"])
    g = indexed(graph)
    owners = {k for k, n in graph.nodes.items() if "semantics" in n}
    found = {k for k in roots if g.links(k, "has_rule") & owners}
    require(found == CONTROLS, "ownership")
    rows = {k: lower(g, k, units) for k in sorted(found)}
    names = {k: f"opaque_{i}" for i, k in enumerate(sorted(roots | owners))}
    alias = indexed(renamed(graph, names))
    negatives = 0
    for k, row in rows.items():
        other = lower(alias, names[k], units)
        require(row["program"] == other["program"], "identity dependency")
        for dropped in g.links(k, "has_rule"):
            bad = Slice(g.nodes, g.edges, g.evidence)
            bad.links = lambda subject, predicate, role=None, k=k, dropped=dropped: (
                (g.links(subject, predicate, role) - {dropped})
                if subject == k and predicate == "has_rule"
                else g.links(subject, predicate, role)
            )
            negatives += negative(bad, k, units)
        for node in sorted(owners & row["proof"].keys()):
            for attr in g.nodes[node]["semantics"]:
                terms = dict(g.nodes[node]["semantics"])
                del terms[attr]
                altered = dict(g.nodes[node], semantics=terms)
                bad = Slice({**g.nodes, node: altered}, g.edges, g.evidence)
                bad.links = g.links
                negatives += negative(bad, k, units)
        bad = Slice(g.nodes, g.edges, g.evidence)
        bad.links = lambda subject, predicate, role=None, k=k: (
            (g.links(subject, predicate, role) | {"unknown"})
            if subject == k and predicate == "has_rule"
            else g.links(subject, predicate, role)
        )
        negatives += negative(bad, k, units)
    return dict(prior=hashes, controls=rows, candidates=sorted(rest)), dict(
        roots=len(roots),
        prior=len(hashes),
        controls=len(rows),
        opaque=len(rows),
        negative=negatives,
    )


def main():
    om = Path(os.environ["DUNGEON_RESEARCH_ROOT"])
    sys.path.insert(0, str(om))
    from Research.preflight import gate

    archive, baseline = map(Path, sys.argv[1:3])
    paths = inputs(om, archive, baseline)
    frozen = {k: gate.digest(v) for k, v in paths.items()}

    def construct():
        patch = json.loads(
            (om / "Docs/Plans/RulesGraph/srd-composition.json").read_bytes()
        )
        result, counts = qualify(paths, patch)
        from scripts.compose_cases import replay

        counts["replays"] = replay(result["controls"])
        require(frozen == {k: gate.digest(v) for k, v in paths.items()}, "input drift")
        with Path(sys.argv[3]).open("xb") as f:
            f.write(canonical(result))
        return counts

    with gate.experiment(
        "srd-composition",
        HERE / "plan.json",
        archive,
        {"portfolio": "ac", "composition": "controls"},
        frozen,
        check=len(sys.argv) == 3,
        construct=construct,
    ) as receipt:
        if receipt:
            print(receipt.stem, json.loads(receipt.read_bytes())["measurements"])


if __name__ == "__main__":
    main()
