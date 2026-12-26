"""Attach independent origin cantrips to the reviewed class permission artifact."""

import json
import sys
from pathlib import Path

from mechanical_definitions.class_grants import export as classes, unique
from mechanical_definitions.combat_export import native
from scripts.lifecycle_build import successor
from scripts.projection_probe import indexed
from semantic_lifting.decision_graph import project
from semantic_lifting.reviewed import canonical, digest, require

PIN = "74f8f8012379c0b271ebdea6707c252b112f04df3093b75c85aea3745104adbe"
BASE = "93c1c9101106f07fba266902aab931b07d11223ef70b5ee460a9d8007a976d83"


def sources(graph, provider):
    table = graph.nodes[provider]
    species = unique(graph, provider, "granted_by_species")
    require(species in graph.links(provider, "uses_concept"), "species evidence")
    choices = table["mechanics"]["ability_choices"]
    require(
        choices
        and len(choices) == len(set(choices))
        and all(k.lower() in graph.nodes for k in choices),
        "ability choices",
    )
    column = table["columns"].index(table["choice_column"])
    roles = table["cantrip_roles"]
    names = [row[column] for row in table["rows"]]
    require(
        len(set(names)) == len(names) == len(roles) and set(names) == roles.keys(),
        "origin options",
    )
    seen = set()
    for name in names:
        (action,) = graph.links(provider, "uses_concept", roles[name])
        node = graph.nodes[action]
        require(
            action not in seen and node["kind"] == "Spell" and node["level"] == 0,
            "origin cantrip",
        )
        seen.add(action)
        for key in (provider, species, action):
            refs = graph.links(key, "supported_by")
            require(refs and refs <= graph.evidence.keys(), "origin evidence")
        yield (
            action,
            dict(
                provider=provider,
                species=species,
                source=table["sheet_source"],
                choice=name,
                abilities=choices,
                level=0,
            ),
        )


def export(archive, overlay, bundle, pages):
    raw = classes(archive, overlay.with_name("srd-class-grants.json"), bundle, pages)
    require(
        digest(raw) == BASE and digest(overlay.read_bytes()) == PIN, "unreviewed input"
    )
    data = json.loads(raw)
    parent = native(archive, overlay.with_name("srd-poison-spray.json"))
    senses = json.loads(overlay.with_name("srd-sense-grants.json").read_bytes())
    release = successor(parent, dict(senses, parent=digest(parent), revision=34))
    delta = json.loads(overlay.read_bytes())
    graph = indexed(project(release, delta)[0])
    attacks = {
        r["action"]
        for r in json.loads((bundle / "catalog.json").read_bytes())["rows"]
        if not r.get("slots")
    }
    for provider in delta["facts"]:
        for action, grant in sources(graph, provider):
            if action in attacks:
                data["actions"][action].append(grant)
    return canonical(dict(data, schema="origin-grants-v1", origin=PIN))


if __name__ == "__main__":
    sys.stdout.buffer.write(export(*map(Path, sys.argv[1:])))
