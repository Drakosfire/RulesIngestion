"""A reviewed graph supplies the predicate, offer and independently defined effect."""

from pathlib import Path
from hashlib import sha256
import os
import sys
import subprocess
import gate
from semantic_lifting.owned_strikes import Reader
from semantic_lifting import common_program
from semantic_lifting.reviewed import Review, require, canonical, digest, Slice
from semantic_lifting.gold_space import read_gold, project_gold
from ..owned_strikes.transfer import source_agrees
from .overlay import enrich

here = Path(__file__).resolve().parent


def freeze():
    root = Path(os.environ["R"])
    f = root / os.environ["F"]
    installed = Path(os.environ["CAOUT"])
    physical = Path(os.environ["NSA"])
    files = dict(
        catalog=Path(os.environ["CDI"]),
        gold=installed / "projection.gold",
        roster=Path(os.environ["CCOUT"]) / "owned_attacks.json",
        composition=f / "attack_composition/comparison.json",
        earlier=f / "choice_roster/summary.json",
        permissions=f / "owned_strikes/roles.json",
        physical=f / "printed_attacks/summary.json",
        decisions=physical / "decisions.json",
        segments=physical / "segments.json",
        reader=Path(os.environ["ZZ"]) / "before-conditional-reader.py",
        compiler=root / "semantic_lifting/common_program.py",
        conditions=root / "semantic_lifting/areas.py",
        payments=root / "semantic_lifting/repeated_offers.py",
        owner=f / "strike_roster/roster.py",
        printed_reader=f / "printed_attacks/audit.py",
        inventory=f / "components/components.py",
        projector=f / "attack_composition/audit.py",
        earlier_catalog=f / "attack_composition/summary.json",
        decisions_by_owner=f / "conditional_hit_evidence/comparison.json",
        shape=f / "conditional_hit_evidence/review.json",
        projection=f / "owned_strikes/overlay.py",
        proof=f / "owned_strikes/transfer.py",
        space=root / "semantic_lifting/gold_space.py",
    )
    pins = {k: gate.digest(p) for k, p in files.items()}
    for key, repo, rev in (("engine", "E", "CBENGINE"), ("buddy", "FCR", "CCMERGE")):
        pins[key] = sha256(
            subprocess.check_output(
                ["git", "rev-parse", os.environ[rev] + "^{tree}"], cwd=os.environ[repo]
            )
        ).hexdigest()
    return pins


def frozen():
    return {
        k: gate.digest(here / k)
        for k in (
            "plan.json",
            "control.json",
            "policy.json",
            "overlay.py",
            "study.py",
            "../../../../../../semantic_lifting/owned_strikes.py",
            "../../../../../../semantic_lifting/common_program.py",
        )
    }


def validate(rows, locs, expected, source, tiers):
    for loc in locs:
        candidate = expected[loc]
        k = candidate["key"]
        require(k in rows, "no offer " + loc)
        offer = rows[k]["program"]["ports"]["offer"]
        profile = offer["profile"]
        base, sep, tail = source[loc].partition(" If the target is a ")
        ceiling = candidate["ceiling"]
        require(
            not rows[k]["program"]["held"]
            and profile["owner"] == candidate["owner"]
            and sep
            and tail == ceiling + " or smaller creature, it has the Prone condition."
            and source_agrees(base, candidate["mode"], profile),
            "source disagreement " + loc,
        )
        require(
            profile["on_hit"]
            == dict(
                when=dict(
                    property="size",
                    domain=tiers,
                    accept=tiers[: tiers.index(ceiling) + 1],
                ),
                grant=dict(label="Prone", until="stand", near=5, stand=2, crawl=1),
            ),
            "different condition",
        )
    return {expected[loc]["key"] for loc in locs}


def refuse(g, u, keys, policy):
    # Reuse the frozen graph, editing only reader-local facts. Deliberately
    # re-sign invalid shapes too, so validation must go beyond stale pins.
    total = 0
    for key in sorted(keys):
        reader = Reader(g, u)
        outgoing = reader.links[key]
        for trial in (
            "unbound",
            "owner",
            "missing",
            "foreign",
            "unknown",
            "duplicate",
            "immunity",
            "termination",
            "detached",
            "movement",
        ):
            reader.nodes = g.nodes.copy()
            reader.nodes[key] = dict(g.nodes[key])
            reader.links[key] = [dict(e) for e in outgoing]
            edges = reader.links[key]
            roles = {e.get("strike_role"): e for e in edges}
            if trial == "unbound":
                reader.nodes[policy["domain"]] = dict(
                    g.nodes[policy["domain"]], ordered_property={}
                )
            elif trial == "owner":
                next(e for e in edges if e["predicate"] == "component_of")["object"] = (
                    policy["domain"]
                )
            elif trial == "missing":
                edges.remove(roles["hit_grant"])
            elif trial == "foreign":
                roles["hit_grant"]["object"] = policy["domain"]
            elif trial == "unknown":
                roles["hit_filter"]["strike_term"] = {"maximum": "absent"}
            elif trial == "duplicate":
                edges.append(roles["hit_filter"])
            elif trial == "immunity":
                reader.nodes[policy["immunity"]] = dict(
                    g.nodes[policy["immunity"]], prevents_condition=False
                )
            elif trial == "termination":
                roles["hit_grant"]["strike_term"] = dict(
                    condition="Prone", impairment_ends="turn"
                )
            elif trial == "movement":
                roles["hit_movement"]["object"] = policy["domain"]
            links = g.edges
            if trial == "detached":
                links = [
                    e
                    for e in g.edges
                    if not (
                        e["subject"] == policy["condition"]
                        and e["predicate"] == "has_rule"
                    )
                ]
            reader.graph = Slice(reader.nodes, links, g.evidence)
            try:
                if trial != "unbound":
                    reader.nodes[key]["strike_review"] = reader.proof(key)[0]
                reader.compile(key, common_program.SCHEMA)
            except (Review, KeyError, ValueError, TypeError, IndexError):
                total += 1
            else:
                raise Review("accepted " + trial)
    return total


def run(out):
    pins = freeze()
    prior = here.parent / "conditional_hit_evidence/summary.json"

    def construct():
        evidence = gate.load(prior)
        require(
            evidence["decisions"] == pins["decisions_by_owner"]
            and evidence["graph"] == pins["gold"]
            and evidence["catalog"] == pins["catalog"],
            "prior",
        )
        expected = gate.load(prior.parent / "comparison.json")["candidates"]
        review = gate.load(prior.parent / "review.json")
        tiers = review["tiers"]
        rawpath = Path(os.environ["CAOUT"]) / "projection.gold"
        g, u = read_gold(rawpath.read_bytes(), pins["gold"])
        meta = gate.load(rawpath)["graph"]["sources"]
        roster = gate.load(Path(os.environ["CCOUT"]) / "owned_attacks.json")
        rules = gate.load(here.parent / "owned_strikes/roles.json")
        policy = gate.load(here / "policy.json")
        segments = gate.load(Path(os.environ["NSA"]) / "segments.json")
        base, _ = common_program.compile_all(g, u)
        require(
            len(base) == 505
            and all(base[k]["program"] == v for k, v in roster["programs"].items()),
            "baseline",
        )
        controls = gate.load(here / "control.json")
        require(controls.keys() == review["controls"].keys(), "control set")
        first = enrich(g, u, roster["source"], rules, policy, controls)
        pilot, held = common_program.compile_all(first, u)
        print(
            "pilot",
            [(k, held.get(k)) for k in [expected[x]["key"] for x in controls]],
            flush=True,
        )
        seed = validate(pilot, controls, expected, segments, tiers)
        require(
            pilot.keys() == base.keys() | seed
            and all(pilot[k] == v for k, v in base.items()),
            "pilot drift",
        )
        lock = frozen()
        require(lock == gate.load(here / "freeze.json"), "freeze")
        extra = gate.load(here / "transfer.json")
        require(
            extra.keys() == review["transfer"].keys()
            and extra.keys() | controls.keys() == expected.keys(),
            "transfer",
        )
        order = sorted(extra, reverse=os.environ.get("PYTHONHASHSEED") == "93")
        graph = enrich(
            first, u, roster["source"], rules, policy, {k: extra[k] for k in order}
        )
        raw = project_gold(
            graph,
            u,
            release=meta["release"],
            overlays=meta["overlays"]
            + [digest(canonical(p)) for p in (policy, controls, extra)],
        )
        reopened, units = read_gold(raw, digest(raw))
        built, holds = common_program.compile_all(reopened, units)
        require((built, holds) == common_program.compile_all(graph, u), "reopen")
        keys = validate(built, order, expected, segments, tiers)
        require(
            built.keys() == pilot.keys() | keys
            and all(built[k] == v for k, v in pilot.items()),
            "changed program",
        )
        refused = refuse(reopened, units, keys | seed, policy)
        stats = dict(
            preserved=len(base),
            controls=len(seed),
            transfer=len(keys),
            refused=refused,
            held=164 - len(keys | seed),
            reopened=len(built),
        )
        require(
            stats
            == dict(
                preserved=505,
                controls=2,
                transfer=16,
                refused=180,
                held=146,
                reopened=523,
            )
            and lock == frozen()
            and pins == freeze(),
            "scope drift",
        )
        offers = canonical({k: built[k] for k in keys | seed})
        summary = dict(
            stats=stats,
            catalog=pins["catalog"],
            graph=digest(raw),
            offers=digest(offers),
            inputs={
                k: gate.digest(here / k)
                for k in (
                    "study.py",
                    "plan.json",
                    "overlay.py",
                    "control.json",
                    "transfer.json",
                    "policy.json",
                    "freeze.json",
                )
            },
        )
        out.mkdir()
        (out / "projection.gold").write_bytes(raw)
        (out / "offers.json").write_bytes(offers)
        (out / "summary.json").write_bytes(canonical(summary) + b"\n")
        return stats

    with gate.experiment(
        "h4-conditional-hit-grants",
        here / "plan.json",
        prior,
        dict(projection="consequence"),
        pins,
        construct=construct,
    ) as receipt:
        print(receipt.stem, gate.load(receipt)["measurements"])


if __name__ == "__main__":
    run(Path(sys.argv[1]))
