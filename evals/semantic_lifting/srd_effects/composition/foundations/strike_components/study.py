"""Measure typed hits against the installed profile set and physical evidence."""

import csv
from copy import deepcopy
from hashlib import sha256
import os
from pathlib import Path
import subprocess
import sys

import gate

from semantic_lifting import common_program, owned_strikes
from semantic_lifting.gold_space import project_gold, read_gold
from semantic_lifting.reviewed import canonical, digest, require, Review
from ..owned_strikes.transfer import source_agrees
from ..printed_attacks.audit import HIT
from .overlay import apply

here = Path(__file__).resolve().parent


def freeze():
    r = Path(os.environ["R"])
    f = r / os.environ["F"]
    a = Path(os.environ["NSA"])
    root = Path(os.environ["NJOUT"])
    files = dict(
        catalog=Path(os.environ["MXI"]),
        source=Path(os.environ["SRD"]),
        gold=root / "projection.gold",
        roster=root / "owned_attacks.json",
        decisions=a / "decisions.json",
        segments=a / "segments.json",
        audit=f / "printed_attacks/audit.py",
        overlay=f / "owned_strikes/overlay.py",
        roles=f / "owned_strikes/roles.json",
        compiler=r / "semantic_lifting/common_program.py",
        reader=r / "semantic_lifting/gold_space.py",
        offers=r / "semantic_lifting/offers.py",
    )
    pins = {k: gate.digest(p) for k, p in files.items()}
    for key, repo, rev in (("engine", "E", "NJENGINE"), ("buddy", "FCR", "MXBUD")):
        pins[key] = sha256(
            subprocess.check_output(
                ["git", "rev-parse", os.environ[rev] + "^{tree}"], cwd=os.environ[repo]
            )
        ).hexdigest()
    return pins


def implementation():
    files = [
        Path(owned_strikes.__file__),
        here / "overlay.py",
        here / "control.json",
        here / "study.py",
    ]
    return {p.name: gate.digest(p) for p in files}


def agrees(text, mode, profile):
    # Reuse the prior independent verifier on each printed amount. No text enters the compiler.
    match = HIT.search(text)
    if not match or not text.endswith("."):
        return False
    parts = text[match.start(1) : -1].split(" plus ")
    pools = profile["damage"]["components"]
    return len(parts) == len(pools) == 2 and all(
        source_agrees(
            text[: match.start(1)] + part + ".", mode, dict(profile, damage=pool)
        )
        for part, pool in zip(parts, pools, strict=True)
    )


def verify(g, u, decisions, segments, entries, previous):
    rows, holds = common_program.compile_all(g, u)
    selected = {decisions[loc]["key"] for loc in entries}
    require(
        len(selected) == len(entries) and not selected.intersection(previous), "overlap"
    )
    require(
        rows.keys() == previous.keys() | selected,
        str({k: holds.get(k) for k in selected - rows.keys()}),
    )
    require(all(rows[k] == v for k, v in previous.items()), "prior proof drift")
    for loc in entries:
        d = decisions[loc]
        row = rows[d["key"]]
        offer = row["program"]["ports"]["offer"]
        profile = offer["profile"]
        require(
            profile["owner"] == d["owner"]
            and agrees(segments[loc], d["mode"], profile)
            and offer["multiplier"] == 2
            and offer["cost"] == {"amount": 1, "pool": "action"}
            and digest(canonical(row["program"])) == row["sha256"],
            "source mismatch " + loc,
        )
    return rows, holds


def refuse_changes(graph, units, keys):
    reader = owned_strikes.Reader(graph, units)
    refused = 0
    for key in sorted(keys):
        old = reader.nodes[key]
        for change in ("missing", "swapped", "repeated", "kind", "amount", "owner"):
            node = deepcopy(old)
            parts = node["strike_fields"]["damage"]
            if change == "missing":
                parts.pop()
            elif change == "swapped":
                parts.reverse()
            elif change == "repeated":
                parts.append(parts[0])
            elif change == "kind":
                parts[1]["type"] += "x"
            elif change == "amount":
                parts[1]["amount"] += 1
            else:
                node["component_witnesses"][0]["owner"] += "x"
            try:
                reader.nodes[key] = node
                reader.compile(key, common_program.SCHEMA)
            except Review:
                refused += 1
            else:
                raise ValueError("mutation accepted " + change)
            finally:
                reader.nodes[key] = old
    return refused


def run(out):
    pins = freeze()
    prior = here.parent / "strike_roster/summary.json"

    def construct():
        out.mkdir()
        root = Path(os.environ["NJOUT"])
        source = root / "projection.gold"
        graph, units = read_gold(source.read_bytes(), pins["gold"])
        installed = gate.load(root / "owned_attacks.json")
        require(
            installed["graph"] == pins["gold"]
            and installed["source"] == pins["source"],
            "release",
        )
        old, old_holds = common_program.compile_all(graph, units)
        programs = installed["programs"]
        require(
            len(old) == 347
            and len(programs) == 169
            and all(old[k]["program"] == p for k, p in programs.items()),
            "prior bodies",
        )
        a = Path(os.environ["NSA"])
        decisions = {
            k: v for k, v in gate.load(a / "decisions.json").items() if "bonus" in v
        }
        segments = gate.load(a / "segments.json")
        with Path(os.environ["MXI"]).open() as stream:
            catalog = {
                row["id"]: row
                for row in csv.DictReader(stream)
                if row["related_capability"].startswith("printed attack ")
            }
        require(
            len(decisions) == len(catalog) == 429
            and catalog.keys() == {d["key"] for d in decisions.values()}
            and catalog.keys() & old.keys() == programs.keys(),
            "catalog",
        )
        for loc, d in decisions.items():
            row = catalog[d["key"]]
            require(
                row["component_owner"] == d["owner"]
                and loc
                in {s.strip().split()[0] for s in row["printed_components"].split("|")},
                "witness " + loc,
            )
        population = {k for k, d in decisions.items() if d["context"] == "two_parts"}
        controls = gate.load(here / "control.json")
        rules = gate.load(here.parent / "owned_strikes/roles.json")
        require(
            len(population) == 96
            and len(controls) == 2
            and controls.keys() < population
            and {decisions[k]["mode"] for k in controls} == {"melee", "ranged"},
            "scope",
        )
        first = apply(graph, units, decisions, rules, controls, pins["source"], {})
        control_rows, _ = verify(first, units, decisions, segments, controls, old)
        lock = implementation()
        require(lock == gate.load(here / "freeze.json"), "implementation changed")
        print("Verified controls and 347 earlier programs", lock, flush=True)
        transfers = gate.load(here / "transfer.json")
        revisions = gate.load(here / "revisions.json")
        require(
            transfers.keys() == population - controls.keys()
            and revisions.keys() <= transfers.keys(),
            "coverage",
        )
        if os.environ.get("PYTHONHASHSEED") == "93":
            transfers = dict(reversed(list(transfers.items())))
        updated = apply(
            first, units, decisions, rules, transfers, pins["source"], revisions
        )
        rows, holds = verify(
            updated, units, decisions, segments, transfers, control_rows
        )
        keys = rows.keys() - old.keys()
        require(
            {k: v for k, v in holds.items() if k not in keys}
            == {k: v for k, v in old_holds.items() if k not in keys},
            "unrelated holds",
        )
        sources = gate.load(source)["graph"]["sources"]
        raw = project_gold(
            updated,
            units,
            release=sources["release"],
            overlays=sources["overlays"]
            + [digest(canonical([controls, rules, transfers, revisions]))],
        )
        reopened, u = read_gold(raw, digest(raw))
        require(common_program.compile_all(reopened, u) == (rows, holds), "reopen")
        refused = refuse_changes(reopened, u, keys)
        subset = {k: rows[k] for k in keys}
        profiles = [v["program"]["ports"]["offer"]["profile"] for v in subset.values()]
        counts = dict(
            prior=len(old),
            controls=len(controls),
            attempted=len(transfers),
            transferred=len(keys) - len(controls),
            checked=len(keys),
            refused=refused,
            owners=len({p["owner"] for p in profiles}),
            fixed=sum(
                "fixed" in part for p in profiles for part in p["damage"]["components"]
            ),
            ranged=sum("ranged" in p["distances"] for p in profiles),
            melee=sum("melee" in p["distances"] for p in profiles),
        )
        body = canonical(subset)
        summary = dict(
            stats=counts,
            graph=digest(raw),
            profiles=digest(body),
            catalog=pins["catalog"],
            inputs={
                name: gate.digest(here / name)
                for name in (
                    "plan.json",
                    "freeze.json",
                    "transfer.json",
                    "revisions.json",
                )
            },
        )
        (out / "summary.json").write_bytes(canonical(summary) + b"\n")
        (out / "projection.gold").write_bytes(raw)
        (out / "profiles.json").write_bytes(body)
        return counts

    with gate.experiment(
        "h4-strike-components",
        here / "plan.json",
        prior,
        dict(damage="components"),
        pins,
        construct=construct,
    ) as receipt:
        print(receipt.stem, gate.load(receipt)["measurements"])


if __name__ == "__main__":
    run(Path(sys.argv[1]))
