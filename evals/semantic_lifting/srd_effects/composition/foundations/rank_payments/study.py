"""Check directed authority against frozen source and account observations."""

from collections import Counter
import csv
from hashlib import sha256
import os
from pathlib import Path
import sys
import gate
from semantic_lifting.gold_space import read_gold, project_gold
from semantic_lifting.reviewed import canonical, digest, require, Review
from semantic_lifting.rank_payments import compile_payments, derive
from semantic_lifting.rank_accounts import compile_accounts
from semantic_lifting.progression import compile_ranks
from ..graph_composition.study import check_programs
from ..rank_pools.oracle import cases, inspect, printed
from ..rank_mixed_casting.study import freeze as previous, live

here = Path(__file__).resolve().parent
prior = here.parent / "rank_mixed_casting"


def freeze():
    host = Path(os.environ["XPHOST"])
    files = {
        "mixed_index": os.environ["XPI"],
        "mixed_observations": Path(os.environ["XPT"]) / "observed.json",
        "mixed_study": prior / "study.py",
        "mixed_host": prior / "host.py",
        "mixed_plan": prior / "plan.json",
        "printed_qualification": host / "class_occurrence.py",
        "shared_grant": host / "combat_cast.py",
        "shared_comparison": host / "test_class_occurrences.py",
        "shared_controls": host / "test_cast_permissions.py",
        "paid_terms": Path("semantic_lifting/action_factory.py"),
        "account_program_compiler": Path("semantic_lifting/rank_accounts.py"),
    }
    return dict(previous(), **{k: gate.digest(v) for k, v in files.items()})


def refuse(g, units, pools):
    def denied():
        try:
            derive(g, units, pools)
        except Review:
            return 1
        raise AssertionError("accepted ambiguous exchange")

    n = 0
    edges = [e for e in g.edges if e["predicate"] == "payment_endpoint"]
    for edge in edges:
        i = g.edges.index(edge)
        g.edges.pop(i)
        n += denied()
        g.edges.insert(i, edge)
        g.edges.append(edge.copy())
        n += denied()
        g.edges.pop()
        for field in ("feature", "object", "basis"):
            value = edge[field]
            edge[field] = "unknown"
            n += denied()
            edge[field] = value
    terms = g.nodes[edges[0]["subject"]]["mechanics"]
    for field, value in (
        ("requires_prepared_spell", False),
        ("requires_appropriate_slot_level", False),
        ("cross_cast_pairs", []),
        ("cross_cast_pairs", terms["cross_cast_pairs"] * 2),
        ("required_features", []),
    ):
        before = terms[field]
        terms[field] = value
        n += denied()
        terms[field] = before
    return n


def compare(port, ranks, base):
    groups = port["groups"]
    roles = {k: f for f, row in groups.items() for k in row["owners"]}
    families = ranks["selection"]["sources"]
    require(roles.keys() == families.keys(), "unclassified source")
    saves = gate.load(live / "attack_bundle/saves.json")
    rows = (
        gate.load(live / "attack_bundle/catalog.json")["rows"]
        + gate.load(live / "attack_bundle/roll_grants.json")["rows"]
        + sum((saves[k] for k in ("rows", "recovery", "temporary", "timed")), [])
    )
    actions = {r["action"]: r for r in rows}
    require(
        actions.keys() == base.keys() and len(rows) == len(base) == 45,
        "installed actions",
    )
    witnessed = printed(os.environ["SRD"])
    trace = sha256()
    potential = Counter()
    same = Counter()
    paths = Counter()
    for kind, inputs in cases(sorted(ranks["tracks"])):
        state = witnessed(inputs)
        require(state == inspect(ranks, inputs), "capacity parity")
        trace.update(canonical([inputs, state]))
        if kind != "pairs" or not state["independent"] or not state["shared"]:
            continue
        # With exactly two schedules each contributor has its own local
        # ceiling. The funding relation may broaden payment, never that ceiling.
        levels = {k: {v[0]} for k, v in state["independent"].items()}
        shared = state["shared"]
        for owner in shared["owners"]:
            levels[owner] = {i for i, n in enumerate(shared["counts"], 1) if n}
        for source, local in levels.items():
            (peer,) = levels.keys() - {source}
            route = dict(source=roles[source], payer=roles[peer])
            if route not in port["routes"]:
                continue
            for key, action in actions.items():
                tier = families[source]["options"].get(key)
                if not tier or tier > max(local):
                    continue
                supported = {i for i in action["slots"] if i >= tier}
                if not supported & levels[peer]:
                    continue
                potential[key] += 1
                paths[roles[source]] += 1
                if local & supported & levels[peer]:
                    same[key] += 1
    require(
        trace.hexdigest()
        == gate.load(here.parent / "rank_pools/summary.json")["trace"],
        "capacity trace",
    )
    for k, d in base.items():
        require(
            potential[k] == d.get("alternative", 0)
            and same[k] == d.get("same_tier", 0),
            k,
        )
    return potential, same, paths


def run(out):
    pins = freeze()

    def construct():
        require(__debug__, "assertions disabled")
        baseline = gate.load(prior / "summary.json")
        observed = gate.load(Path(os.environ["XPT"]) / "observed.json")
        require(
            all(observed[k] == baseline[k] for k in ("trace", "by_action"))
            and observed["stats"].items() <= baseline["stats"].items()
            and observed["legacy"]["trace"] == baseline["legacy"],
            "mixed observations",
        )
        with open(os.environ["XPI"]) as f:
            spells = {row["id"] for row in csv.DictReader(f) if row["kind"] == "spell"}
        require(
            len(spells) == 339 and baseline["by_action"].keys() <= spells, "catalog"
        )
        path = Path(os.environ["GMGRAPH"])
        g, units = read_gold(path.read_bytes(), pins["ranked_graph"])
        roles = gate.load(here / "roles.json")
        g.edges.extend(roles)
        src = gate.load(path)["graph"]["sources"]
        raw = project_gold(
            g,
            units,
            release=src["release"],
            overlays=src["overlays"] + [digest(canonical(roles))],
        )
        g, units = read_gold(raw, digest(raw))
        program = compile_payments(g, units)
        output = canonical(program)
        terms = program["ports"]["ranked_payments"]
        ranks = compile_ranks(g)
        require(
            digest(canonical(ranks)) == pins["program"]
            and digest(canonical(compile_accounts(g)))
            == pins["account_program"]
            == terms["accounts"],
            "rank or account drift",
        )
        port = ranks["ports"]["progression"]
        denied = refuse(g, units, port["pools"])
        controls, _ = check_programs(
            g,
            units,
            gate.load(here.parent / "graph_composition/summary.json")["programs"],
        )
        counts, same, paths = compare(terms, port, baseline["by_action"])
        stats = dict(
            baseline["stats"],
            owners=sum(len(v["owners"]) for v in terms["groups"].values()),
            directions=len(terms["routes"]),
            changes_refused=denied,
            potential=sum(counts.values()),
            ambiguous=sum(same.values()),
            transfer_actions=len(counts) - 1,
            two_way=len(paths),
        )
        require(
            len(controls) == stats["prior"] == 174
            and stats["owners"] == 8
            and stats["directions"] == stats["two_way"] == 2
            and stats["potential"] == 22888
            and stats["ambiguous"] == 12708
            and counts["spell_bane"] == 3420
            and stats["transfer_actions"] == 29,
            "coverage",
        )
        require(
            canonical(compile_payments(g, units)) == output and freeze() == pins,
            "drift",
        )
        result = dict(
            stats=stats,
            graph=digest(raw),
            legacy=baseline["trace"],
            program=digest(output),
            by_action=counts,
            same=same,
            sources=paths,
        )
        out.mkdir()
        for file, body in [
            ("projection.gold", raw),
            ("program.json", output),
            ("summary.json", canonical(result) + b"\n"),
        ]:
            (out / file).write_bytes(body)
        return stats

    with gate.experiment(
        "h4-rank-payments",
        here / "plan.json",
        prior / "summary.json",
        dict(construction="directed_payments"),
        pins,
        construct=construct,
    ) as receipt:
        print(receipt.stem, gate.load(receipt)["measurements"])


if __name__ == "__main__":
    run(Path(sys.argv[1]).resolve())
