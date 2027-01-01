"""Compare deployed identity evidence and printed memberships without simulating benefits."""

import csv
from collections import Counter
import json
import os
import sys
import subprocess
from pathlib import Path
import gate
from semantic_lifting.reviewed import canonical, digest, require
from semantic_lifting.gold_space import read_gold
from semantic_lifting.rank_instance_lifecycle import compile_lifecycle
from ..graph_composition.study import check_programs
from ..rank_instance_worker.study import query
from ..rank_qualification.study import expected
from ..rank_qualification_worker.study import replay

here = Path(__file__).resolve().parent
prior = here.parent / "rank_item_references"


def freeze():
    import os
    from pathlib import Path
    from evals.semantic_lifting.srd_effects.composition.foundations.rank_inventory_identity.study import (
        freeze as previous,
    )

    h = Path(os.environ["FCR"]) / "apps/live_control_server/services"
    paths = {
        "installed_references": h / "player_inventory/item_references.json",
        "review_reader": h / "player_inventory/references.py",
        "oracle": Path(os.environ["R"]) / os.environ["AQR"] / "study.py",
        "rank_reader": h / "action_economy.py",
    }
    return previous() | {k: gate.digest(v) for k, v in paths.items()}


def compare(out, label, names, binary, bundle, classes, oracle, required, routes):
    h = Path(os.environ["FCR"])
    src = out / (label + ".json")
    dst = out / (label + "-host.json")
    src.write_text(json.dumps(dict(names=names, classes=sorted(classes))))
    python = Path(os.environ["ZZ"]) / "copy-venv/bin/python3"
    subprocess.run(
        [python, "-B", str(here / "host.py"), str(src), str(dst)],
        cwd=h,
        env=dict(os.environ, PYTHONPATH=os.pathsep.join((str(h), str(h / "src")))),
        check=True,
    )
    observed = gate.load(dst)
    items = observed["items"]
    profiles = observed["profiles"]
    require(
        profiles == {title: {key: 1} for title, key in classes.items()}
        and items.keys() == names.keys(),
        "cohort",
    )
    cases = []
    for key, row in sorted(items.items()):
        ref = row["ref"]
        require(
            ref["source"] == key and ref["requirement"] == routes[key]["state"], "route"
        )
        for title, ranks in profiles.items():
            facts = [dict(role="membership", values=list(ranks), complete=False)]
            req = query(
                ref["source"],
                instance=ref["instance"],
                ranks=list(ranks.items()),
                facts=facts,
                complete=False,
            )
            if key not in required:
                want = "unspecified"
            elif key not in oracle:
                want = "unrestricted"
            elif ("membership", title) in oracle[key]:
                want = "applies"
            else:
                want = "unknown"
            cases.append((key, title, req, want))
    replies = replay(binary, bundle, [q for _, _, q, _ in cases])
    results = {}
    for (key, title, q, want), reply in zip(cases, replies, strict=True):
        recipient = reply["recipient"]
        require(
            reply["instance"] == items[key]["ref"]["instance"]
            and recipient["source"] == key
            and recipient["actor"] == "actor"
            and recipient["decision"] == want
            and recipient["evidence"] == routes[key]["evidence"]
            and reply["capacity"]["decision"]
            == ("unknown" if key in required else "unspecified"),
            f"{key} {title} {reply}",
        )
        require(
            {(m["role"], m["value"]) for m in recipient["matches"]}
            == ({("membership", classes[title])} if want == "applies" else set())
            and set(recipient["missing"])
            == ({role for role, _ in oracle[key]} if want == "unknown" else set()),
            "incorrect evidence",
        )
        results.setdefault(key, {})[title] = want
    return items, results, digest(canonical(replies))


def run(out):
    pins = freeze()

    def construct():
        out.mkdir()
        bundle = Path(os.environ["IHD"]) / "bundle"
        g, u = read_gold(
            (Path(os.environ["LXD"]) / "projection.gold").read_bytes(), pins["gold"]
        )
        program = compile_lifecycle(g, u)
        require(
            digest(canonical(program))
            == pins["instance_lifecycle"]
            == gate.load(here.parent / "rank_instance_events/summary.json")["program"],
            "program drift",
        )
        preserved, _ = check_programs(
            g, u, gate.load(here.parent / "graph_composition/summary.json")["programs"]
        )
        required = set(program["ports"]["instance_lifecycle"]["bindings"])
        routes = gate.load(bundle / "recipient_requirements.json")["ports"][
            "recipient_requirements"
        ]["routes"]
        with open(os.environ["IHI"]) as f:
            rows = [r for r in csv.DictReader(f) if r["source_family"] == "magic item"]
        names = {r["id"]: r["name"] for r in rows}
        require(
            len(names) == len(rows) == 258
            and names.keys() == routes.keys()
            and len(preserved) == 174
            and required
            == {
                r["id"]
                for r in rows
                if "magic_item_attunement" in r["concept_refs"].split("|")
            }
            and len(required) == 140,
            "population",
        )
        target = out.parent / "mixed-history-engine"
        subprocess.run(
            [
                "cargo",
                "build",
                "--locked",
                "--offline",
                "--features",
                "controls",
                "--bin",
                "attacks",
                "--target-dir",
                target,
            ],
            cwd=os.environ["E"],
            check=True,
        )
        binary = target / "debug/attacks"
        ctrl = ["magic_amulet_health", "magic_staff_healing", "magic_bag_holding"]

        classes = {
            w["title"]: k
            for k, n in g.nodes.items()
            if (w := n.get("definition_witness")) and w["family"] == "class"
        }
        oracle = expected()
        require(
            len(classes) == 12
            and len(oracle) == 21
            and oracle.keys() <= required
            and pins["installed_references"]
            == gate.load(prior / "summary.json")["release"],
            "release",
        )

        def batch(label, keys):
            return compare(
                out,
                label,
                {k: names[k] for k in keys},
                binary,
                bundle,
                classes,
                oracle,
                required,
                routes,
            )

        items, results, a = batch("controls", ctrl)
        frozen = [gate.digest(p) for p in (binary, here / "host.py", here / "study.py")]
        rest = sorted(
            names.keys() - set(ctrl), reverse=int(os.environ["PYTHONHASHSEED"]) == 93
        )
        extra, more, b = batch("transfer", rest)
        require(
            frozen
            == [gate.digest(p) for p in (binary, here / "host.py", here / "study.py")]
            and pins == freeze(),
            "reader drift",
        )
        items.update(extra)
        results.update(more)
        counts = Counter(v for r in results.values() for v in r.values())
        witnesses = {
            k: sum(v == "applies" for v in results[k].values()) for k in oracle
        }
        require(
            sum(x > 0 for x in witnesses.values()) == 13
            and counts["unrestricted"] == 119 * 12
            and counts["unspecified"] == 118 * 12
            and counts["applies"] + counts["unknown"] == 21 * 12,
            "recipient totals",
        )
        refusals = items[ctrl[0]]["refused"]
        require(
            len(set(refusals)) == 13
            and all(x["refused"] == refusals for x in items.values())
            and len(
                {v for x in items.values() for v in (x["ref"]["instance"], x["twin"])}
            )
            == 516,
            "copies",
        )
        stats = dict(
            headers=len(items),
            bindings=len(required),
            omitted=len(names.keys() - required),
            restricted=len(oracle),
            transfer=len(extra),
            twins=len(items),
            handoffs=len(items),
            refusals=len(refusals) * len(items),
            profiles=len(classes),
            matches=counts["applies"],
            unknown=counts["unknown"],
            prior=len(preserved),
        )
        result = dict(
            stats=stats,
            controls=ctrl,
            answers=[a, b],
            counts=dict(counts),
            witnesses=witnesses,
            probe=frozen[1],
            runner=frozen[2],
            observations=digest(canonical(items)),
            release=pins["installed_references"],
            catalog=pins["catalog"],
        )
        (out / "summary.json").write_bytes(canonical(result) + b"\n")
        return stats

    with gate.experiment(
        "h5-rank-reviewed-copies",
        here / "plan.json",
        prior / "summary.json",
        dict(copies="worker"),
        pins,
        construct=construct,
    ) as receipt:
        print(receipt.stem, gate.load(receipt)["measurements"])


if __name__ == "__main__":
    run(Path(sys.argv[1]).resolve())
