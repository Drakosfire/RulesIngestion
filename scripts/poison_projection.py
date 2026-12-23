"""Gated paired portfolio comparison on a native additive graph revision."""

import argparse
import csv
import json
import os
import sys
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile, ZipInfo

from scripts import spell_projection as portfolio
from scripts.projection_probe import controls, discover, indexed, probe
from semantic_lifting.reviewed import canonical, digest, require
from semantic_lifting.srd_program import Slice

DATA = portfolio.DATA.parent / "poison_spray"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("archive", "fixture", "ref"):
        parser.add_argument(name, type=Path)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    om = Path(os.environ["OM"])
    sys.path.insert(0, str(om))
    from Research.preflight import gate

    paths = portfolio.inputs(
        om,
        portfolio.ROOT,
        Path(os.environ["RE"]),
        Path(os.environ["B"]),
        args.archive,
        args.fixture,
        args.ref,
    )
    paths.update(
        probe=Path(__file__).with_name("projection_probe.py"),
        portfolio=Path(portfolio.__file__),
        baseline_matrix=portfolio.DATA / "projection.csv",
        goal=om / "Research/preflight/poison-spray.md",
        patch=om / "Docs/Plans/RulesGraph/srd-poison-spray.json",
    )

    def hashes():
        return {k: gate.digest(v) for k, v in paths.items()}

    frozen = hashes()
    state = {}
    with gate.experiment(
        "srd-poison-spray",
        DATA / "plan.json",
        args.archive,
        {"mechanics": "reviewed", "selection": "portfolio", "graph": "successor"},
        frozen,
        check=args.out is None,
        construct=lambda: compare(paths, state),
    ) as receipt:
        print(receipt.stem if receipt else "validated", flush=True)
        if args.out:
            portfolio.report(paths, args.out, **state)
            verify_matrix(paths["baseline_matrix"], args.out / "projection.csv")
            require(hashes() == frozen, "input drift")


def amend(part, patch):
    """Add fields and separately supported rules within one source member."""
    nodes = {n["id"]: n for n in part["nodes"]}
    for update in patch["nodes"]:
        node = nodes[update["id"]]
        require(node.keys() & update.keys() == {"id"}, "overwrite")
        node.update(update)
    anchors = {ref["id"] for ref in part["evidence"].values()}
    for n in patch["insert"]:
        key = n["id"]
        require(key not in nodes and n["type"] == "Rule", "new rule")
        require(
            any(
                e["subject"] == key
                and e["predicate"] == "supported_by"
                and e["object"] in anchors
                for e in patch["edges"]
            ),
            "unsupported rule",
        )
        require(
            any(
                e["subject"] in nodes
                and e["predicate"] == "has_rule"
                and e["object"] == key
                for e in patch["edges"]
            ),
            "unowned rule",
        )
        part["nodes"].append(n)
        nodes[key] = n
    for e in patch["edges"]:
        require(e["subject"] in nodes and e not in part["edges"], "invalid edge")
        part["edges"].append(e)


def successor(raw, patch):
    require(digest(raw) == patch["parent"], "wrong graph parent")
    buf = BytesIO()
    with ZipFile(BytesIO(raw)) as src, ZipFile(buf, "w") as dst:
        m = json.loads(src.read("release-manifest.json"))
        require(
            m["revision"] + 1 == patch["revision"] and patch["member"] in m["sha256"],
            "revision",
        )
        for key, sha in sorted(m["sha256"].items()):
            data = src.read(key)
            require(digest(data) == sha, "member hash")
            if key == patch["member"]:
                part = json.loads(data)
                amend(part, patch)
                data = canonical(part)
                m["sha256"][key] = digest(data)
            dst.writestr(ZipInfo(key), data)
        m.update(
            parent_release=patch["parent"],
            revision=patch["revision"],
            review=patch["review"],
            lifecycle=digest(canonical(patch)),
        )
        dst.writestr(ZipInfo("release-manifest.json"), canonical(m))
    return buf.getvalue()


def check_gain(before, after):
    require(before.keys() == after.keys(), "inventory drift")
    changed = [k for k in before if before[k] != after[k]]
    require(changed == ["spell_poison_spray"], "unexpected delta " + str(changed))
    key = changed[0]
    require(not before[key][0] and set(after[key][0]) == {"attack"}, "gain")
    (step,) = after[key][0]["attack"]["steps"]
    expected = {
        "op": "attack",
        "level": 0,
        "count": 1,
        "dice": 1,
        "sides": 12,
        "kind": "Poison",
        "price": 0,
        "scale": "dice",
        "growth": {"basis": "character", "tiers": [(1, 1), (5, 2), (11, 3), (17, 4)]},
    }
    require(all(step[k] == v for k, v in expected.items()), "attack semantics")
    return key


def compare(paths, state):
    metrics = portfolio.construct(paths, state)
    raw = paths["archive"].read_bytes()
    for p in portfolio.PATCHES:
        raw = portfolio.successor(raw, json.loads(paths[p].read_bytes()))
    patch = json.loads(paths["patch"].read_bytes())
    raw = successor(raw, patch)
    g, m = portfolio.project(raw, portfolio.descriptor(raw))
    found = discover(g, m)
    key = check_gain(state["found"], found)
    opaque, omissions = controls(g, m, found)
    roles = [e for e in patch["edges"] if e.get("role")]
    require(len(roles) == 4, "role count")
    for edge in roles:
        require(edge in g.edges, "missing role")
        minus = Slice(g.nodes, [e for e in g.edges if e != edge], g.evidence)
        routes, errors = probe(indexed(minus), m, key)
        require(
            not routes
            and (
                errors["attack"] == "attack growth"
                if edge["role"] == "cantrip_damage_scaling"
                else edge["role"] in errors["attack"]
            ),
            "surviving role " + str(errors),
        )
    state.update(graph=g, found=found)
    metrics.update(
        graph_nodes=len(g.nodes),
        evidence=len(g.evidence),
        opaque=opaque,
        omissions=omissions,
        gains=1,
        role_omissions=len(roles),
    )
    print("revision", digest(raw), metrics, flush=True)
    return metrics


def verify_matrix(parent, candidate):
    def read(path):
        with path.open() as f:
            return list(csv.DictReader(f))

    old, new = read(parent), read(candidate)
    require(len(old) == len(new) == 339, "row count")
    require(
        [b["spell"] for a, b in zip(old, new, strict=True) if a != b]
        == ["spell_poison_spray"],
        "matrix drift",
    )


if __name__ == "__main__":
    main()
