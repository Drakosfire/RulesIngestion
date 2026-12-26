"""Append proven roll actions to the runtime factory. Retain existing catalog pins."""

import json
import sys
from pathlib import Path

from mechanical_definitions.combat_export import native, references
from mechanical_definitions.spell_index import pinned
from mechanical_definitions.touch_export import joined
from scripts import spell_projection as portfolio
from scripts.projection_probe import indexed
from semantic_lifting import roll_grants
from semantic_lifting.reviewed import canonical, digest, require

PARENT = "0b8387a4c0065b41614b81c4cbe00ece834aad74473a055d2527c5a9c52874c1"
RELEASE = "be396f8dec1b72a9ee63e5438a140946281ebfbf3e0214d84bd96387fbaea7cb"


def export(archive, patches, source, index, out):
    raw = native(archive, patches / "srd-poison-spray.json")
    for revision, name in [(34, "sense-grants"), (35, "roll-grants")]:
        data = json.loads((patches / f"srd-{name}.json").read_bytes())
        raw = portfolio.successor(
            raw, dict(data, parent=digest(raw), revision=revision)
        )
    require(digest(raw) == RELEASE, "unreviewed roll release")
    graph, meta = portfolio.project(raw, portfolio.descriptor(raw))
    roots = {k for k, n in graph.nodes.items() if n.get("kind") == "Spell"}
    routes = roll_grants.discover(indexed(graph), roots, joined(archive))
    require(len(roots) == 339 and len(routes) == 2, "portfolio drift")
    factory = json.loads((source / "factory.json").read_bytes())
    require(
        factory.pop("canonical_sha256") == digest(canonical(factory)) == PARENT,
        "factory drift",
    )
    book = json.loads(
        pinned(
            index, "6886e124325e3769e1070b0c417bc69568b107d829c92b5332e8b97a2484db07"
        )
    )
    rows = []
    prior = factory["decision"]["routes"]
    for key, route in routes.items():
        (step,) = route["steps"]
        program = digest(canonical(route))
        name, refs = references(graph.nodes[key], step["level"], book)
        require(
            not any(r["id"] == key for r in prior)
            and not any(r["name"] == name for r in rows),
            "ambiguous action",
        )
        rows.append(
            dict(
                action=key,
                name=name,
                references=refs,
                grants=[
                    dict(caster="cleric", source="Cleric", ability=step["ability"])
                ],
                slots=list(range(step["level"], 10)),
                program=program,
                roll_grant=True,
            )
        )
        prior.append({**route, "steps": [dict(step, program=program)]})
        for group in route["proof"].values():
            for ref in group:
                require(
                    factory["evidence"]["units"].setdefault(ref, graph.evidence[ref])
                    == graph.evidence[ref],
                    "evidence conflict",
                )
    factory["compiler"]["revision"] = digest(
        factory["compiler"]["revision"].encode()
        + Path(roll_grants.__file__).read_bytes()
        + Path(__file__).read_bytes()
    )
    factory["evidence"]["graph"] = dict(
        meta, physical_bindings=factory["evidence"]["graph"]["physical_bindings"]
    )
    factory["review"] = dict(
        disposition="approved",
        scope="Retained actions and concentration roll contributions. SRD 5.2.1 pages 112 and 113.",
    )
    pin = digest(canonical(factory))
    out.mkdir()
    (out / "factory.json").write_bytes(canonical(dict(factory, canonical_sha256=pin)))
    (out / "roll_grants.json").write_bytes(canonical(dict(pin=pin, rows=rows)))
    print(pin)


if __name__ == "__main__":
    export(*map(Path, sys.argv[1:]))
