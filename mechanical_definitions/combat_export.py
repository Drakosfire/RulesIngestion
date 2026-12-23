"""Release the reviewed graph as a whole alongside unchanged H4 dependencies."""

import json
import sys
from pathlib import Path

from mechanical_definitions.spell_index import pinned, sha256
from scripts import spell_projection as portfolio
from scripts.lifecycle_build import revision
from scripts.poison_projection import successor
from semantic_lifting.attacks import compile_attacks
from semantic_lifting.reviewed import canonical, digest, require

PINS = {
    "attacks": "ff35d442742ef0f6711c8cad567fd20027ad95f553bc727ff018dc1a81882b54",
    "subscriptions": "1aef593a0d03085dac2750ff7ae9dd92ec4f3bb7073938dc8eb1558102a77df5",
    "allocation": "741159dfd4298ac15a2e0e2c38fc9ff0074b678c464107b9ebc62c982b09fe3a",
    "life": "fc6134bb68518b64c4748c817650c0c0d8cdf6045deb33fc75037de8bf949678",
    "selectors": "d7c1b0d2d86260f9f71157661d8f99d2e117093bd2b8236c134df824827fc9d6",
    "interactions": "935ee423cc52d8b2406ecf8f2f0056f6cd63c7966d485697e8a983fde85109a2",
}


GRAPH = "e519d271547e16e368078b45a364dfc89dd7d1ecb329e0a01880a1afae7ee96f"
PROFILES = {"wizard": "Intelligence", "warlock": "Charisma"}


def build(archive, amendment):
    patches = amendment.parent
    raw = archive.read_bytes()
    for name in portfolio.PATCHES:
        raw = portfolio.successor(
            raw, json.loads((patches / f"srd-{name}.json").read_bytes())
        )
    raw = successor(raw, json.loads(amendment.read_bytes()))
    require(digest(raw) == GRAPH, "unreviewed graph")
    graph, meta = portfolio.project(raw, portfolio.descriptor(raw))
    found = portfolio.discover(graph, meta)
    selected = {key for key, (routes, _) in found.items() if "attack" in routes}
    require(selected, "empty attacks")
    rev = digest(
        revision().encode()
        + (portfolio.ROOT / "semantic_lifting/attacks.py").read_bytes()
    )
    artifact = compile_attacks(graph, meta, selected, PINS["interactions"], rev)
    for route in artifact["decision"]["routes"]:
        require(route == found[route["id"]][0]["attack"], "projection drift")
    return graph, artifact


def catalog_row(node, route, book):
    (spec,) = route["steps"]
    name = node["name"]
    (entry,) = [row for row in book["spells"] if row["name"] == name]
    require(
        node["level"] == spec["level"] and spec["op"] == "attack", "source mismatch"
    )
    row = {
        "action": route["id"],
        "name": name,
        "type": spec["kind"],
        "references": [f"SRD 5.2.1 {entry['page']}"],
    }
    grants = []
    if spec["price"]:
        require(
            spec["level"] == 2
            and spec["price"] == 1
            and spec["limit"] == 1
            and spec["growth"]["basis"] == "slot"
            and "wizard" in node["classes"],
            "unqualified pool",
        )
        row["slots"] = [2, 3]
        classes = ["wizard"]
    else:
        require(
            spec["level"] == 0 and spec["growth"]["basis"] == "character", "cantrip"
        )
        anchor = book["anchors"].get(sha256(name.lower().encode()).hexdigest())
        if anchor:
            require(anchor["level"] == 0, "source level")
            row["references"].append(f"PHB-2024 {anchor['page']}")
        classes = sorted(PROFILES.keys() & set(node["classes"]))
        # A printed invocation grant is distinct from a Warlock class spell.
        grants.append(
            {
                "caster": "warlock",
                "source": "Eldritch Invocations",
                "ability": PROFILES["warlock"],
            }
        )
    for cls in classes:
        grant = {"caster": cls, "source": cls.title(), "ability": PROFILES[cls]}
        if (
            not spec["price"]
            and cls == spec["source"]
            and grant["ability"] == spec["ability"]
        ):
            grant["feature"] = spec["feature"]
        grants.append(grant)
    require(classes, "unsupported casting profile")
    return {**row, "grants": grants}


def export(archive, amendment, source, index, out):
    graph, artifact = build(archive, amendment)
    book = json.loads(
        pinned(
            index, "6886e124325e3769e1070b0c417bc69568b107d829c92b5332e8b97a2484db07"
        )
    )
    payload = {}
    for key, pin in PINS.items():
        raw = (
            canonical(artifact)
            if key == "attacks"
            else (source / (key + ".json")).read_bytes()
        )
        art = json.loads(raw)
        if art.pop("canonical_sha256") != pin or digest(canonical(art)) != pin:
            raise ValueError("Unreviewed decision")
        payload[key] = raw
    rows = [
        catalog_row(graph.nodes[r["id"]], r, book)
        for r in artifact["decision"]["routes"]
    ]
    identities = [(r["name"], ref) for r in rows for ref in r["references"]]
    require(len(set(identities)) == len(identities), "ambiguous catalog")
    out.mkdir(exist_ok=False)
    for key, raw in payload.items():
        (out / (key + ".json")).write_bytes(raw)
    (out / "catalog.json").write_text(
        json.dumps(
            {"ruleset": "srd-5.2.1", "pin": PINS["attacks"], "rows": rows}, indent=2
        )
        + "\n"
    )


if __name__ == "__main__":
    export(*map(Path, sys.argv[1:]))
