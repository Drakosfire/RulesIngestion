"""Add owner facts and relationships. No programs, case expectations or catalog reads."""

import csv
import json
from pathlib import Path
from zipfile import ZipFile
import os
from scripts.common_gold import reconcile
from semantic_lifting.candidates import indexed
from semantic_lifting.reviewed import digest, require
from semantic_lifting.srd_program import Slice

HERE = Path(__file__).resolve().parent
EARLIER = HERE.parent / "remaining/additions.json"


def proposals():
    with (HERE / "assertions.psv").open() as f:
        rows = list(csv.DictReader(f, delimiter="|"))
    require(
        len({r["spell"] for r in rows}) == len(rows) == 282,
        "duplicate or missing proposal",
    )
    return {r["spell"]: r for r in rows}


def fact(text):
    name, sep, value = text.partition("=")
    require(name.isidentifier() and (not sep or value), "invalid claim")
    return name, (int(value) if value.isdigit() else value) if sep else True


def bind(g, units, joins, permitted):
    """Reuse the verified span joins. Retain each page locator on its edge."""
    edges = []
    seen = set()
    for edge in g.edges:
        loc = edge["object"]
        if loc in joins and edge["subject"] == joins[loc]["owner"]:
            item = joins[loc]
            key = item["unit"]
            require(
                edge["subject"] == item["owner"] in permitted
                and edge["predicate"] == "supported_by"
                and loc not in seen
                and key in g.evidence,
                "invalid join",
            )
            text = units[key]
            if item["title"]:
                require(
                    any(
                        x["predicate"] == "supported_by"
                        and x["object"] == item["title"]
                        and x["subject"] == edge["subject"]
                        for x in g.edges
                    ),
                    "title owner",
                )
                text = units[item["title"]].replace(" — ", " ", 1) + " " + text
            span = " ".join(text.split()[item["start"] : item["stop"]])
            require(digest(span.encode()) == loc.split(":")[-1], "wrong span")
            edge = dict(edge, object=key, source_locator=loc)
            seen.add(loc)
        edges.append(edge)
    require(seen == joins.keys() and len(seen) == 15, "lost join")
    return Slice(g.nodes, edges, g.evidence)


def assign(node, field, claims):
    require(not node.get(field, {}).keys() & claims.keys(), "overwrite")
    return dict(node, **{field: {**node.get(field, {}), **claims}})


def scope(row):
    kind = row["scope"]
    if kind.startswith("single"):
        require(kind in ("single", "single_unseen_allowed"), "visibility")
        return dict(delivery="single", requires_visible=kind == "single")
    if kind in ("sphere", "cone"):
        return dict(delivery=kind)
    return dict(recipient=kind)


def enrich(g, units, rows, *, detailed):
    previous = json.loads(EARLIER.read_bytes())
    links = json.loads((HERE / "links.json").read_bytes())
    view = indexed(g)
    with ZipFile(os.environ["A"]) as archive:
        manifest = json.loads(archive.read("release-manifest.json"))
        path = (
            "source/ingestion/"
            + manifest["replay_revision"]
            + "/joins/joined.evidence_units.json"
        )
        raw = archive.read(path)
        require(digest(raw) == manifest["sha256"][path], "joined archive")
        entries = json.loads(raw)["units"]
        previous_unit = {
            b["unit_id"]: a["unit_id"] for a, b in zip(entries, entries[1:])
        }
    nodes = g.nodes.copy()
    for loc, item in links["headers"].items():
        k, u = item["owner"], item["unit"]
        require(
            previous_unit[u] in view.links(k, "supported_by")
            and g.evidence[u]["pdf_page"] == int(loc.split(":")[2]),
            "header owner",
        )
        if k in links["header_fields"]:
            for field, value in links["header_fields"][k].items():
                require(
                    field not in nodes[k] and field.title() + ": " + value in units[u],
                    "header conflict",
                )
                nodes[k] = dict(nodes[k], **{field: value})
    edits = []
    owned = set()
    assertions = 0
    for key, row in sorted(rows.items()):
        owners = view.links(key, "has_rule")
        require(
            row["owner"] in owners and not owned.intersection(owners), "wrong owner"
        )
        owned.update(owners)
        additions = previous["fields"].get(key.removeprefix("spell_"), {})
        for suffix, claims in additions.items():
            owner = key + "_" + suffix
            require(owner in owners, "earlier owner")
            nodes[owner] = assign(nodes[owner], "mechanics", claims)
            assertions += len(claims)
        name, value = fact(row["fact"])
        for owner in sorted(owners):
            require(
                view.links(owner, "supported_by") and "semantics" not in nodes[owner],
                "unsupported edit",
            )
            if key not in view.links(owner, "uses_concept"):
                edits.append(dict(subject=owner, predicate="uses_concept", object=key))
            primary = owner == row["owner"]
            # Try the supported entry before adding any extra full-clause fields.
            if primary and (detailed or name == "base_targets"):
                if name not in ("on_failure", "repeat_damage"):
                    nodes[owner] = assign(nodes[owner], "mechanics", {name: value})
                    assertions += 1
            if key in links["attack_effect"]:
                continue
            # The cast subject scopes the rules. It does not specify a secondary
            # damage recipient or an action by a separate actor.
            roles = scope(row)
            if not primary:
                if owner in links["growth"]:
                    roles = {"growth": "damage"}
                elif "extra_targets_per_slot" in nodes[owner].get("mechanics", {}):
                    roles = {"capacity": "slot"}
                elif "delivery" in roles:
                    roles = {"audience": "recipient"}
            if primary and name in ("on_failure", "repeat_damage"):
                roles[name] = value
            roles.update(links["supplement"].get(owner, {}))
            nodes[owner] = assign(nodes[owner], "semantics", roles)
    require(set(links["supplement"]) | set(links["growth"]) <= owned, "external role")
    for role in ("attack_effect", "spell_procedure"):
        for source, target in links[role].items():
            if role == "attack_effect":
                require(
                    source in rows and target in view.links(source, "has_rule"),
                    "attack owner",
                )
            else:
                require(
                    source in owned
                    and view.links(source, "uses_concept", "ranged_spell_attack")
                    == {"attack_roll"},
                    "procedure",
                )
            require(not view.links(source, "uses_concept", role), "duplicate role")
            edits.append(
                dict(subject=source, predicate="uses_concept", object=target, role=role)
            )
    result = reconcile(Slice(nodes, g.edges, g.evidence), dict(nodes=[], edges=edits))
    return bind(
        result, units, previous["joins"] | links["headers"], owned | rows.keys()
    ), assertions
