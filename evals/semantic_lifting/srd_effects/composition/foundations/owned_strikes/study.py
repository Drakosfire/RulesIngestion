"""Frozen construction controls and independent replay of reviewed transfers."""

from pathlib import Path
from hashlib import sha256
from copy import deepcopy
import os
import gate
import subprocess
import sys
from semantic_lifting import common_program, owned_strikes
from semantic_lifting.gold_space import read_gold
from semantic_lifting.reviewed import require, canonical, digest, Review
from ..graph_composition.study import check_programs
from .overlay import enrich

here = Path(__file__).resolve().parent


def freeze():
    r = Path(os.environ["R"])
    f = r / os.environ["F"]
    a = Path(os.environ["NSA"])
    files = dict(
        catalog=Path(os.environ["NSI"]),
        source=Path(os.environ["SRD"]),
        gold=Path(os.environ["PWDATA"]) / "projection.gold",
        decisions=a / "decisions.json",
        segments=a / "segments.json",
        audit=f / "printed_attacks/audit.py",
        reader=r / "semantic_lifting/gold_space.py",
        previous=f / "graph_composition/summary.json",
        comparator=f / "graph_composition/study.py",
        offers=r / "semantic_lifting/offers.py",
    )
    pins = {k: gate.digest(p) for k, p in files.items()}
    for key, repo, rev in (("engine", "E", "PBENGINE"), ("buddy", "FCR", "NSBUD")):
        pins[key] = sha256(
            subprocess.check_output(
                ["git", "rev-parse", os.environ[rev] + "^{tree}"], cwd=os.environ[repo]
            )
        ).hexdigest()
    return pins


def run(out):
    pins = freeze()
    prior = here.parent / "printed_attacks/summary.json"

    def construct():
        out.mkdir()
        data = Path(os.environ["PWDATA"]) / "projection.gold"
        g, units = read_gold(data.read_bytes(), pins["gold"])
        old = gate.load(here.parent / "graph_composition/summary.json")["programs"]
        artifact = data.with_name("items.json")
        require(
            gate.digest(artifact)
            == "ae700a194226bc0220365bbfb917611d35d42384920e067ac41ed550009a0da4",
            "prior equipment",
        )
        for key, p in gate.load(artifact)["programs"].items():
            checksum = digest(canonical(p))
            require(old.setdefault(key, checksum) == checksum, "equipment overlap")
        require(len(old) == 178, "prior scope")
        check_programs(g, units, old)
        proof = gate.load(prior)
        require(
            all(proof[k] == pins[k] for k in ("segments", "decisions")),
            "screen changed",
        )
        decisions = gate.load(Path(os.environ["NSA"]) / "decisions.json")
        strikes = {k: d for k, d in decisions.items() if "bonus" in d}
        controls = gate.load(here / "control.json")
        rules = gate.load(here / "roles.json")
        graph = enrich(g, units, rules, controls, pins["source"])
        rows, held = common_program.compile_all(graph, units)
        keys = {strikes[loc]["key"] for loc in controls}
        require(
            rows.keys() == old.keys() | keys and len(keys) == 2,
            str({k: held.get(k) for k in keys}),
        )
        for k in keys:
            t = rows[k]["program"]["ports"]["offer"]
            p = t["profile"]
            require(
                p["bonus"] == 5
                and p["damage"]
                == dict(average=6, kind="Piercing", dice=1, sides=6, modifier=3)
                and p["distances"] in ({"melee": [5]}, {"ranged": [80, 320]})
                and t["multiplier"] == 2,
                "control",
            )
        check_programs(graph, units, {**old, **{k: rows[k]["sha256"] for k in keys}})
        files = [
            Path(common_program.__file__),
            Path(owned_strikes.__file__),
            here / "roles.json",
            here / "overlay.py",
            here / "control.json",
        ]
        lock = {p.name: gate.digest(p) for p in files}
        (out / "freeze.json").write_bytes(canonical(lock) + b"\n")
        print("control profiles", len(keys), "prior", len(old), lock, flush=True)
        reader = owned_strikes.Reader(graph, units)
        mutations = 0
        for k in sorted(keys):
            for change in (
                "owner",
                "amount",
                "target",
                "evidence",
                "mode",
                "critical",
                "payment",
            ):
                bad = owned_strikes.Reader(graph, units)
                bad.links[k] = deepcopy(reader.links[k])
                bad.nodes = graph.nodes.copy()
                bad.nodes[k] = deepcopy(graph.nodes[k])
                links = bad.links[k]
                roles = {e["strike_role"]: e for e in links if "strike_role" in e}
                if change == "owner":
                    next(e for e in links if e["predicate"] == "component_of")[
                        "object"
                    ] = k
                elif change == "amount":
                    bad.nodes[k]["strike_fields"]["damage"]["amount"] += 1
                elif change == "target":
                    roles["target"]["strike_term"]["count"] = 2
                elif change == "evidence":
                    bad.refs[k].clear()
                elif change == "mode":
                    links.remove(roles.get("melee") or roles["ranged"])
                elif change == "critical":
                    ref = roles["critical_damage"]["object"]
                    bad.nodes[ref] = deepcopy(bad.nodes[ref])
                    bad.nodes[ref]["mechanics"]["modifier_applications"] = 2
                elif change == "payment":
                    roles["payment"]["strike_term"]["amount"] = 0
                try:
                    bad.compile(k, common_program.SCHEMA)
                except Review:
                    mutations += 1
                else:
                    raise ValueError("accepted " + change)
        attempted = 0
        for loc, d in strikes.items():
            if loc in controls:
                continue
            require(d["key"] not in rows, "unreviewed strike")
            if d["context"] == "simple":
                attempted += 1
        from .transfer import attempt

        return attempt(
            g,
            units,
            strikes,
            controls,
            rules,
            pins,
            old,
            rows,
            data,
            out,
            lock,
            mutations,
        )

    with gate.experiment(
        "h4-owned-strikes",
        here / "plan.json",
        prior,
        dict(components="owned_strikes"),
        pins,
        construct=construct,
    ) as receipt:
        print(receipt.stem, gate.load(receipt)["measurements"])


if __name__ == "__main__":
    run(Path(sys.argv[1]))
