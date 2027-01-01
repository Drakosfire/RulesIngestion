"""Recover explicit ownership and clocks without adding an action grant."""

import csv
import os
from hashlib import sha256
from pathlib import Path
import sys
import gate

from semantic_lifting.gold_space import read_gold
from semantic_lifting.rank_accounts import derive, compile_accounts
from semantic_lifting.reviewed import canonical, digest, require, Review
from ..graph_composition.study import check_programs
from ..rank_pools.oracle import cases, inspect, printed

here = Path(__file__).resolve().parent
prior = here.parent / "rank_membership"
host = Path(os.environ["PAHOST"])
live = host / "apps/live_control_server/services"


def freeze():
    files = {
        "ranked_graph": os.environ["GMGRAPH"],
        "index": os.environ["PAI"],
        "book": os.environ["SRD"],
        "program": os.environ["RCPROGRAM"],
        "membership_trace": Path(os.environ["PAT"]) / "observed.json",
        "membership_host": prior / "host.py",
        "membership_study": prior / "study.py",
        "per_action": here.parent / "rank_casting_sources/summary.json",
        "prior_controls": here.parent / "graph_composition/summary.json",
        "cases": here.parent / "rank_pools/inputs.py",
        "oracle": here.parent / "rank_pools/oracle.py",
        "funding": live / "attack_bundle/funding.json",
        "tier_ledger": live / "paid_slots.py",
        "legacy_alias": live / "funding.py",
        "qualifier": live / "class_occurrence.py",
        "binder": live / "combat_cast.py",
        "comparison": host / "tests/test_class_occurrences.py",
        "pools": "semantic_lifting/rank_pools.py",
        "initial": "semantic_lifting/capabilities.py",
        "rank_compiler": "semantic_lifting/progression.py",
        "worker": live / "attack_worker.py",
    }
    return {k: gate.digest(v) for k, v in files.items()}


def negatives(g, port):
    edge = next(e for e in g.edges if e["predicate"] == "pool_independent")
    source = edge["object"]
    facts = g.nodes[source]["mechanics"]

    def rejected():
        try:
            derive(g, port)
        except Review:
            return 1
        raise AssertionError("unverified account")

    n = 0
    for i, e in list(enumerate(g.edges)):
        if e is edge or (
            e["subject"] == source
            and e["predicate"] in ("pool_local_schedule", "feature_evidence_for")
        ):
            g.edges.pop(i)
            try:
                n += rejected()
            finally:
                g.edges.insert(i, e)
    for k in list(facts):
        value = facts.pop(k)
        try:
            n += rejected()
        finally:
            facts[k] = value
    return n


def run(out):
    pins = freeze()

    def construct():
        baseline = gate.load(prior / "summary.json")
        prior_results = gate.load(Path(os.environ["PAT"]) / "observed.json")
        require(
            prior_results["trace"] == baseline["trace"]
            and prior_results["legacy"]["trace"] == baseline["legacy"],
            "membership",
        )
        with open(os.environ["PAI"]) as f:
            catalog = {r["id"]: r["kind"] for r in csv.DictReader(f)}
        require(len(catalog) == 5605, "catalog")
        graph, units = read_gold(
            Path(os.environ["GMGRAPH"]).read_bytes(), pins["ranked_graph"]
        )
        ranks = gate.load(os.environ["RCPROGRAM"])["ports"]["progression"]
        accounts, refs = derive(graph, ranks)
        require(refs <= catalog.keys(), "unlisted evidence")
        program = compile_accounts(graph)
        port = program["ports"]["ranked_accounts"]
        require(
            port == dict(progression=pins["program"], independent=accounts),
            "account binding",
        )
        raw = canonical(program)
        previous = gate.load(live / "attack_bundle/funding.json")["program"]["ports"][
            "funding"
        ]["accounts"]
        printed_cases = printed(os.environ["SRD"])
        stats = dict(
            ranks=0,
            pairs=0,
            mixed=0,
            independent=0,
            coexisting=0,
            restores=0,
            sources=len(accounts),
        )
        trace = sha256()
        old = sha256()
        counts = {}
        for kind, inputs in cases(sorted(ranks["tracks"])):
            original = printed_cases(inputs)
            require(original == inspect(ranks, inputs), inputs)
            old.update(canonical([inputs, original]))
            stats["ranks" if kind == "singles" else kind] += 1
            active = {}
            for owner, (tier, capacity) in original["independent"].items():
                terms = accounts[owner]
                active[owner] = dict(terms, tier=tier, capacity=capacity)
                stats["independent"] += 1
                stats["coexisting"] += int(bool(original["shared"]))
                stats["restores"] += len(terms["recover"])
                if dict(inputs)[owner] == 1:
                    key = terms["resource"] + ":" + str(tier)
                    require(
                        previous[key]["capacity"] == capacity
                        and previous[key]["recover"] == terms["recover"],
                        "earlier funding",
                    )
                if kind == "singles":
                    counts[owner, inputs[0][1]] = tier
            trace.update(canonical([inputs, active]))
        require(
            old.hexdigest()
            == gate.load(here.parent / "rank_pools/summary.json")["trace"],
            "printed trace",
        )
        per_action = gate.load(here.parent / "rank_casting_sources/summary.json")[
            "by_action"
        ]
        require(prior_results["legacy"]["by_action"] == per_action, "installed set")

        def cover(key):
            require(catalog[key] == "spell", "unlisted member")
            n = 0
            for owner in accounts:
                tier = ranks["selection"]["sources"][owner]["options"].get(key)
                if tier:
                    n += sum(counts[owner, i] >= tier for i in range(1, 21))
            return n

        by_action = {"spell_bane": cover("spell_bane")}
        require(by_action["spell_bane"] == 20, "control")
        frozen = gate.digest("semantic_lifting/rank_accounts.py")
        for key in sorted(per_action.keys() - by_action.keys()):
            n = cover(key)
            if n:
                by_action[key] = n
        require(
            frozen == gate.digest("semantic_lifting/rank_accounts.py")
            and raw == canonical(compile_accounts(graph)),
            "transfer drift",
        )
        rows, _ = check_programs(
            graph,
            units,
            gate.load(here.parent / "graph_composition/summary.json")["programs"],
        )
        stats.update(
            prior=len(rows),
            actions=len(by_action),
            transfer=len(by_action) - 1,
            eligible=sum(by_action.values()),
            refused=negatives(graph, ranks),
        )
        require(
            stats["prior"] == 174
            and stats["eligible"] == 64
            and stats["transfer"] == 3
            and stats["independent"] == 19525
            and stats["ranks"] + stats["pairs"] + stats["mixed"] == 53769,
            stats,
        )
        result = dict(
            program=digest(raw),
            compiler=frozen,
            sources=sorted(refs),
            by_action=by_action,
            stats=stats,
            trace=trace.hexdigest(),
            legacy=old.hexdigest(),
        )
        require(pins == freeze(), "input drift")
        out.mkdir()
        (out / "program.json").write_bytes(raw)
        (out / "summary.json").write_bytes(canonical(result) + b"\n")
        return stats

    with gate.experiment(
        "h4-rank-accounts",
        here / "plan.json",
        prior / "summary.json",
        dict(construction="ranked_accounts"),
        pins,
        construct=construct,
    ) as receipt:
        print(receipt.stem, gate.load(receipt)["measurements"])


if __name__ == "__main__":
    run(Path(sys.argv[1]).resolve())
