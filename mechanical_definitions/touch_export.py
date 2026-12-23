"""Extend the verified factory without changing any existing program address."""

import json
from zipfile import ZipFile
from pathlib import Path
from semantic_lifting.reviewed import canonical, digest, require
from semantic_lifting.touch_action import discover
from scripts.projection_probe import indexed


def joined(archive):
    with ZipFile(archive) as z:
        m = json.loads(z.read("release-manifest.json"))
        rows = json.loads(
            z.read(
                "source/ingestion/"
                + m["replay_revision"]
                + "/joins/joined.evidence_units.json"
            )
        )["units"]
        units = {r["unit_id"]: r["text"] for r in rows}
        require(len(units) == len(rows), "ambiguous evidence")
        return units


def attach(graph, found, units, payload, book, references):
    rows = discover(indexed(graph), found, units)
    require(rows, "empty timed action portfolio")
    factory = json.loads(payload["factory"])
    require(
        factory.pop("canonical_sha256") == digest(canonical(factory)),
        "factory integrity",
    )
    saves = json.loads(payload["saves"])
    saves["timed"] = []
    existing = [
        *saves["rows"],
        *saves["temporary"],
        *saves["recovery"],
        *json.loads(payload["catalog"])["rows"],
    ]
    for key, route in rows.items():
        require(
            not found[key][0]
            and all(r["id"] != key for r in factory["decision"]["routes"]),
            "competing action",
        )
        (spec,) = route["steps"]
        program = digest(canonical(route))
        name, refs = references(graph.nodes[key], spec["level"], book)
        require(
            not any(
                r["name"] == name and set(r["references"]) & set(refs)
                for r in existing + saves["timed"]
            ),
            "ambiguous reference",
        )
        saves["timed"].append(
            dict(
                action=key,
                name=name,
                references=refs,
                grants=[dict(caster="wizard", source="Wizard", ability="Intelligence")],
                slots=list(range(spec["level"], 10)),
                program=program,
                timed=True,
            )
        )
        factory["decision"]["routes"].append(
            {**route, "steps": [{**spec, "program": program}]}
        )
        for ids in route["proof"].values():
            for ref in ids:
                factory["evidence"]["units"][ref] = graph.evidence[ref]
    root = Path(__file__).resolve().parents[1]
    factory["compiler"]["revision"] = digest(
        factory["compiler"]["revision"].encode()
        + b"".join(
            (root / "semantic_lifting" / f).read_bytes()
            for f in ("elapsed_speed.py", "target_scaling.py", "touch_action.py")
        )
        + Path(__file__).read_bytes()
    )
    payload["factory"] = canonical(
        {**factory, "canonical_sha256": digest(canonical(factory))}
    )
    payload["saves"] = canonical(saves)
    return rows
