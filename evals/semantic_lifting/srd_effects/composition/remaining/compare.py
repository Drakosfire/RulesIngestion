"""Offline comparison driver outside the frozen compiler and scorer trees."""

import csv
import json
import os
import sys
from pathlib import Path
from zipfile import ZipFile

import blake3

from scripts.compose_cases import replay
from scripts.composition_transfer import trial
from scripts.grant_cases import exercise
from scripts.grant_transfer import KEY, CONTROLS, negatives, snapshot
from scripts.lifecycle_build import renamed
from scripts.projection_probe import indexed
from semantic_lifting import target_scaling
from semantic_lifting.derived_ac import extend
from semantic_lifting.gold_space import project_gold, read_gold
from semantic_lifting.reviewed import canonical, digest, require, Review
from semantic_lifting.srd_program import Slice

HERE = Path(__file__).resolve().parent
TABLES = HERE.parents[1] / "spell_coverage/results"
ROLES = HERE.parent / "treatment.json"
SCALE = {
    "spell_" + x
    for x in "animal_friendship charm_person heroism blindness_deafness charm_monster freedom_of_movement".split()
}


def records(path, delimiter=","):
    return list(csv.DictReader(path.read_text().splitlines(), delimiter=delimiter))


def select(inventory, review, baseline):
    group = {r["spell"] for r in inventory if r["arm"] == "transfer"} - {KEY}
    require(len({r["spell"] for r in inventory}) == len(inventory) == 339, "inventory")
    require(
        {r["spell"] for r in inventory if r["arm"] == "control"} == CONTROLS, "controls"
    )
    require(
        group | {KEY} == set(baseline["candidates"]) and KEY not in group, "population"
    )
    require(
        {"spell_" + r["spell"] for r in review} == group
        and len(group) == len(review) == 35,
        "review",
    )
    require(all(all(r.values()) for r in review) and SCALE <= group, "coverage")
    return group


def enrich(graph, units, archive, patch, group):
    """New fields cannot override an earlier field, source or identity."""
    nodes = graph.nodes.copy()
    view = indexed(graph)
    require({"spell_" + x for x in patch["fields"]} == group, "edits")
    added = 0
    for spell, edits in patch["fields"].items():
        key = "spell_" + spell
        for suffix, attrs in edits.items():
            owner = key + "_" + suffix
            require(
                owner in view.links(key, "has_rule")
                and view.links(owner, "supported_by"),
                "owner",
            )
            old = nodes[owner].get("mechanics", {})
            require(attrs and not old.keys() & attrs.keys(), "overwrite")
            nodes[owner] = dict(nodes[owner], mechanics={**old, **attrs})
            added += len(attrs)
    require(added == 100, "field count")
    with ZipFile(archive) as z:
        manifest = json.loads(z.read("release-manifest.json"))
        path = (
            "source/ingestion/"
            + manifest["replay_revision"]
            + "/joins/joined.evidence_units.json"
        )
        data = z.read(path)
        require(digest(data) == manifest["sha256"][path], "archive member")
        entries = {v["unit_id"]: v for v in json.loads(data)["units"]}
    evidence = graph.evidence.copy()
    edges = []
    used = set()
    for e in graph.edges:
        locator = e["object"]
        if locator in patch["joins"]:
            item = patch["joins"][locator]
            require(
                e["subject"] == item["owner"]
                and e["predicate"] == "supported_by"
                and locator not in used,
                "anchor",
            )
            unit = item["unit"]
            meta = entries[unit]
            text = units[unit]
            require(
                meta["text"] == text
                and blake3.blake3(text.encode()).hexdigest() == meta["content_hash"],
                "source hash",
            )
            if item["title"]:
                require(
                    item["title"] in view.links(item["owner"], "supported_by"), "title"
                )
                text = units[item["title"]].replace(" — ", " ", 1) + " " + text
            prefix, pdf, page, sha = locator.split(":")
            excerpt = " ".join(text.split()[item["start"] : item["stop"]])
            require(
                prefix == "pdf"
                and pdf == manifest["pdf_sha256"]
                and digest(excerpt.encode()) == sha,
                "snippet",
            )
            # Preserve the original locator on each edge. Never infer page coverage
            # for a joined unit from a single fingerprint.
            evidence[unit] = {
                k: meta[k]
                for k in ("content_hash", "page_fingerprint", "page_fingerprints")
            }
            e = dict(e, object=unit, source_locator=locator)
            used.add(locator)
        edges.append(e)
    require(used == patch["joins"].keys() and len(used) == 7, "crosswalk")
    return Slice(nodes, edges, evidence)


def ceiling(view, key):
    try:
        profile = target_scaling.project(view, key)
    except Review as err:
        return str(err)
    base = view.nodes[key]["level"]
    values = [target_scaling.ceiling(profile, i) for i in range(base, 10)]
    require(values == list(range(1, 11 - base)), "slot counts")
    for invalid in (base - 1, 10, True):
        try:
            target_scaling.ceiling(profile, invalid)
        except Review:
            continue
        raise AssertionError("invalid slot")
    return values


def measure(g, units, group, reference):
    roots = {k for k, v in g.nodes.items() if v.get("kind") == "Spell"}
    owners = {
        e["object"]
        for e in g.edges
        if e["subject"] in roots and e["predicate"] == "has_rule"
    }
    names = {k: f"opaque_{i}" for i, k in enumerate(sorted(roots | owners))}
    alias = indexed(renamed(g, names))
    view = indexed(g)
    rows = {}
    controls = {}
    for k in sorted(roots):
        program, stop = trial(view, k, units)
        if k in group or k in reference:
            shadow, _ = trial(alias, names[k], units)
            require(bool(program) == bool(shadow), "opaque disposition " + k)
            if program:
                require(program["program"] == shadow["program"], "opaque program " + k)
        if k in reference:
            require(canonical(program) == canonical(reference[k]), "control " + k)
            controls[k] = program
        rows[k] = dict(stop=stop, program=program)
        if k in SCALE:
            value = ceiling(view, k)
            alternate = ceiling(alias, names[k])
            require(
                (isinstance(value, str) and isinstance(alternate, str))
                or value == alternate,
                "opaque ceiling",
            )
            rows[k]["ceiling"] = value
    require(len(controls) == 6 and len(roots) == 339, "roots")
    require(replay({k: controls[k] for k in CONTROLS}) == 42, "control replay")
    require(exercise(KEY, controls[KEY]["program"]) == 21, "grant replay")
    (owner,) = view.links(KEY, "has_rule")
    denied = 0
    for bad in negatives(g, units, owner):
        require(not trial(indexed(bad), KEY, units)[0], "corrupted grant")
        denied += 1
    require(denied == 21, "negative coverage")
    return rows


def compare(gate, paths, pins):
    base = gate.load(paths["baseline"])
    proof = gate.load(paths["proof"])
    inventory = records(paths["inventory"])
    group = select(inventory, records(paths["review"], "|"), base)
    reference = {**base["controls"], KEY: proof["row"]}
    raw = paths["revision"].read_bytes()
    original, units = read_gold(raw, pins["revision"])
    source = json.loads(raw)["graph"]["sources"]
    first = gate.load(paths["grant"])
    require(
        first["parent"] == pins["revision"] and pins["grant"] == proof["overlay"],
        "parent",
    )
    revisions = {}

    def reopen(label, graph, layers):
        raw = project_gold(
            graph,
            units,
            release=source["release"],
            overlays=[*source["overlays"], *layers],
        )
        revisions[label] = digest(raw)
        recovered, text = read_gold(raw, revisions[label])
        require(recovered == graph and units == text, "loss")
        return recovered, text

    layers = [pins["grant"]]
    a, text = reopen(
        "A",
        extend(
            original,
            dict(
                nodes=[dict(id=first["owner"], semantics=first["semantics"])], edges=[]
            ),
        ),
        layers,
    )
    require(revisions["A"] == proof["revision"], "winning graph")
    arms = {"A": measure(a, text, group, reference)}
    view = indexed(a)
    require(arms["A"].keys() == {r["spell"] for r in inventory}, "root drift")
    roles = gate.load(paths["roles"])["semantics"]
    owners = {o for k in group for o in view.links(k, "has_rule")}
    require(
        len(owners) == 54 and owners | view.links(KEY, "has_rule") == roles.keys(),
        "owner drift",
    )
    for row in inventory:
        k = row["spell"]
        if k in group:
            require(
                {o: roles[o] for o in view.links(k, "has_rule")}
                == json.loads(row["attempted_roles"]),
                "role drift",
            )
    bindings = [dict(id=o, semantics=roles[o]) for o in sorted(owners)]
    layers.append(digest(canonical(bindings)))
    b, text = reopen("B", extend(a, dict(nodes=bindings, edges=[])), layers)
    arms["B"] = measure(b, text, group, reference)
    layers.append(pins["additions"])
    c, text = reopen(
        "C",
        enrich(b, text, paths["archive"], gate.load(paths["additions"]), group),
        layers,
    )
    arms["C"] = measure(c, text, group, reference)
    for k in arms["A"].keys() - group:
        require(arms["A"][k] == arms["B"][k] == arms["C"][k], "spillover " + k)
    return dict(
        revisions=revisions,
        rows={k: {arm: v[k] for arm, v in arms.items()} for k in sorted(group)},
    )


def inputs(om, archive, revision, baseline, proof):
    return dict(
        archive=archive,
        revision=revision,
        baseline=baseline,
        proof=proof,
        protocol35=om / "Research/preflight/srd-remaining.md",
        grant=om / "Docs/Plans/RulesGraph/srd-grant-transfer.json",
        roles=ROLES,
        driver=Path(__file__),
        additions=HERE / "additions.json",
        inventory=TABLES / "composition.csv",
        citations=TABLES / "sources.csv",
        review=HERE / "obligations.psv",
    )


def freeze(gate, om, paths):
    pins = snapshot(gate, om, paths["revision"], paths["baseline"])
    require(
        pins == gate.load(HERE.parent / "foundation/transfer.json")["freeze"],
        "compiler or runtime drift",
    )
    return {**pins, **{k: gate.digest(p) for k, p in paths.items()}}


def main():
    om = Path(os.environ["DUNGEON_RESEARCH_ROOT"])
    sys.path.insert(0, str(om))
    from Research.preflight import gate

    paths = inputs(om, *map(Path, sys.argv[1:5]))
    pins = freeze(gate, om, paths)

    def run():
        result = compare(gate, paths, pins)
        require(freeze(gate, om, paths) == pins, "changed inputs")
        with Path(sys.argv[5]).open("xb") as out:
            out.write(canonical(result))
        rows = result["rows"]
        proposals = sum(
            bool(v["program"]) for row in rows.values() for v in row.values()
        )
        require(
            not proposals,
            "unscored program saved, require full reviewed replay before scoring",
        )
        return dict(
            roots=339,
            controls=6,
            replay=63,
            negative=21,
            arms=len(result["revisions"]),
            candidates=len(rows),
            owners=54,
            opaque=len(rows),
            anchors=7,
            fields=100,
            transfers=proposals,
            scaling=sum(
                isinstance(row["C"].get("ceiling"), list) for row in rows.values()
            ),
        )

    with gate.experiment(
        "srd-remaining",
        HERE / "plan.json",
        paths["revision"],
        dict(execution="grants", comparison="three-arms"),
        pins,
        check=len(sys.argv) == 5,
        construct=run,
    ) as receipt:
        if receipt:
            print(receipt.stem, gate.load(receipt)["measurements"])


if __name__ == "__main__":
    main()
