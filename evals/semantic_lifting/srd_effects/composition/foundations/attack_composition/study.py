"""Compare printed dependencies with the exact installed typed release."""

import csv
from collections import Counter, defaultdict
from hashlib import sha256
import os
from pathlib import Path
import subprocess
import sys
import gate
from semantic_lifting.reviewed import canonical, digest, require, Review
from semantic_lifting.gold_space import read_gold
from ..components.components import location, measure
from .audit import membership, compare, report, repeat_evidence

here = Path(__file__).resolve().parent


def freeze():
    root = Path(os.environ["R"])
    f = root / os.environ["F"]
    installed = Path(os.environ["MVOUT"])
    physical = Path(os.environ["NSA"])
    files = dict(
        catalog=Path(os.environ["MSI"]),
        gold=installed / "projection.gold",
        roster=installed / "owned_attacks.json",
        physical=f / "printed_attacks/summary.json",
        decisions=physical / "decisions.json",
        segments=physical / "segments.json",
        reader=root / "semantic_lifting/owned_strikes.py",
        compiler=root / "semantic_lifting/common_program.py",
        space=root / "semantic_lifting/gold_space.py",
    )
    pins = {k: gate.digest(p) for k, p in files.items()}
    for key, repo, rev in (("engine", "E", "MTENGINE"), ("buddy", "FCR", "MVMERGE")):
        pins[key] = sha256(
            subprocess.check_output(
                ["git", "rev-parse", os.environ[rev] + "^{tree}"], cwd=os.environ[repo]
            )
        ).hexdigest()
    return pins


def run(out):
    pins = freeze()
    prior = here.parent / "component_roster/summary.json"

    def construct():
        old = gate.load(prior)
        printed = gate.load(here.parent / "printed_attacks/summary.json")
        root = Path(os.environ["MVOUT"])
        roster = gate.load(root / "owned_attacks.json")
        require(
            old["bundle"] == pins["roster"]
            and old["graph"] == pins["gold"] == roster["graph"],
            "roster release",
        )
        require(
            all(pins[k] == printed[k] for k in ("decisions", "segments")),
            "changed evidence",
        )
        g, _ = read_gold((root / "projection.gold").read_bytes(), pins["gold"])
        with open(os.environ["MSI"]) as stream:
            rows = list(csv.DictReader(stream))
        catalog = {r["id"]: r for r in rows}
        require(len(catalog) == len(rows), "catalog duplicate")
        audit = Path(os.environ["NSA"])
        records = gate.load(audit / "decisions.json")
        segments = gate.load(audit / "segments.json")
        if os.environ.get("PYTHONHASHSEED") == "93":
            records = dict(reversed(records.items()))
        witnesses = measure(g)
        titles = {}
        shared = set()
        for k, group in witnesses.items():
            for w in group:
                pos = location(w)
                r = records[pos]
                marker = pos + " " + w["section"] + " " + w["title"]
                require(
                    pos not in titles
                    and r["key"] == k
                    and r["owner"] == w["owner"] == catalog[k]["component_owner"]
                    and r["section"] == w["section"]
                    and marker in catalog[k]["printed_components"].split("|"),
                    "source mismatch",
                )
                titles[pos] = w["title"]
                if len(group) > 1:
                    shared.add(pos)
        require(
            titles.keys() == records.keys() == segments.keys()
            and len(titles) == printed["stats"]["labels"]
            and len(shared) == 6,
            "coverage",
        )
        refs = defaultdict(set)
        for e in g.edges:
            if e["predicate"] == "uses_concept":
                refs[e["subject"]].add(e["object"])
        grants = membership(roster, catalog, records)
        refused = 0
        for key, owner in sorted(grants.items()):
            action = roster["actors"][owner]["actions"][key]
            other = next(name for name in sorted(roster["actors"]) if name != owner)
            bad = dict(roster, actors={other: dict(actions={key: action})})
            try:
                membership(bad, catalog, records)
            except Review as error:
                require("foreign action" in str(error), "wrong refusal")
                refused += 1
        data = compare(records, segments, titles, shared, grants, refs)
        seq = data["sequences"]
        count = sum(i["state"] != "review" for i in seq.values())
        stats = dict(
            profiles=len(grants),
            owners=len(set(grants.values())),
            held=len(data["held"]),
            occurrences=len(titles),
            sequences=len(seq),
            simple=count,
            complex=len(seq) - count,
            refusals=refused,
        )
        require(
            all(stats[k] == old["stats"][k] for k in ("profiles", "owners", "held"))
            and refused == len(grants)
            and len(grants) + stats["held"] == printed["stats"]["attack_lines"],
            "action partition",
        )
        out.mkdir()
        repeats = {
            pos: r
            for pos, r in seq.items()
            if r["shape"] == "repeat" and r["state"] == "referenced"
        }
        terms = {
            pos: g.nodes[r["key"]].get("mechanics", {}) for pos, r in repeats.items()
        }
        for pos, r in repeats.items():
            r["evidence"] = repeat_evidence(r, segments[pos], terms[pos])
        require(
            len({r["owner"] for r in seq.values()}) == len(seq),
            "repeated sequence owner",
        )
        summary = dict(
            native=dict(Counter(r["evidence"] for r in repeats.values())),
            repetition=dict(
                Counter(
                    segments[pos].split(" makes ", 1)[1].split()[0] for pos in repeats
                )
            ),
            fields=dict(Counter("+".join(sorted(m)) or "none" for m in terms.values())),
            stats=stats,
            **report(data),
            decisions=digest(canonical(data)),
            catalog=pins["catalog"],
            inputs={
                name: gate.digest(here / name)
                for name in ("study.py", "audit.py", "plan.json")
            },
        )
        (out / "comparison.json").write_bytes(canonical(data))
        (out / "summary.json").write_bytes(canonical(summary) + b"\n")
        return stats

    with gate.experiment(
        "h4-attack-composition",
        here / "plan.json",
        prior,
        dict(coverage="dependencies"),
        pins,
        construct=construct,
    ) as receipt:
        print(receipt.stem, gate.load(receipt)["measurements"])


if __name__ == "__main__":
    run(Path(sys.argv[1]))
