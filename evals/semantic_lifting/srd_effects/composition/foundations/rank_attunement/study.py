"""Exercise the admitted source comparison. No item use is authorized here."""

import os
from pathlib import Path
import gate

import csv
import sys
from collections import Counter, defaultdict
from semantic_lifting.gold_space import read_gold, project_gold
from semantic_lifting.reviewed import canonical, digest, require, Review
from semantic_lifting.rank_payments import compile_payments
from ..definitions.study import surface
from ..definitions.projection import measure
from ..graph_composition.study import check_programs
from .reader import columns, subtitle, align

here = Path(__file__).resolve().parent


def freeze():
    f = here.parent
    paths = dict(
        book=os.environ["SRD"],
        gold=os.environ["ATG"],
        index=os.environ["ATINDEX"],
        definitions=f / "definitions/source.py",
        owners=f / "definitions/projection.py",
        anchor_check=f / "definitions/qualify.py",
        witnesses=f / "definitions/review.json",
        controls=f / "graph_composition/summary.json",
        earlier=f / "rank_payment_worker/summary.json",
        capacity=f / "rank_pools/summary.json",
        directed=os.environ["ATCTRL"],
    )
    return {key: gate.digest(value) for key, value in paths.items()}


def admitted(pins, **kwargs):
    return gate.experiment(
        "h4-rank-attunement",
        here / "plan.json",
        here.parent / "definitions/summary.json",
        dict(population="requirements"),
        pins,
        **kwargs,
    )


def run(out):
    pins = freeze()

    def construct():
        out.mkdir()
        file = Path(os.environ["ATG"])
        g, units = read_gold(file.read_bytes(), pins["gold"])
        sources = gate.load(file)["graph"]["sources"]
        roots, owners = measure(g)
        old = gate.load(here.parent / "definitions/summary.json")
        require(Counter(roots.values()) == old["population"], "incorrect population")
        with open(os.environ["ATINDEX"]) as f:
            items = {
                r["id"]: r
                for r in csv.DictReader(f)
                if r["source_family"] == "magic item"
            }
        require(
            items.keys() == {k for k, v in roots.items() if v == "magic item"},
            "missing roots",
        )
        book = os.environ["SRD"]
        titles = surface(book)[0]["magic item"]
        loc = {(h.page, h.x, h.y): h for h in titles}
        require(len(loc) == len(titles) == len(items) == 258, "title coverage")
        spans = columns(book, {h.page for h in titles})
        controls = {
            "Amulet of Health": "required",
            "Staff of Healing": "restricted",
            "Bag of Holding": "no_header_requirement",
        }
        pages = defaultdict(list)
        for ref in units:
            if ref in g.evidence:
                pages[g.evidence[ref].get("pdf_page")].append(ref)
        hits = {}
        overlay = []
        gaps = {}
        observed = Counter()
        comparisons = Counter()
        refusals = 0
        rule = "magic_item_attunement"
        for k, row in sorted(
            items.items(), key=lambda x: x[1]["source_title"] not in controls
        ):
            w = g.nodes[k]["definition_witness"]
            h = loc.pop((w["page"], w["x"], w["y"]))
            require(
                row["source_title"] == h.label
                and row["source_location"] == f"{h.page}@{h.x},{h.y}",
                "catalog mismatch",
            )
            lines = subtitle(h, spans)

            def read(title, data):
                return align(g, data, k, title, pins["book"], lines, pages[h.page])

            result, why = read(h, units)
            linked = rule in g.links(k, "uses_concept")
            require(linked == (rule in row["concept_refs"].split("|")), "link drift")
            state = result["state"] if result else "held"
            observed[state] += 1
            comparisons[f"{state}_{'linked' if linked else 'unlinked'}"] += 1
            if h.label in controls:
                require(controls[h.label] == state, "control " + h.label + " " + why)
                hits[h.label] = state
                for changed in (dict(x=h.x + 1), dict(label="Other")):
                    try:
                        read(type(h)(**(vars(h) | changed)), units)
                    except Review:
                        refusals += 1
                    else:
                        raise Review("changed locator accepted")
                require(not read(h, {})[0], "missing evidence")
                refusals += 1
            else:
                require(hits == controls, "controls first")
            if not result:
                gaps[k] = dict(title=h.label, reason=why, lines=lines)
                continue
            overlay.append(
                dict(
                    subject=k,
                    predicate="item_requirement_evidence",
                    object=rule,
                    **result,
                )
            )
        (out / "gaps.json").write_bytes(canonical(gaps))
        (out / "relations.json").write_bytes(canonical(overlay))
        require(not loc and hits == controls and refusals == 9, "missing controls")
        g.edges.extend(overlay)
        raw = project_gold(
            g,
            units,
            release=sources["release"],
            overlays=sources["overlays"] + [digest(canonical(overlay))],
        )
        g, units = read_gold(raw, digest(raw))
        result = [e for e in g.edges if e["predicate"] == "item_requirement_evidence"]
        require(
            sorted(result, key=canonical) == sorted(overlay, key=canonical), "lost edge"
        )
        preserved, _ = check_programs(
            g,
            units,
            gate.load(here.parent / "graph_composition/summary.json")["programs"],
        )
        require(
            digest(canonical(compile_payments(g, units))) == pins["directed"],
            "payment drift",
        )
        stats = dict(
            headings=len(titles),
            prior=len(preserved),
            evidence=len(owners),
            source_items=len(items),
            overlap=sum(r["kind"] != "magic item" for r in items.values()),
            required=observed["required"],
            unrestricted=observed["no_header_requirement"],
            restricted=observed["restricted"],
            negative=refusals,
            transferred=len(result) - len(hits),
            reciprocal_header=sum(x["basis"] == "reciprocal_header" for x in result),
            header_only=sum(x["basis"] == "header_only" for x in result),
            held=len(gaps),
        )
        require(
            (stats["prior"], stats["evidence"], stats["overlap"]) == (174, 1292, 10),
            "prior drift",
        )
        require(not gaps and len(result) == len(items), "unreconciled item")
        for edge in result:
            present = rule in g.links(edge["subject"], "uses_concept")
            require(
                present == (edge["state"] != "no_header_requirement"),
                "topic discrepancy",
            )
        restricted = sorted(e["subject"] for e in result if e["state"] == "restricted")
        require(freeze() == pins, "input drift")
        (out / "projection.gold").write_bytes(raw)
        (out / "summary.json").write_bytes(
            canonical(
                dict(
                    stats=stats,
                    comparison=dict(comparisons),
                    restricted=restricted,
                    reader=gate.digest(here / "reader.py"),
                    roles=digest(canonical(overlay)),
                    graph=digest(raw),
                )
            )
            + b"\n"
        )
        return stats

    with admitted(pins, construct=construct) as receipt:
        print(receipt.stem, gate.load(receipt)["measurements"])


if __name__ == "__main__":
    run(Path(sys.argv[1]).resolve())
