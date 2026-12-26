"""Export additional class permissions without changing action programs."""

import json
import sys
from pathlib import Path

from mechanical_definitions.combat_export import native
from scripts.lifecycle_build import successor
from mechanical_definitions.spell_index import pinned
from semantic_lifting.physical_bindings import bind
from scripts.projection_probe import indexed
from semantic_lifting.decision_graph import project
from semantic_lifting.reviewed import canonical, digest, require

OVERLAY = "6297c1bd06a04319e1f8bd9b33ca6324f1f92363fc035d4dc258777d554e5ef4"
CATALOGS = {
    "catalog": "8e80b57ce82693d960ec1b3caf0f2bf9e12c06d0bc3a3f6832df0f84f0fbcf03",
    "saves": "304a2a2bc8d60aaf565b408b8a0e5f2250dbbdd90398451787a2751f44f87c79",
}
MEMBERSHIP = {
    "listed_in_not_prepared",
    "spell_list_membership_preparation_not_asserted",
}


def unique(graph, key, predicate):
    links = graph.links(key, predicate)
    require(len(links) == 1, f"ambiguous {predicate}")
    return next(iter(links))


def permissions(graph, row):
    key = row["action"]
    spell = graph.nodes[key]
    require(spell.get("kind") == "Spell" and spell["name"] == row["name"], "identity")
    tables = set().union(
        *(graph.links(key, "uses_concept", role) for role in MEMBERSHIP)
    )
    seen = set()
    for table in sorted(tables):
        if not graph.links(table, "class_list_for"):
            continue
        cls = unique(graph, table, "class_list_for")
        provider = unique(graph, cls, "casting_ability_rule")
        stat = unique(graph, provider, "casting_ability")
        require(
            stat in graph.nodes and stat in graph.links(provider, "uses_concept"),
            "ability",
        )
        require(
            cls in spell["classes"] and cls in graph.links(key, "uses_concept"), "class"
        )
        require(cls not in seen, "competing list")
        seen.add(cls)
        listing = graph.nodes[table]
        require(
            listing["list_tier"] == spell["level"]
            and sum(r[:2] == [spell["name"], spell["school"]] for r in listing["rows"])
            == 1,
            "membership",
        )
        for subject in (key, table, cls, provider):
            refs = graph.links(subject, "supported_by")
            require(refs and refs <= graph.evidence.keys(), "unsupported source")
        prior = [
            g
            for g in row["grants"]
            if g["caster"] == cls and g["source"] == cls.title()
        ]
        if prior:
            require(
                len(prior) == 1 and prior[0]["ability"] == stat.title(), "grant drift"
            )
            continue
        yield {
            "caster": cls,
            "source": cls.title(),
            "ability": stat.title(),
            "list": table,
            "provider": provider,
            "level": spell["level"],
        }


def export(archive, overlay, bundle, pages):
    patch = overlay.read_bytes()
    require(digest(patch) == OVERLAY, "unreviewed class relationships")
    delta = json.loads(patch)
    parent = native(archive, overlay.with_name("srd-poison-spray.json"))
    senses = json.loads(overlay.with_name("srd-sense-grants.json").read_bytes())
    release = successor(parent, dict(senses, parent=digest(parent), revision=34))
    graph, meta = project(release, delta)
    bindings = pinned(
        overlay.with_name("srd-evidence-bindings.json"),
        "df4f5d0dcc7012127726133420d9a1759077162a0fd6f927034a8c9b1fd6eb04",
    )
    graph = indexed(bind(graph, meta, json.loads(bindings), pages))
    grants = {}
    for name, pin in CATALOGS.items():
        raw = (bundle / (name + ".json")).read_bytes()
        require(digest(raw) == pin, "catalog drift")
        catalog = json.loads(raw)
        for family in ("rows", "temporary", "recovery", "timed"):
            for row in catalog.get(family, []):
                key = row["action"]
                require(key not in grants, "duplicate action")
                grants[key] = list(permissions(graph, row))
    require(len(grants) == 39, "incomplete catalog")
    return canonical(
        {
            "schema": "class-grants-v1",
            "release": delta["release"],
            "overlay": OVERLAY,
            "catalogs": CATALOGS,
            "actions": grants,
        }
    )


if __name__ == "__main__":
    sys.stdout.buffer.write(export(*map(Path, sys.argv[1:])))
