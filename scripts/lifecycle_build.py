"""Build a private native successor. No fixture or edition-specific action paths."""

import argparse
import json
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile, ZipInfo

from scripts.h4_transfer import descriptor
from scripts.lifecycle_gate import ROOT, admission
from semantic_lifting.decision_graph import project
from semantic_lifting.lifecycle import compile_effect
from semantic_lifting.reviewed import canonical, digest, require
from semantic_lifting.srd_program import Review, Slice


def successor(raw, patch):
    require(
        patch["parent"] == digest(raw) and patch["review"]["disposition"] == "approved",
        "graph admission",
    )
    buffer = BytesIO()
    pending = {u["id"]: u for u in patch["nodes"]}
    require(len(pending) == len(patch["nodes"]), "duplicate")
    edges = list(patch["edges"])
    with ZipFile(BytesIO(raw)) as src, ZipFile(buffer, "w") as dst:
        m = json.loads(src.read("release-manifest.json"))
        require(patch["revision"] == m["revision"] + 1, "revision order")
        for key in sorted(m["sha256"]):
            data = src.read(key)
            require(digest(data) == m["sha256"][key], "member hash")
            if key.startswith("rules_graph/"):
                member = json.loads(data)
                for node in member["nodes"]:
                    subject = node["id"]
                    if subject in pending:
                        update = pending.pop(subject)
                        require(update.keys() & node.keys() == {"id"}, "overwrite")
                        node.update(update)
                    for edge in edges.copy():
                        if edge["subject"] == subject:
                            require(edge not in member["edges"], "duplicate edge")
                            member["edges"].append(edge)
                            edges.remove(edge)
                data = canonical(member)
                m["sha256"][key] = digest(data)
            dst.writestr(ZipInfo(key), data)
        require(not pending and not edges, "missing endpoint")
        m.update(
            parent_release=patch["parent"],
            revision=patch["revision"],
            review=patch["review"],
            lifecycle=digest(canonical(patch)),
        )
        dst.writestr(ZipInfo("release-manifest.json"), canonical(m))
    return buffer.getvalue()


def renamed(graph, names):
    """Relabel stable identities at the input boundary, including keyed attributes."""

    def walk(v):
        if isinstance(v, dict):
            return {walk(k): walk(x) for k, x in v.items()}
        if isinstance(v, list):
            return [walk(x) for x in v]
        if isinstance(v, str):
            if v.endswith("_persists"):
                return names.get(v[:-9], v[:-9]) + "_persists"
            return names.get(v, names.get(v.lower(), v))
        return v

    return Slice(walk(graph.nodes), walk(graph.edges), graph.evidence)


def revision():
    return digest(
        b"".join(
            (ROOT / "semantic_lifting" / f).read_bytes()
            for f in (
                "decision_graph.py",
                "derive.py",
                "srd_program.py",
                "reviewed.py",
                "lifecycle.py",
            )
        )
    )


def build(args):
    state = {}

    def construct():
        raw = args.native.read_bytes()
        for patch in args.patch:
            raw = successor(raw, json.loads(patch.read_bytes()))
        graph, meta = project(raw, descriptor(raw))
        rev = revision()
        baseline = compile_effect(graph, meta, args.action, rev)
        program = baseline["decision"]["lifecycle"]
        require(len(program["stages"]) >= 2, "incomplete stages")
        failures = 0
        for field in (
            "termination_condition",
            "followup_on_failure",
            "failure_condition",
            "save_ability",
            "interruption_evidence",
            "entailed_condition",
        ):
            broken = Slice(
                graph.nodes,
                [
                    e
                    for e in graph.edges
                    if e.get("role") != field and e["predicate"] != field
                ],
                graph.evidence,
            )
            try:
                compile_effect(broken, meta, args.action, rev)
            except Review:
                failures += 1
            else:
                raise Review("accepted missing " + field)
        state.update(program=baseline, graph=graph, raw=raw, meta=meta)
        return {
            "citations": len(baseline["evidence"]["units"]),
            "stages": len(program["stages"]),
            "operations": sum(len(r["steps"]) for r in baseline["decision"]["routes"]),
            "missing_dependency": failures,
        }

    with admission(args.archive, args.native, construct) as receipt:
        args.out.mkdir()
        (args.out / "native.zip").write_bytes(state["raw"])
        print(receipt.stem, revision(), digest(state["raw"]))
        programs = {"base": state["program"]}
        if args.rename:
            g = renamed(state["graph"], args.rename)
            meta = dict(
                state["meta"],
                successor=digest(canonical([g.nodes, g.edges])),
                review={"disposition": "approved", "scope": "offline renaming control"},
            )
            programs["renamed"] = compile_effect(
                g, meta, args.rename[args.action], revision()
            )
        for key, a in programs.items():
            (args.out / (key + ".json")).write_bytes(canonical(a))
            print(key, a["canonical_sha256"], len(a["evidence"]["units"]))

        if args.score:
            from scripts.lifecycle_replay import score, transfer

            (score if args.rename else transfer)(args, programs)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("archive", type=Path)
    p.add_argument("native", type=Path)
    p.add_argument("out", type=Path)
    p.add_argument("action")
    p.add_argument("patch", type=Path, nargs="+")
    p.add_argument("--rename", type=json.loads)
    p.add_argument("--score", action="store_true")
    build(p.parse_args())
