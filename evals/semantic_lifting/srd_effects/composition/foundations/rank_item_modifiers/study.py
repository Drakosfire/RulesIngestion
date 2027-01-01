"""Compare additive personal modifiers with the dated equipment baseline."""

import csv
import os
import subprocess
import sys
from pathlib import Path

import gate
from semantic_lifting.gold_space import project_gold, read_gold
from semantic_lifting.reviewed import require, digest, canonical
from ..graph_composition.study import check_programs


from semantic_lifting import (
    items,
    item_modifiers,
    common_program,
    rank_instance_lifecycle,
)
from semantic_lifting.reviewed import Slice
from . import overlay


here = Path(__file__).resolve().parent
prior = here.parent / "rank_bond_replay"


def freeze():
    root = Path(os.environ["R"])
    host = Path(os.environ["FCR"]) / "apps/live_control_server/services"
    engine = Path(os.environ["E"])
    bundle = host / "attack_bundle"
    paths = dict(
        catalog=os.environ["PNI"],
        gold=Path(os.environ["LXD"]) / "projection.gold",
        cases=root / os.environ["JAF"] / "study.py",
        probe=root / os.environ["JAF"] / "host.py",
        fixture=root / os.environ["IVF"] / "host.py",
        compiler=root / "semantic_lifting/rank_fixed.py",
        fixed_proof=root / os.environ["F"] / "rank_fixed_worker" / "summary.json",
        qualification=root / os.environ["F"] / "rank_qualification" / "overlay.py",
    )
    for k in "life attacks allocation interactions selectors subscriptions progression fixed_choices recipient_requirements instance_limits instance_lifecycle".split():
        paths[k] = bundle / (k + ".json")
    for k in "combat_inventory.py player_inventory/active_items.py player_inventory/intervals.py player_inventory/projection.py player_inventory/service.py player_inventory/references.py player_inventory/recipient.py player_inventory/earned.py player_inventory/item_references.json progression.py action_economy.py attack_worker.py".split():
        paths[k] = host / k
    paths["storage"] = host.parents[2] / "src/application_state/player_inventory.py"
    paths.update(
        armor=root / "semantic_lifting/derived_ac.py",
        saves=root / "semantic_lifting/interactions.py",
        terms=root / "semantic_lifting/common_terms.py",
        recorded=host / "player_inventory/bond_history.py",
        writer=host / "player_inventory/bond_recording.py",
        host_armor=host / "roll_cast.py",
        source=os.environ["SRD"],
    )
    pins = {k: gate.digest(p) for k, p in paths.items()}
    pins["engine_tree"] = digest(
        subprocess.check_output(["git", "rev-parse", "HEAD^{tree}"], cwd=engine)
    )
    return pins


def admitted(pins, **options):
    present = (Path(os.environ["R"]) / "semantic_lifting/item_modifiers.py").is_file()
    return gate.experiment(
        "h4-rank-item-modifiers",
        here / "plan.json",
        prior / "summary.json",
        dict(contribution="conditional" if present else "absent"),
        pins,
        **options,
    )


def implementation():
    return {
        Path(p).name: gate.digest(p)
        for p in [
            __file__,
            overlay.__file__,
            items.__file__,
            item_modifiers.__file__,
            common_program.__file__,
            here / "control.json",
            here / "transfer.json",
        ]
    }


def item_rows(g, units):
    rows, holds = {}, {}
    items.extend(g, units, common_program.SCHEMA, rows, holds)
    return rows, holds


def negatives(g, u, keys):
    count = 0
    for key in sorted(keys):
        for i, e in enumerate(g.edges):
            if e["subject"] != key or (
                "item_role" not in e
                and e["predicate"]
                not in {
                    "item_requirement_evidence",
                    "recipient_requirement",
                    "supported_by",
                }
            ):
                continue
            edits = [[]]
            if "value" in e:
                value = e["value"]
                edits.append(
                    [dict(e, value=not value if type(value) is bool else -value)]
                )
            for replacement in edits:
                graph = Slice(
                    g.nodes, g.edges[:i] + replacement + g.edges[i + 1 :], g.evidence
                )
                rows, holds = item_rows(graph, u)
                require(
                    key not in rows and key in holds and keys - {key} <= rows.keys(),
                    "accepted missing or changed term",
                )
                count += 1
        for ref in g.links(key, "supported_by"):
            rows, holds = item_rows(g, {**u, ref: u[ref] + "!"})
            require(key not in rows and key in holds, "changed text")
            count += 1
    return count


def run(out):
    pins = freeze()

    def construct():
        out.mkdir()
        file = Path(os.environ["LXD"]) / "projection.gold"
        g, u = read_gold(file.read_bytes(), pins["gold"])
        sources = gate.load(file)["graph"]["sources"]
        expected = gate.load(here.parent / "graph_composition/summary.json")["programs"]
        prior_rows, _ = check_programs(g, u, expected)
        with open(os.environ["PNI"]) as f:
            headers = [
                r for r in csv.DictReader(f) if r["source_family"] == "magic item"
            ]
        ids = {r["id"] for r in headers}
        required = {
            r["id"]
            for r in headers
            if "magic_item_attunement" in r["concept_refs"].split("|")
        }
        require(
            len(ids) == len(headers) == 258
            and len(required) == 140
            and len(prior_rows) == 174,
            "population",
        )
        require(
            gate.digest(here / "control.json")
            == "f4111c83b68ae2b8d4a44071fab47368570dae5fc0c9ce351709c0b34731eb2f",
            "control review",
        )
        control = gate.load(here / "control.json")
        first = overlay.enrich(g, u, control)
        rows, holds = item_rows(first, u)
        (key,) = control
        require(
            key in rows
            and rows[key]["program"]["ports"]["item"]["modifiers"]
            == dict(
                requirements={"worn": True},
                attuned=True,
                add={"armor_class": 1, "saving_throw": 1},
            ),
            str(holds),
        )
        frozen = implementation()
        require(
            frozen["transfer.json"]
            == "84adcd88c3d671b53fb0fb61fdf05c6753b8f5209e586a23be5a5a741a4e9f33",
            "transfer review",
        )
        transfer = gate.load(here / "transfer.json")
        order = sorted(
            ids - control.keys(), reverse=os.environ.get("PYTHONHASHSEED") == "93"
        )
        require(
            control.keys().isdisjoint(transfer) and transfer.keys() <= required,
            "overlapping claims",
        )
        reviewed = control | {k: transfer[k] for k in order if k in transfer}
        extended = overlay.enrich(g, u, reviewed)
        built, holds = item_rows(extended, u)
        require(
            rows[key] == built.get(key) and reviewed.keys() <= built.keys(), str(holds)
        )
        raw = project_gold(
            extended,
            u,
            release=sources["release"],
            overlays=sources["overlays"] + [digest(canonical(reviewed))],
        )
        reopened, u2 = read_gold(raw, digest(raw))
        life = rank_instance_lifecycle.compile_lifecycle(reopened, u2)
        require(
            life["ports"]["instance_lifecycle"]["bindings"].keys() == required
            and life
            == gate.load(
                Path(os.environ["FCR"])
                / "apps/live_control_server/services/attack_bundle/instance_lifecycle.json"
            ),
            "lifecycle drift",
        )
        all_rows, _ = check_programs(
            reopened, u2, expected | {k: built[k]["sha256"] for k in reviewed}
        )
        bundle = items.release(reopened, all_rows)
        found = {}
        for k in [key, *order]:
            port = (
                bundle["programs"]
                .get(k, {})
                .get("ports", {})
                .get("item", {})
                .get("modifiers")
            )
            if port is not None:
                require(
                    k in reviewed
                    and all_rows[k] == built[k]
                    and bundle["bindings"][k]["program"] == k,
                    "unreviewed release",
                )
                found[k] = port
        require(found.keys() == reviewed.keys(), "incomplete release")
        rejected = negatives(reopened, u2, found.keys())
        require(frozen == implementation() and pins == freeze(), "input drift")
        stats = dict(
            headers=len(ids),
            requirements=len(required),
            prior=len(expected),
            controls=len(control),
            transfer=len(order),
            compiled=len(found),
            terms=sum(len(p["add"]) for p in found.values()),
            withheld=len(ids - found.keys()),
            missing_evidence=rejected,
            reconstructed=len(found),
        )
        (out / "projection.gold").write_bytes(raw)
        (out / "items.json").write_bytes(canonical(bundle) + b"\n")
        report = dict(
            catalog=pins["catalog"],
            inputs=frozen,
            parent=pins["gold"],
            gold=digest(raw),
            items=gate.digest(out / "items.json"),
            stats=stats,
            modifiers=found,
        )
        (out / "summary.json").write_bytes(canonical(report) + b"\n")
        return stats

    with admitted(pins, construct=construct) as receipt:
        print(receipt.stem, gate.load(receipt)["measurements"])


if __name__ == "__main__":
    run(Path(sys.argv[1]).resolve())
