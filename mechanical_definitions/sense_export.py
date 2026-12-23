"""Extend the paid factory from the reviewed release lineage only."""

import json
from pathlib import Path

from scripts import spell_projection as portfolio
from scripts.projection_probe import indexed
from semantic_lifting import sense_grants
from semantic_lifting.reviewed import canonical, digest, require

RELEASE = "545448d5c0c8df49eabd54e07bf3ef92fd0d55f9bbd80f6bfcd22cb2ab9dacc9"
PARENT = "281fa8fb9ce6319e6fa0775b77ccb0d826707642cfffccd71e7d559b83ab0801"


def append_grants(native, path, found, units, payload, book, references):
    factory = json.loads(payload["factory"])
    require(
        factory.pop("canonical_sha256") == digest(canonical(factory)) == PARENT,
        "unexpected factory",
    )
    parent = factory["evidence"]["graph"]
    require(digest(native) == parent["release"], "release parent")
    patch = json.loads(path.read_bytes())
    require(
        patch["revision"] == 35
        and patch["parent"]
        == "1e9d15d8d04e94fba26449d5605f78a8c01887c8f479a17e3a57042f0a02fbda",
        "offline lineage",
    )
    raw = portfolio.successor(
        native, dict(patch, parent=parent["release"], revision=parent["revision"] + 1)
    )
    require(digest(raw) == RELEASE, "unreviewed release")
    graph, meta = portfolio.project(raw, portfolio.descriptor(raw))
    graph = indexed(graph)
    rows = sense_grants.discover(graph, found, units)
    require(rows, "empty grants")
    saves = json.loads(payload["saves"])
    old = [
        *saves["rows"],
        *saves["temporary"],
        *saves["recovery"],
        *json.loads(payload["catalog"])["rows"],
    ]
    for key, route in rows.items():
        require(
            not found[key][0]
            and all(row["id"] != key for row in factory["decision"]["routes"]),
            "competing action",
        )
        (step,) = route["steps"]
        program = digest(canonical(route))
        name, refs = references(graph.nodes[key], step["level"], book)
        require(
            not any(
                r["name"] == name and set(r["references"]) & set(refs)
                for r in old + saves["timed"]
            ),
            "ambiguous reference",
        )
        saves["timed"].append(
            {
                "action": key,
                "name": name,
                "references": refs,
                "grants": [
                    {"caster": "wizard", "source": "Wizard", "ability": "Intelligence"}
                ],
                "slots": list(range(step["level"], 10)),
                "program": program,
                "timed": True,
            }
        )
        factory["decision"]["routes"].append(
            {**route, "steps": [{**step, "program": program}]}
        )
        for refs_used in route["proof"].values():
            for ref in refs_used:
                require(
                    factory["evidence"]["units"].setdefault(ref, graph.evidence[ref])
                    == graph.evidence[ref],
                    "evidence conflict",
                )
    factory["compiler"]["revision"] = digest(
        factory["compiler"]["revision"].encode()
        + Path(sense_grants.__file__).read_bytes()
        + Path(__file__).read_bytes()
    )
    factory["evidence"]["graph"] = dict(
        meta, physical_bindings=parent["physical_bindings"]
    )
    factory["review"] = {
        "disposition": "approved",
        "scope": "Retained paid factory and finite granted senses from SRD 5.2.1 pp. 122, 171, 180 and 190.",
    }
    payload["factory"] = canonical(
        {**factory, "canonical_sha256": digest(canonical(factory))}
    )
    payload["saves"] = canonical(saves)
    return rows
