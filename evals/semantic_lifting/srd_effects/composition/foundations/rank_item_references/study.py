"""Validate the generated source references against the independent inventory index."""

import csv
import os
import sys
from pathlib import Path
import gate
from semantic_lifting.reviewed import canonical, digest, require, Review
from semantic_lifting.gold_space import read_gold
from semantic_lifting.rank_item_references import projection
from ..graph_composition.study import check_programs

here = Path(__file__).resolve().parent
prior = here.parent / "rank_inventory_identity"


def freeze():
    root = Path(os.environ["R"])
    src = root / "semantic_lifting"
    bundle = Path(os.environ["IHD"]) / "bundle"
    files = dict(
        catalog=os.environ["ISI"],
        gold=Path(os.environ["LXD"]) / "projection.gold",
        witness=root / os.environ["IHF"] / "host.py",
        installed=Path(os.environ["QWB"]) / "items.json",
    )
    for key in (
        "rank_instance_lifecycle",
        "rank_instance_limits",
        "rank_qualification",
        "gold_space",
    ):
        files[key] = src / (key + ".py")
    for key in ("instance_lifecycle", "recipient_requirements"):
        files[key] = bundle / (key + ".json")
    return {k: gate.digest(v) for k, v in files.items()}


def run(out):
    pins = freeze()

    def construct():
        out.mkdir()
        g, u = read_gold(
            (Path(os.environ["LXD"]) / "projection.gold").read_bytes(), pins["gold"]
        )
        preserved, _ = check_programs(
            g, u, gate.load(here.parent / "graph_composition/summary.json")["programs"]
        )
        with open(os.environ["ISI"]) as f:
            rows = [r for r in csv.DictReader(f) if r["source_family"] == "magic item"]
        index = {r["id"]: r for r in rows}
        resolve, keys = projection(g, u, pins)
        require(
            keys == index.keys() and len(rows) == len(keys) == 258, "heading population"
        )
        src = Path(os.environ["R"]) / "semantic_lifting/rank_item_references.py"
        ctrl = ["magic_amulet_health", "magic_staff_healing", "magic_bag_holding"]

        def check(key):
            item = resolve(key)
            row = index[key]
            require(
                item["title"] == row["source_title"]
                and str(item["pdf_page"]) == row["source_location"].split("@")[0]
                and (item["requirement"] != "no_header_requirement")
                == ("magic_item_attunement" in row["concept_refs"].split("|")),
                key,
            )
            return item

        choices = {key: check(key) for key in ctrl}
        frozen = gate.digest(src)
        rest = sorted(keys - set(ctrl), reverse=int(os.environ["PYTHONHASHSEED"]) == 93)
        choices.update((key, check(key)) for key in rest)
        refused = 0
        for key in keys:
            node = g.nodes[key]
            original = node["definition_witness"]
            node["definition_witness"] = original | dict(title="wrong title")
            try:
                resolve(key)
            except Review as exc:
                require(str(exc) == "mixed source", "wrong rejection")
                refused += 1
            finally:
                node["definition_witness"] = original
        stats = dict(
            headers=len(keys),
            bindings=sum(
                v["requirement"] != "no_header_requirement" for v in choices.values()
            ),
            omitted=sum(
                v["requirement"] == "no_header_requirement" for v in choices.values()
            ),
            restricted=sum(v["requirement"] == "restricted" for v in choices.values()),
            transfer=len(rest),
            citations=len({v["evidence"] for v in choices.values()}),
            refusals=refused,
            prior=len(preserved),
        )
        require(
            tuple(stats.values()) == (258, 140, 118, 21, 255, 258, 258, 174), str(stats)
        )
        require(gate.digest(src) == frozen and freeze() == pins, "reader drift")
        data = canonical(
            dict(
                schema="item-references.v1",
                inputs={
                    k: pins[k]
                    for k in ("gold", "recipient_requirements", "instance_lifecycle")
                },
                choices=choices,
            )
        )
        (out / "item_references.json").write_bytes(data)
        result = dict(
            stats=stats,
            exporter=frozen,
            controls=ctrl,
            release=digest(data),
            catalog=pins["catalog"],
        )
        (out / "summary.json").write_bytes(canonical(result) + b"\n")
        return stats

    with gate.experiment(
        "h5-rank-item-references",
        here / "plan.json",
        prior / "summary.json",
        dict(references="projection"),
        pins,
        construct=construct,
    ) as receipt:
        print(receipt.stem, gate.load(receipt)["measurements"])


if __name__ == "__main__":
    run(Path(sys.argv[1]).resolve())
