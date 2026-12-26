"""H4 structural conformance and parity. No inference and no runtime publication."""

import json
import os
import sys
from collections import defaultdict
from pathlib import Path

from scripts.composition_study import CONTROLS, add_roles, source
from scripts.compose_cases import replay
from scripts.projection_probe import indexed
from semantic_graph import publish, reopen, pin
from semantic_graph.dungeonmind import verify_records
from semantic_lifting.compose import lower
from semantic_lifting.gold_space import project_gold, read_gold, TRIPLE
from semantic_lifting.reviewed import canonical, require

HERE = (
    Path(__file__).resolve().parents[1]
    / "evals/semantic_lifting/srd_effects/composition/foundation"
)


def world_check(path):
    fixture = json.loads(path.read_bytes())
    raw = publish(fixture, profile="buddy.fixture/v1")
    args = dict(
        expected=pin(raw),
        space="space:buddy-shaped",
        domain="dungeonbuddy.world",
        profile="buddy.fixture/v1",
    )
    # Full fixture authorization is confined to this pinned public test artifact.
    restored = reopen(raw, **args, admit=lambda a: True)
    require(restored == fixture, "World loss")
    try:
        reopen(
            raw,
            **args,
            admit=lambda a: (
                "dungeonbuddy.visibility:gm"
                not in a["metadata"]["visibility"]["labels"]
            ),
        )
    except ValueError as e:
        require(str(e) == "unavailable revision", "unexpected denial")
    else:
        raise AssertionError("partial World authorized")
    return verify_records(restored, audience=False)


def compile_revision(raw, expected):
    # Deliberately no archive, baseline or overlay arguments.
    graph, units = read_gold(raw, expected, verify=verify_records)
    view = indexed(graph)
    rows = {k: lower(view, k, units) for k in sorted(CONTROLS)}
    return rows, graph, units


def construct(paths, frozen, out):
    world = world_check(paths["world"])
    graph, units = source(paths)
    graph = add_roles(
        graph, json.loads(paths["overlay"].read_bytes()), paths["archive"]
    )
    triples = defaultdict(set)
    extra = json.loads(paths["reaction"].read_bytes())["edges"]
    count = len(graph.edges) - len(extra)
    require(graph.edges[count:] == extra, "overlay order")
    for edge in graph.edges[:count]:
        t = tuple(edge[k] for k in sorted(TRIPLE))
        triples[t].add(canonical(edge))
    parallel = sum(len(v) > 1 for v in triples.values())
    require(
        (len(graph.nodes), count, parallel) == (5579, 28372, 32),
        "native census",
    )
    data = project_gold(
        graph,
        units,
        release=frozen["archive"],
        overlays=[frozen["reaction"], frozen["overlay"]],
    )
    revision = pin(data)
    with out.open("xb") as f:
        f.write(data)
    rows, recovered, recovered_units = compile_revision(out.read_bytes(), revision)
    require(recovered == graph and recovered_units == units, "graph loss")
    # The source edition includes page-only references. An unknown source must not pass.
    try:
        read_gold(data + b" ", revision)
    except ValueError as e:
        require(str(e) == "revision", "wrong refusal")
    else:
        raise AssertionError("changed revision accepted")
    expected = json.loads(paths["baseline"].read_bytes())["controls"]
    require(canonical(rows) == canonical(expected), "program or proof drift")
    checks = replay(rows)
    require(checks == 42, "replay coverage")
    print("revision", revision)
    return dict(
        world=world,
        controls=len(rows),
        nodes=len(graph.nodes),
        edges=count,
        parallel=parallel,
        blocked=2,
        replays=checks,
    )


def main():
    om = Path(os.environ["DUNGEON_RESEARCH_ROOT"])
    sys.path.insert(0, str(om))
    from Research.preflight import gate

    archive, baseline = map(Path, sys.argv[1:3])
    root = om / "Docs/Plans/RulesGraph"
    paths = dict(
        archive=archive,
        baseline=baseline,
        reaction=root / "srd-reaction-eligibility.json",
        overlay=root / "srd-composition.json",
        protocol=om / "Research/preflight/srd-foundation.md",
        world=Path(os.environ["DM_SOURCE"])
        / "tests/fixtures/vnext/buddy_shaped_admission_v1.json",
        runtime=Path(os.environ["COMPOSE_BIN"]),
    )

    def snapshot():
        return {k: gate.digest(p) for k, p in paths.items()}

    frozen = snapshot()

    def run():
        counts = construct(paths, frozen, Path(sys.argv[3]))
        require(frozen == snapshot(), "input drift")
        return counts

    with gate.experiment(
        "srd-foundation",
        HERE / "plan.json",
        archive,
        dict(controls="composition", representation="shared"),
        frozen,
        check=len(sys.argv) == 3,
        construct=run,
    ) as receipt:
        if receipt:
            print(receipt.stem, gate.load(receipt)["measurements"])


if __name__ == "__main__":
    main()
