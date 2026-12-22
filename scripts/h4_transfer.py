"""Materialize native graph revisions and run the frozen H4 path on each."""

import argparse
import json
import os
import sys
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile, ZipInfo

from semantic_lifting.decision_graph import project
from semantic_lifting.derive import derive
from semantic_lifting.reviewed import canonical, digest, require

ROOT = Path(__file__).resolve().parents[1]
COMPILER = "1c43da3b0a825ce5c8401b469d46c654321963ef71af4ccf40d179292802e263"
SLEEP = "436c35cd89515ed4f198244b7964f7f2e863344c6dad18a3ca89c1fb23275055"


def materialize(raw, delta, patch):
    """Append native fields and edges. Do not infer, replace or reinterpret them."""
    buf = BytesIO()
    with ZipFile(BytesIO(raw)) as z, ZipFile(buf, "w") as dest:
        path = patch["member"]
        manifest = json.loads(z.read("release-manifest.json"))
        data = z.read(path)
        require(
            digest(data) == patch["sha256"] == manifest["sha256"][path],
            "wrong parent member",
        )
        part = json.loads(data)
        index = {v["id"]: v for v in part["nodes"]}
        changed = set()
        for update in patch["nodes"]:
            key = update["id"]
            node = index[key]
            require(
                set(node) & set(update) == {"id"} and key not in changed, "overwrite"
            )
            require(
                any(
                    e["subject"] == key
                    and e["predicate"] == "supported_by"
                    and e["object"].startswith(patch["evidence"])
                    for e in part["edges"]
                ),
                "missing source",
            )
            node.update(update)
            changed.add(key)
        for edge in patch["edges"]:
            require(
                edge["subject"] in changed and edge not in part["edges"], "unbound edge"
            )
            part["edges"].append(edge)
        # Store all reviewed additions on their owning native records. Exclude
        # probes, case sections, docs and any other non-graph members.
        manifest["status"] = "offline successor of pinned git_commit"
        manifest["amendment"] = digest(canonical(patch))
        manifest["relations"] = digest(canonical(delta))
        joined = (
            "source/ingestion/"
            + manifest["replay_revision"]
            + "/joins/joined.evidence_units.json"
        )
        hashes = {}
        pending = dict(delta["facts"])
        links = list(delta["edges"])
        for key in sorted(z.namelist()):
            if key == joined:
                item = z.read(key)
            elif key.startswith("rules_graph/srd-") and key.endswith("-gold.json"):
                require(digest(z.read(key)) == manifest["sha256"][key], "member")
                member = part if key == path else json.loads(z.read(key))
                for record in member["nodes"]:
                    name = record["id"]
                    fields = pending.pop(name, {})
                    require(not fields.keys() & record.keys(), "attribute conflict")
                    record.update(fields)
                    for row in links.copy():
                        subject, predicate, obj, *scope = row
                        if subject != name:
                            continue
                        relation = {
                            "subject": subject,
                            "predicate": predicate,
                            "object": obj,
                        }
                        if scope:
                            relation["scope"] = scope[0]
                        member["edges"].append(relation)
                        links.remove(row)
                item = canonical(
                    {k: member[k] for k in ("nodes", "edges", "source", "evidence")}
                )
            else:
                continue
            hashes[key] = digest(item)
            dest.writestr(ZipInfo(key), item)
        require(not pending and not links, "unattached additions")
        manifest["sha256"] = hashes
        manifest["review"] = patch["review"]
        manifest["revision"] = patch["revision"]
        manifest["ruleset"] = delta["ruleset"]
        dest.writestr(ZipInfo("release-manifest.json"), canonical(manifest))
    revision = buf.getvalue()
    return revision, descriptor(revision)


def descriptor(revision):
    """The final projection needs the archive alone. Trust its digest separately."""
    with ZipFile(BytesIO(revision)) as z:
        m = json.loads(z.read("release-manifest.json"))
        require(
            set(z.namelist()) == set(m["sha256"]) | {"release-manifest.json"},
            "unexpected member",
        )
        for name in m["sha256"]:
            if name.startswith("rules_graph/"):
                require(
                    set(json.loads(z.read(name)))
                    == {"nodes", "edges", "source", "evidence"},
                    "non-graph input",
                )
    return {
        "schema": "srd-graph-additions-v1",
        "parent": m["git_commit"],
        "ruleset": m["ruleset"],
        "revision": m["revision"],
        "release": digest(revision),
        "review": m["review"],
        "facts": {},
        "edges": [],
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("archive", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--score", action="store_true")
    args = parser.parse_args()
    om = Path(os.environ["OM"])
    sys.path.insert(0, str(om))
    from Research.preflight import gate

    re = Path(os.environ["RE"]) / "src"
    pkg = ROOT / "semantic_lifting"
    compiler = digest(
        b"".join(
            (pkg / f).read_bytes()
            for f in ("decision_graph.py", "derive.py", "srd_program.py", "reviewed.py")
        )
    )
    require(
        compiler == COMPILER
        and gate.digest(ROOT / "scripts/h4_score.py")
        == "b048efb84984562b658d40e10da9db8e6eed02855342e03be35a2d197435759e",
        "freeze",
    )
    raw = args.archive.read_bytes()
    plan = ROOT / "evals/semantic_lifting/srd_effects/h4-derivation.json"
    folder = om / "Docs/Plans/RulesGraph"
    delta = gate.load(folder / "srd-grant-relations.json")
    path = folder / "srd-spells-page169-additions.json"
    require(
        gate.digest(path)
        == "7489f33626ecbb677716ef484aca1030dfb86b687fd133648927d3a48c03d8d5",
        "amendment",
    )
    patch = gate.load(path)
    frozen = {
        "reference": digest(raw),
        "reader": gate.digest(pkg / "reviewed.py"),
        "protocol": gate.digest(om / "Research/preflight/h4-derivation.md"),
        "evaluator": gate.digest(re / "lib.rs"),
        "operators": gate.digest(re / "operations.rs"),
        "adapter": gate.digest(re / "main.rs"),
    }
    active = {"reference": delta["parent"][:7], "construction": "derived"}
    state = {}

    def construct():
        g, meta = project(raw, delta)
        control = derive(g, meta, "sleep", compiler)
        require(control["canonical_sha256"] == SLEEP, "Sleep reference")

        def held(graph, metadata, reason):
            a = derive(graph, metadata, "spell_thunderwave", compiler)
            require(
                len(a["decision"]["routes"]) == 2
                and all(
                    reason in (r["hold"] or "") and not r["steps"]
                    for r in a["decision"]["routes"]
                ),
                reason,
            )
            print("held", reason, a["canonical_sha256"])
            return a

        held(g, meta, "initial event")
        partial = dict(
            patch,
            edges=[e for e in patch["edges"] if e["role"] != "save_ability"],
            review={"disposition": "approved", "scope": "negative control only"},
        )
        held(*project(*materialize(raw, delta, partial)), "save_ability")
        archive, revision = materialize(raw, delta, patch)
        require(
            digest(archive)
            == "924adecf9fed3b79384fb1b1d570d65d4607934b1f882d12a37984d54db222cd",
            "reviewed successor digest",
        )
        graph, metadata = project(archive, revision)
        for key in ("sleep", "spell_thunderwave"):
            a = derive(graph, metadata, key, compiler)
            require(
                len(a["decision"]["routes"]) == 2
                and all(not r["hold"] for r in a["decision"]["routes"]),
                str([r["hold"] for r in a["decision"]["routes"]]),
            )
            state[key] = a
        require(state["sleep"]["decision"] == control["decision"], "Sleep drift")
        state.update(
            graph=graph, archive=archive, control=control, original=g, meta=meta
        )
        # Check the actual transfer artifact also depends on the default threshold.
        from semantic_lifting.srd_program import Slice

        broken = Slice(
            graph.nodes,
            [e for e in graph.edges if e["predicate"] != "default_threshold"],
            graph.evidence,
        )
        held(broken, metadata, "default_threshold")
        return {
            "routes": len(a["decision"]["routes"]),
            "operations": sum(len(r["steps"]) for r in a["decision"]["routes"]),
            "citations": len(a["evidence"]["units"]),
            "missing_provider": 2,
        }

    with gate.experiment(
        "srd-h4-derivation", plan, args.archive, active, frozen, construct=construct
    ) as receipt:
        print(receipt.stem, compiler, digest(state["archive"]))
        args.out.mkdir()
        (args.out / "successor.zip").write_bytes(state["archive"])
        for key in ("sleep", "spell_thunderwave"):
            a = state[key]
            (args.out / (key + ".json")).write_bytes(canonical(a))
            print(key, a["canonical_sha256"], len(a["evidence"]["units"]))
            if args.score:
                from scripts.h4_score import score
                from scripts.h4_variants import variants

                out = args.out / key
                out.mkdir()
                controls = (
                    dict(
                        variants(
                            state["original"], state["meta"], compiler, state["control"]
                        )
                    )
                    if key == "sleep"
                    else {}
                )
                target = Path(os.environ["CARGO_TARGET_DIR"])
                score(
                    raw,
                    state["graph"],
                    out,
                    target / "release/rulesengine",
                    target / "debug/rulesengine",
                    a,
                    controls,
                )


if __name__ == "__main__":
    main()
