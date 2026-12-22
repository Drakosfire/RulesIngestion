"""Offline inventory. No rule-execution or extraction authority."""

import argparse
import csv
import json
import os
import re
import sys
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path

from scripts.h4_transfer import descriptor
from scripts.lifecycle_build import revision
from semantic_lifting.decision_graph import project
from semantic_lifting.derive import derive
from semantic_lifting.lifecycle import compile_effect
from semantic_lifting.srd_program import Review

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "evals/semantic_lifting/srd_effects/spell_coverage"
FILES = [
    "semantic_lifting/decision_graph.py",
    "semantic_lifting/derive.py",
    "semantic_lifting/lifecycle.py",
    "scripts/h4_transfer.py",
    "scripts/lifecycle_replay.py",
    "src/lib.rs",
    "src/operations.rs",
    "src/lifecycle.rs",
    "src/controls.in",
    "src/lifecycle.in",
]


def admission(archive, construct=None):
    om = Path(os.environ["OM"])
    sys.path.insert(0, str(om))
    from Research.preflight import gate

    frozen = {
        k: gate.digest((Path(os.environ["RE"]) if k.startswith("src/") else ROOT) / k)
        for k in FILES
    }
    frozen.update(
        graph=gate.digest(archive),
        protocol=gate.digest(om / "Research/preflight/spell-coverage.md"),
    )
    return gate.experiment(
        "srd-spell-coverage",
        DATA / "plan.json",
        archive,
        {"graph": "native5", "inventory": "mechanical"},
        frozen,
        check=construct is None,
        construct=construct,
    )


def read_review(lines, codes):
    result = {}
    for line in lines:
        description, _, gm = line.strip().partition("|")
        name, keys, note = re.split(r" ([A-Z]+) ", description, maxsplit=1)
        if (
            name in result
            or len(keys) != len(set(keys))
            or set(keys) - codes
            or not note
        ):
            raise ValueError(line)
        result[name] = (set(keys), note, gm)
    return result


def validate(spells, review):
    levels = Counter(s["level"] for s in spells.values())
    if (
        len(spells) != 339
        or len(review) != 339
        or {s["name"] for s in spells.values()} != review.keys()
        or levels != dict(enumerate([27, 57, 57, 42, 34, 38, 31, 20, 17, 16]))
    ):
        raise ValueError("inventory mismatch")


def page_refs(archive, pdf):
    from zipfile import ZipFile

    pages = {}
    with ZipFile(archive) as z:
        for path in z.namelist():
            if path.startswith("rules_graph/srd-") and path.endswith("-gold.json"):
                for ref in json.loads(z.read(path))["evidence"].values():
                    key = ref["id"]
                    if key.startswith("pdf:"):
                        page = ref["pdf_page"]
                        if not key.startswith(f"pdf:{pdf}:{page}:") or not ref.get(
                            "text_anchor"
                        ):
                            raise ValueError(key)
                        pages[key] = page
    return pages


def inventory(graph, review, cap, pages):
    spells = {k: v for k, v in graph.nodes.items() if v.get("kind") == "Spell"}
    validate(spells, review)
    try:
        validate(dict(list(spells.items())[1:]), review)
    except ValueError:
        pass
    else:
        raise ValueError("incomplete inventory accepted")
    edges = defaultdict(set)
    for e in graph.edges:
        edges[e["subject"], e["predicate"]].add(e["object"])
    owned = [r for k in spells for r in edges[k, "has_rule"]]
    if len(set(owned)) != 797 or not all(edges[k, "has_rule"] for k in spells):
        raise ValueError("ownership")
    citations = {}
    for k in sorted(set(owned) | spells.keys()):
        refs = edges[k, "supported_by"]
        if not refs or any(r not in graph.evidence and r not in pages for r in refs):
            raise ValueError("missing source reference " + k)
        citations[k] = sorted(refs)
    if set.union(*(x[0] for x in review.values())) != cap.keys() - {"Q"} or not any(
        "concentration" in s.get("duration", "").lower() for s in spells.values()
    ):
        raise ValueError("inactive capability")
    return (spells, edges, citations, pages), {
        "spells": len(spells),
        "levels": 10,
        "owned": len(set(owned)),
        "evidence": len(citations),
        "negative": 1,
        "capabilities": len(cap),
        "reviews": len(review),
    }


def probe(graph, meta, key, rev, pins):
    routes = derive(graph, meta, key, rev)["decision"]["routes"]
    holds = [r["id"] + "=" + r["hold"] for r in routes if r["hold"] is not None]
    if holds:
        return " / ".join(holds), "blocked upstream", ""
    try:
        sha = compile_effect(graph, meta, key, rev)["canonical_sha256"]
    except Review as exc:
        return "compiled", str(exc), ""
    return "compiled", "pinned" if sha in pins else "unverified", sha


def write(out, name, rows):
    with (out / (name + ".csv")).open("w", newline="", encoding="utf8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def joined(xs):
    return " ".join(sorted(set(xs)))


def portfolio(req, manual, order):
    done = set()
    for code in order:
        done.add(code)
        touched = {s for s in req if code in req[s]}
        marginal = {s for s in touched if req[s] <= done}
        yield {
            "code": code,
            "reach": len(touched),
            "sole": sum(req[s] == {code} for s in touched - manual),
            "other_required": sum(len(req[s]) > 1 for s in touched),
            "with_judgment": len(touched & manual),
            "added": len(marginal - manual),
            "added_if_adjudicated": len(marginal),
            "cumulative": sum(req[s] <= done for s in req.keys() - manual),
            "cohort": joined(marginal - manual),
        }


def report(out, graph, meta, items, review, cap):
    spells, edges, citations, pdf_pages = items
    rev = revision()
    pins = json.loads(
        (Path(os.environ["RE"]) / "src/lifecycle.in").read_text().replace(",\n]", "]")
    )
    rows = []
    details = []
    manual = set()
    req = {}
    refs = []
    for k, s in sorted(spells.items(), key=lambda kv: (kv[1]["level"], kv[1]["name"])):
        keys, note, gm = review[s["name"]]
        keys = keys.copy()
        if "concentration" in s.get("duration", "").lower():
            keys.add("Q")
        req[k] = keys
        if gm:
            manual.add(k)
        rules = edges[k, "has_rule"]
        fields = set()
        concepts = set()
        pages = set()
        mixed = []
        only = []
        for r in sorted(rules | {k}):
            node = graph.nodes[r]
            concepts.update(edges[r, "uses_concept"])
            fields.update("mechanics." + f for f in node.get("mechanics", {}))
            fields.update(
                set(node)
                - {
                    "id",
                    "type",
                    "kind",
                    "name",
                    "claim",
                    "mechanics",
                    "school",
                    "classes",
                }
            )
            n = sum(u in pdf_pages for u in citations[r])
            if n:
                (only if n == len(citations[r]) else mixed).append(r)
            for unit in citations[r]:
                page = (
                    pdf_pages[unit]
                    if unit in pdf_pages
                    else graph.evidence[unit]["pdf_page"]
                )
                pages.add(str(page))
                refs.append(
                    {
                        "spell": k,
                        "node": r,
                        "page": page,
                        "kind": "anchor" if unit in pdf_pages else "joined",
                        "unit": unit,
                    }
                )
        first, life, sha = probe(graph, meta, k, rev, pins)
        absent = []
        # These joins are diagnostics. A linked concept can modify, rather than invoke, a roll.
        conflicts = []
        for code, concept in (
            ("S", "saving_throw"),
            ("A", "attack_roll"),
            ("U", "spell_higher_slot_level"),
            ("Q", "concentration"),
        ):
            if code == "U" and not s["level"]:
                continue
            if (code in keys) != (concept in concepts):
                conflicts.append(
                    code + ("_link_only" if concept in concepts else "_review_only")
                )

        for code in sorted(keys):
            label, operation, pattern = cap[code]
            fs = joined(f for f in fields if re.search(pattern, f))
            cs = joined(c for c in concepts if re.search(pattern, c))
            if not (fs or cs):
                absent.append(code)
            details.append(
                {
                    "spell": k,
                    "code": code,
                    "requirement": label,
                    "qualification_needed": operation,
                    "field_signals": fs,
                    "concept_signals": cs,
                    "signal": "both"
                    if fs and cs
                    else "field"
                    if fs
                    else "concept"
                    if cs
                    else "inspect source",
                }
            )
        rows.append(
            {
                "name": s["name"],
                "level": s["level"],
                "spell": k,
                "focus": note,
                "judgment": gm,
                "needs": " / ".join(cap[c][0] for c in sorted(keys)),
                "codes": "".join(sorted(keys)),
                "duration": s.get("duration", ""),
                "missing_header": joined(
                    f
                    for f in ("components", "duration", "casting_time", "range")
                    if not s.get(f)
                ),
                "no_key_signal": joined(absent),
                "join_checks": joined(conflicts),
                "initial": first,
                "lifecycle": life,
                "program": sha,
                "anchor_only": joined(only),
                "mixed_refs": joined(mixed),
                "pages": joined(pages),
                "owned": joined(rules),
                "field_inventory": joined(fields),
                "concept_inventory": joined(concepts),
            }
        )
    if {r["name"] for r in rows if r["initial"] == "compiled"} != {
        "Sleep",
        "Hideous Laughter",
        "Thunderwave",
    } or {r["name"] for r in rows if r["lifecycle"] == "pinned"} != {
        "Sleep",
        "Hideous Laughter",
    }:
        raise ValueError("consumer baseline drift")
    write(out, "spells", rows)
    write(out, "signals", details)
    write(out, "sources", refs)
    write(
        out,
        "sequence",
        [dict(family=cap[r["code"]][0], **r) for r in portfolio(req, manual, cap)],
    )
    write(
        out,
        "overlaps",
        [
            {"left": a, "right": b, "both": sum({a, b} <= v for v in req.values())}
            for a, b in combinations(cap, 2)
        ],
    )
    print(
        Counter(r["initial"] for r in rows).most_common(4),
        Counter(r["lifecycle"] for r in rows).most_common(4),
    )
    print(
        "judgment",
        len(manual),
        "links",
        len(details),
        "citations",
        len(refs),
        "compiler",
        rev,
    )


def run(archive, out):
    cap = {
        k: (name, op, pattern)
        for k, name, op, pattern in (
            line.split("|", 3)
            for line in (DATA / "families.txt").read_text().splitlines()
        )
    }
    review = read_review((DATA / "review.txt").read_text().splitlines(), cap.keys())
    state = {}

    def construct():
        raw = archive.read_bytes()
        graph, meta = project(raw, descriptor(raw))
        items, counts = inventory(graph, review, cap, page_refs(archive, meta["pdf"]))
        state.update(graph=graph, meta=meta, items=items)
        return counts

    with admission(archive, construct) as receipt:
        out.mkdir(parents=True, exist_ok=False)
        report(out, **state, review=review, cap=cap)
        print(receipt.stem)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    if args.out:
        run(args.archive, args.out)
    else:
        with admission(args.archive):
            print("admitted plan")
