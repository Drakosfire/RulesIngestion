"""Reconcile the reviewed research relationships and runtime owners once."""

import csv
import json

from mechanical_definitions.combat_export import native
from mechanical_definitions.derived_ac_export import RELEASE
from mechanical_definitions.touch_export import joined
from scripts import spell_projection as portfolio
from semantic_lifting import recipient, physical_bindings
from semantic_lifting.gold_space import project_gold, read_gold
from semantic_lifting.reviewed import canonical, digest, require
from semantic_lifting.srd_program import Slice


def reconcile(g, patch):
    """Only identical repeated claims may coalesce."""
    nodes = g.nodes.copy()
    for attrs in patch["nodes"]:
        key = attrs["id"]
        require(key in nodes, "unknown owner: " + key)
        node = dict(nodes[key])
        for field, value in attrs.items():
            require(
                canonical(node.setdefault(field, value)) == canonical(value),
                f"conflict: {key}.{field}",
            )
        nodes[key] = node
    edges = list(g.edges)
    known = {canonical(e) for e in edges}
    for e in patch["edges"]:
        require(e["subject"] in nodes and e["object"] in nodes, "dangling owner")
        if canonical(e) not in known:
            known.add(canonical(e))
            edges.append(e)
    return Slice(nodes, edges, g.evidence)


def build(archive, folder, pages):
    changes = []

    def overlay(name):
        payload = (folder / f"srd-{name}.json").read_bytes()
        changes.append(digest(payload))
        return json.loads(payload)

    raw = native(archive, folder / "srd-poison-spray.json")
    for i, name in enumerate(
        ("sense-grants", "roll-grants", "recipient-transfer", "derived-ac"), 34
    ):
        change = overlay(name)
        if i == 36:
            require(digest(raw) == RELEASE, "roll revision")
            joins = change["joins"]
        if i == 37:
            require(change["parent_overlay"] == changes[-2], "recipient revision")
        raw = portfolio.successor(raw, dict(change, parent=digest(raw), revision=i))
    g, meta = portfolio.project(raw, portfolio.descriptor(raw))
    units = joined(archive)
    g = recipient.join_headers(g, joins, units, meta["pdf"])
    manifest = overlay("evidence-bindings")
    g = physical_bindings.bind(g, meta, manifest, pages)
    for b in manifest["bindings"]:
        path = pages / f"SRD_CC_v5.2.1_p{b['page'] - 1}" / "stageB.evidence_units.json"
        data = path.read_bytes()
        require(digest(data) == b["stage_b"], "unit revision")
        for row in json.loads(data)["units"]:
            if row["unit_id"] in b["units"]:
                require(
                    units.setdefault(row["unit_id"], row["text"]) == row["text"],
                    "unit text",
                )
    g = reconcile(g, overlay("reaction-eligibility"))
    roles = overlay("composition")
    require(
        roles["version"] == 1 and roles["archive"] == digest(archive.read_bytes()),
        "roles edition",
    )
    g = reconcile(
        g,
        dict(
            nodes=[dict(id=k, semantics=v) for k, v in roles["semantics"].items()],
            edges=[],
        ),
    )
    first = overlay("grant-transfer")
    g = reconcile(
        g, dict(nodes=[dict(id=first["owner"], semantics=first["semantics"])], edges=[])
    )
    for name in (
        "save-grants",
        "linked-controls",
        "linked-transfer",
        "action-controls",
        "action-transfer",
    ):
        g = reconcile(g, overlay(name))
    return project_gold(g, units, release=digest(raw), overlays=changes)


def cohort(catalog, prior, bundle):
    rows = list(csv.DictReader(catalog.read_text().splitlines()))
    ids = {r["spell"] for r in rows}
    complete = {r["spell"] for r in rows if r["status"] == "constructed"}
    old = {
        r["spell"]: r["linked_sha256"] for r in rows if r["linked_action"] == "complete"
    }
    programs = json.loads(prior.read_bytes())["arms"]["binding"]["programs"]
    require(
        len(rows) == len(ids) == 339
        and len(complete) == 55
        and len(old) == 9
        and all(programs[k] == v for k, v in old.items()),
        "prior classification",
    )
    live = [
        row["id"]
        for name in ("attacks", "factory")
        for row in json.loads((bundle / f"{name}.json").read_bytes())["decision"][
            "routes"
        ]
    ]
    require(len(live) == len(set(live)) == 46 and set(live) <= complete, "bundle drift")
    return dict(
        ids=sorted(ids),
        constructed=sorted(complete),
        previous=old,
        outside=sorted(complete - old.keys()),
        offline=sorted(complete - set(live)),
        overlap=sorted(set(live) & old.keys()),
    )


def qualify(paths, out):
    baseline = cohort(paths["catalog"], paths["prior"], paths["bundle"])
    raw = build(paths["archive"], paths["folder"], paths["pages"])
    g, units = read_gold(raw, digest(raw))
    ids = sorted(k for k, n in g.nodes.items() if n.get("kind") == "Spell")
    require(ids == baseline["ids"], "root drift")
    with out.with_suffix(".gold").open("xb") as f:
        f.write(raw)
    report = dict(
        revision=digest(raw),
        baseline=baseline,
        nodes=len(g.nodes),
        edges=len(g.edges),
        units=len(units),
    )
    return report, dict(
        roots=len(ids),
        baseline=len(baseline["previous"]),
        outside=len(baseline["outside"]),
        reopened=1,
        bundle=46,
    )
