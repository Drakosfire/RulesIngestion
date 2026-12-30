"""Quantities only. No eligibility, balance or actor changes."""

from collections import Counter
import csv
from hashlib import sha256
import os
from pathlib import Path
import sys
import gate
from semantic_lifting.gold_space import read_gold
from semantic_lifting.rank_funding import binding, compile_funding
from semantic_lifting.progression import compile_ranks
from semantic_lifting.reviewed import Review, canonical, digest, require
from ..graph_composition.study import check_programs
from ..rank_allowances.oracle import cases, printed
from ..rank_axes.probe import lookup
from ..advancement.source import controls
from ..components.study import spans

here = Path(__file__).resolve().parent


def freeze():
    inputs = {
        key: gate.digest(os.environ[v])
        for key, v in dict(
            gold="RFG", program="RCPROGRAM", book="SRD", index="RFI", funding="RCF"
        ).items()
    }
    return dict(
        inputs,
        **{
            k: gate.digest(Path(os.environ["AB"]) / (k + ".json"))
            for k in ("economy", "standard")
        },
    )


def exercise(g, port, funding):
    edges = {e["subject"]: e for e in g.edges if e["predicate"] == "authorizes"}
    dev = dict(
        binding(g, port, edges[k], funding)
        for k in ("fighter_second_wind", "orc_adrenaline_rush")
    )
    all_links = funding["quantities"]["bindings"]
    require(
        len(dev) == 2 and dev.items() <= all_links.items() and len(all_links) == 5,
        "transfer",
    )
    with open(os.environ["RFI"]) as f:
        ids = {r["id"] for r in csv.DictReader(f)}
    require(
        len(edges) == 8 and edges.keys() <= ids and all_links.keys() <= ids,
        "catalog witnesses",
    )
    accounts = funding["accounts"]
    attack = edges["fighter_second_wind"]
    boost = edges["orc_adrenaline_rush"]
    pool = "fighter_second_wind_uses"
    damage = [
        (attack, attack["terms"], "job", "Other"),
        (attack, attack["terms"], "table", "other"),
        (attack, accounts[pool], "capacity", 1),
        (attack, port["allowances"][pool], "rank", 2),
        (attack, port["allowances"][pool], "column", "Rages"),
        (
            attack,
            g.nodes[attack["subject"]]["mechanics"],
            "healing_addends",
            ["d10", "total_level"],
        ),
        (boost, port["levels"][-1], "bonus", 1),
        (boost, boost["terms"], "benefits", []),
        (boost, accounts[boost["subject"]], "capacity", 3),
        (
            edges["ranger_favored_enemy"],
            g.nodes["ranger_favored_enemy"]["mechanics"]["cast_without_slot"],
            "basis",
            "total_level",
        ),
    ]
    for edge, obj, k, v in damage:
        old = obj[k]
        obj[k] = v
        try:
            binding(g, port, edge, funding)
        except Review:
            pass
        else:
            raise AssertionError(k)
        finally:
            obj[k] = old
    return len(damage)


def reference(inputs, expected, bonus):
    ranks = dict(inputs)
    result = {"orc_adrenaline_rush": [bonus, bonus], "gnome_forest": [bonus, None]}
    for k in ("rage_uses", "ranger_favored_enemy", "fighter_second_wind_uses"):
        if k in expected:
            result[k] = [
                expected[k]["capacity"],
                ranks["fighter"] if k == "fighter_second_wind_uses" else None,
            ]
    return result


def measure(port, links, book):
    trace = sha256()
    counts = Counter()
    (totals,) = [v for v in controls(spans(book)).values() if v["mode"] == "total"]
    for kind, inputs, expected in cases(printed(book)):
        ranks = dict(inputs)
        total, local = lookup(port, inputs)
        actual = {}
        for k, link in links.items():
            if link["basis"] == "bonus":
                n = total["bonus"]
                value = n if link["benefit"] == "bonus_temporary" else None
            else:
                rule = port["allowances"][k]
                owner = rule["owner"]
                if owner not in local:
                    continue
                n = int(local[owner][rule["column"]])
                value = ranks[owner] if link["benefit"] == "rank_add" else None
            actual[k] = [n, value]
        bonus = int(totals["rows"][sum(ranks.values()) - 1][2])
        require(actual == reference(inputs, expected, bonus), "rank mismatch")
        trace.update(canonical([kind, inputs, actual]))
        counts[kind] += 1
    require(counts == dict(single=240, paired=25080), "rank population")
    return dict(counts), trace.hexdigest()


def run(out, check=False):
    pins = freeze()

    def construct():
        out.mkdir()
        g, units = read_gold(Path(os.environ["RFG"]).read_bytes(), pins["gold"])
        base = gate.load(here.parent / "graph_composition/summary.json")
        rows, _ = check_programs(g, units, base["programs"])
        ranks = compile_ranks(g)
        require(digest(canonical(ranks)) == pins["program"], "progression")
        ab = Path(os.environ["AB"])
        args = (
            g,
            rows,
            gate.load(ab / "economy.json"),
            gate.load(ab / "standard.json"),
        )
        old = gate.load(os.environ["RCF"])
        release = compile_funding(*args)
        funding = release["program"]["ports"]["funding"]
        for k in ("selected", "predicates"):
            require(canonical(release[k]) == canonical(old[k]), "prior " + k)
        for k in ("accounts", "choices"):
            require(
                canonical(funding[k])
                == canonical(old["program"]["ports"]["funding"][k]),
                "prior " + k,
            )
        require(set(funding) == {"accounts", "choices", "quantities"}, "extra funding")
        port = ranks["ports"]["progression"]
        refused = exercise(g, port, funding)
        require(release == compile_funding(*args), "restore")
        links = funding["quantities"]["bindings"]
        stats, trace = measure(port, links, os.environ["SRD"])
        stats.update(
            sources=len(release["predicates"]),
            routes=len(funding["choices"]),
            controls=2,
            transfer=len(links) - 2,
            accounts=len(links),
            benefits=sum(bool(v["benefit"]) for v in links.values()),
            actions=len(rows),
            refused=refused,
            prior=1,
        )
        require(
            stats["actions"] == 174
            and stats["routes"] == 18
            and stats["benefits"] == 2
            and freeze() == pins,
            "closure",
        )
        raw = canonical(release)
        summary = dict(
            stats=stats,
            trace=trace,
            bindings=links,
            progression=pins["program"],
            funding=digest(raw),
        )
        (out / "funding.json").write_bytes(raw)
        (out / "summary.json").write_bytes(canonical(summary) + b"\n")
        return stats

    with gate.experiment(
        "h4-rank-funding",
        here / "plan.json",
        here.parent / "rank_allowance_worker/summary.json",
        dict(quantities="linked"),
        pins,
        construct=construct,
        check=check,
    ) as r:
        if r:
            print(r.stem, gate.load(r)["measurements"])


if __name__ == "__main__":
    run(Path(sys.argv[1]).resolve(), "--check" in sys.argv)
