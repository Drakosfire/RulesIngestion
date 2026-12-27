"""Distinguish unrelated references from true ownership without editing readers."""

import os
import sys
from pathlib import Path
from . import run
from .overlay import assign
from semantic_lifting.common_program import compile_all
from semantic_lifting.gold_space import project_gold, read_gold
from semantic_lifting.reviewed import canonical, digest, require
from semantic_lifting.srd_program import Slice

HERE = run.HERE
FAMILY = "h4-held-check"


def partition(keys, owners, edges):
    parent = {o: k for k, group in owners.items() for o in group}
    near = {k: set() for k in keys}
    for e in edges:
        a, b = parent.get(e["subject"]), e["object"]
        if e["predicate"] == "uses_concept" and a in keys and b in keys and a != b:
            near[a].add(b)
            near[b].add(a)
    groups = []
    for k in sorted(keys):
        for batch in groups:
            if batch.isdisjoint(near[k]):
                batch.add(k)
                break
        else:
            groups.append({k})
    return groups


def amend(g, owners, edits):
    nodes = g.nodes.copy()
    edges = g.edges.copy()
    for key, patch in edits.items():
        owner = patch["owner"]
        require(owner in owners[key], "edit crosses owners")
        node = nodes[owner]
        if "rounding" in patch:
            role = patch["rounding"]
            require(node["mechanics"]["success_divisor"] == 2, "fraction")
            # Preserve any earlier edge. Only qualify the additional context.
            if "rounding_role" in node["semantics"]:
                require(
                    node["semantics"]["rounding_role"]
                    == "successful_save_damage_rounding_context",
                    "rounding",
                )
            node = dict(node, semantics=dict(node["semantics"], rounding_role=role))
            edge = dict(
                subject=owner,
                predicate="uses_concept",
                object="fraction_round_down",
                role=role,
            )
            if edge not in edges:
                edges.append(edge)
        else:
            require("attack_count" not in node, "duplicate attack count")
            node = dict(node, attack_count=1)
            edges.append(
                dict(
                    subject=owner,
                    predicate="uses_concept",
                    object="multi_cantrip_scaling",
                    role="character_level_scaling",
                )
            )
        if "fields" in patch:
            node = assign(node, "mechanics", patch["fields"])
        nodes[owner] = node
    return Slice(nodes, edges, g.evidence)


def trial(g, units, src, prior, keys, tag):
    raw = project_gold(
        g,
        units,
        release=src["release"],
        overlays=[*src["overlays"], digest(canonical(tag))],
    )
    graph, text = read_gold(raw, digest(raw))
    outputs, stops = compile_all(graph, text)
    require(
        canonical(outputs) == canonical(prior) and len(stops) == 339,
        "changed output needs review",
    )
    result = {}
    for key in keys:
        why = [v for k, v in stops[key].items() if k.startswith("semantic_lifting.")]
        require(len(why) == 1, "reader")
        result[key] = why[0]
    return digest(raw), result


def diagnose(path, baseline):
    doc = run.json.loads(baseline.read_bytes())["arms"]["full"]
    raw = path.read_bytes()
    g, units = read_gold(raw, doc["revision"])
    src = run.json.loads(raw)["graph"]["sources"]
    prior, stops = compile_all(g, units)
    original = run.json.loads(
        Path(os.environ["U"], "h4-common-rebuild-17").read_bytes()
    )
    base, original_units = read_gold(
        run.common_study.locations()["revision"].read_bytes(), run.REVISION
    )
    ref, old = compile_all(base, original_units)
    complete = run.inventory()[0]
    require(
        digest(
            canonical(
                dict(
                    revision=run.REVISION,
                    rows=ref,
                    holds={k: v for k, v in old.items() if k not in complete},
                )
            )
        )
        == original["programs"]
        and canonical(ref) == canonical(prior),
        "protected",
    )
    rows = doc["observations"]
    owners = {k: set(r["owners"]) for k, r in rows.items()}
    reasons = {k: r["errors"][r["readers"][0]] for k, r in rows.items()}
    require(all(stops[k] == r["errors"] for k, r in rows.items()), "stale stops")
    targets = {k for k, v in reasons.items() if v == "incomplete ownership"}
    edits = run.json.loads((HERE / "damage.json").read_bytes())
    require(
        len(targets) == 31
        and len(edits) == 6
        and edits.keys()
        == {k for k, v in reasons.items() if "rounding" in v or v == "attack growth"},
        "population",
    )
    batches = partition(targets, owners, g.edges)
    isolated = {}
    revisions = []
    for batch in batches:
        nodes = g.nodes.copy()
        for k in owners.keys() - batch:
            for o in owners[k]:
                nodes[o] = {f: v for f, v in nodes[o].items() if f != "semantics"}
        sha, replies = trial(
            Slice(nodes, g.edges, g.evidence), units, src, prior, batch, sorted(batch)
        )
        isolated.update(replies)
        revisions.append(sha)
    sha, damage = trial(amend(g, owners, edits), units, src, prior, edits, edits)
    require(isolated.keys() == targets, "missing group")
    return dict(isolated=isolated, damage=damage, groups=revisions, amended=sha)


def pins(gate, inputs):
    p = run.freeze(gate, run.common_study.locations())
    require(p == gate.load(HERE / "plan.json")["freeze"], "changed comparison")
    return {
        **p,
        **{
            f.name: gate.digest(f)
            for f in (
                HERE / "damage.json",
                Path(__file__),
                Path(os.environ["OM"]) / "Research/preflight/srd-held-check.md",
            )
        },
        "candidate": gate.digest(inputs),
    }


def main():
    sys.path.insert(0, os.environ["OM"])
    from Research.preflight import gate

    root = Path(sys.argv[1])
    path = root.with_suffix(".full.gold")
    frozen = pins(gate, path)
    data = {}

    def construct():
        data.update(diagnose(path, root))
        require(frozen == pins(gate, path), "input drift")
        return {k: len(data[k]) for k in ("isolated", "damage", "groups")}

    with gate.experiment(
        FAMILY,
        HERE / "check.json",
        root,
        {"relationships": "isolation"},
        frozen,
        check=len(sys.argv) == 2,
        construct=construct,
    ) as receipt:
        if receipt:
            run.write(Path(sys.argv[2]), canonical(data))
            print(receipt.stem, digest(canonical(data)), data)


if __name__ == "__main__":
    main()
