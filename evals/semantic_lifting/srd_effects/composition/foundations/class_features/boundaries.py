"""Reconcile boundaries, never infer eligibility from names."""

from collections import Counter, defaultdict
from semantic_lifting.reviewed import require
from evals.semantic_lifting.srd_effects.composition.foundations.components.components import (
    page_index,
)
from evals.semantic_lifting.srd_effects.composition.foundations.advancement.tables import (
    table,
)
import re


def norm(t):
    return re.sub("[^a-z0-9]", "", t.casefold())


def attach(graph, heads, found, rows, review, book):
    pages = page_index(graph, book)
    ranks = {k for k, v in graph.nodes.items() if "class_level" in v}
    manual = {}
    for pos, keys in review.items():
        for k in keys:
            require(
                k not in manual and k not in found and k in ranks,
                "stale feature correction",
            )
            manual[k] = pos
    require(ranks - found.keys() == manual.keys(), "missing rank evidence")
    support = defaultdict(list)
    for k in sorted(found.keys() | manual.keys()):
        options = [manual[k]] if k in manual else sorted(found[k])
        level = graph.nodes[k].get("class_level")
        same = [p for p in options if level is None or heads[p]["rank"] == level]
        require(len(same) == 1, "ambiguous feature " + k)
        pos = same[0]
        head = heads[pos]
        require(
            rows[k]["definition_owner"] in ("", head["owner"]), "contradictory owner"
        )
        require(any(0 <= p - head["page"] <= 2 for p in pages[k]), "page drift " + k)
        kind = "review" if k in manual else "rank" if len(options) > 1 else "unit"
        graph.edges.append(
            dict(
                subject=k,
                predicate="feature_evidence_for",
                object=head["owner"],
                anchor=pos,
                rank=head["rank"],
                basis=kind,
            )
        )
        support[pos].append(k)
    require(support.keys() == heads.keys(), "unsupported heading")


def occurrences(job, branch, heads, rows):
    by_rank = defaultdict(list)
    names = defaultdict(dict)
    for k, head in heads.items():
        if head["job"] != job:
            continue
        level = head["rank"]
        if head["owner"] == branch:
            by_rank[level].append(k)
        else:
            label = norm(head["title"])
            require(
                head["owner"] == job and level not in names[label],
                "duplicate or foreign heading",
            )
            names[label][level] = k
    seen = set()
    out = []
    for rank, fields in sorted(rows.items()):
        text = fields["Class Features"]
        if text is None:
            continue
        for index, label in enumerate(text.split(", ")):
            name = norm(label.split(" (")[0])
            matches = []
            if name != "subclassfeature":
                levels = names.get(name, {})
                available = [i for i in levels if i <= rank]
                require(available, "missing prior feature " + label)
                position = levels[max(available)]
                matches.append(position)
                mode = "repeat" if position in seen else "first"
                require(
                    mode == "repeat" or rank == heads[position]["rank"],
                    "wrong initial rank",
                )
            else:
                mode = "branch"
            if name == "subclassfeature" or name == norm(job) + "subclass":
                require(by_rank[rank], "missing subclass")
                matches += sorted(by_rank[rank])
            seen.update(matches)
            out.append(
                dict(rank=rank, index=index, mode=mode, label=label, anchors=matches)
            )
    require(
        seen == {k for k, h in heads.items() if h["job"] == job}, "unreachable heading"
    )
    return out


def enrich(graph, heads, branches, rows):
    for job, branch in sorted(branches.items()):
        key = rows[job]["progression_table"]
        require(graph.links(job, "uses_progression") == {key}, "table link")
        node = graph.nodes[key]
        require("feature_index" not in node, "duplicate index")
        entries = occurrences(job, branch, heads, table(graph, key))
        node["feature_index"] = dict(
            job=job,
            branch=branch,
            entries=entries,
            headings={
                k: {n: v for n, v in h.items() if n != "point"}
                for k, h in heads.items()
                if h["job"] == job
            },
        )
        graph.edges.append(
            dict(
                subject=branch,
                predicate="subclass_of",
                object=job,
                basis="printed_header",
            )
        )


def measure(graph):
    anchors = {}
    entries = []
    by_key = {}
    roots = {}
    for node in graph.nodes.values():
        if "feature_index" not in node:
            continue
        ix = node["feature_index"]
        j, b = ix["job"], ix["branch"]
        require(
            j not in roots and graph.links(b, "subclass_of") == {j}, "branch ownership"
        )
        roots[j] = b
        require(not anchors.keys() & ix["headings"].keys(), "overlapping anchors")
        anchors.update(ix["headings"])
        require(
            ix["entries"]
            == occurrences(j, b, ix["headings"], table(graph, node["id"])),
            "rank drift",
        )
        entries.extend(ix["entries"])
    for edge in graph.edges:
        if edge["predicate"] != "feature_evidence_for":
            continue
        key, pos = edge["subject"], edge["anchor"]
        head = anchors[pos]
        require(
            edge["object"] == head["owner"]
            and edge["rank"] == head["rank"]
            and key not in by_key,
            "feature conflict",
        )
        by_key[key] = pos
    require(set(by_key.values()) == set(anchors), "unwitnessed feature")
    return dict(
        classes=len(roots),
        subclasses=len(set(roots.values())),
        headings=len(anchors),
        occurrences=len(entries),
        records=len(by_key),
        modes=Counter(i["mode"] for i in entries),
        branches=sum(v["job"] != v["owner"] for v in anchors.values()),
    )
