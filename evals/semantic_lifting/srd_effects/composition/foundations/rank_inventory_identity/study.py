"""Measure actual inventory evidence separately from a simulated individual declaration."""

import csv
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
from ..rank_instance_events.study import event
from ..rank_qualification_worker.study import replay

here = Path(__file__).resolve().parent
prior = here.parent / "rank_instance_events"


def freeze():
    r = Path(os.environ["R"])
    e = Path(os.environ["E"])
    h = Path(os.environ["FCR"])
    service = h / "apps/live_control_server/services"
    d = Path(os.environ["IHD"]) / "bundle"
    paths = dict(
        catalog=os.environ["IHI"],
        installed=service / "attack_bundle/items.json",
        placement=service / "combat_inventory.py",
        fixture=h / "tests/test_player_inventory.py",
        cases=r / os.environ["LXF"] / "study.py",
        compiler=r / "semantic_lifting/rank_instance_lifecycle.py",
        reader=e / "src/bin/attacks/instance_lifecycle.rs",
        gold=Path(os.environ["LXD"]) / "projection.gold",
    )
    for k in "projection stock capabilities recognition service".split():
        paths[k] = service / "player_inventory" / (k + ".py")
    for k in "life attacks allocation interactions selectors subscriptions progression recipient_requirements instance_limits instance_lifecycle".split():
        paths[k] = d / (k + ".json")
    pins = {k: gate.digest(p) for k, p in paths.items()}
    for k, repo, rev in [("host", h, "IHB"), ("engine", e, "IHE")]:
        pins[k] = digest(
            subprocess.check_output(
                ["git", "rev-parse", os.environ[rev] + "^{tree}"], cwd=repo
            )
        )
        assert subprocess.check_output(
            ["git", "rev-parse", "HEAD^{tree}"], cwd=repo
        ) == subprocess.check_output(
            ["git", "rev-parse", os.environ[rev] + "^{tree}"], cwd=repo
        )
        assert not subprocess.check_output(["git", "status", "--porcelain"], cwd=repo)
    return pins


def compare(out, label, names, binary, bundle, routes, required):
    h = Path(os.environ["FCR"])
    src = out / (label + ".json")
    dst = out / (label + "-host.json")
    src.write_text(json.dumps(names))
    subprocess.run(
        [sys.executable, "-B", str(here / "host.py"), str(src), str(dst)],
        cwd=h,
        env=dict(os.environ, PYTHONPATH=os.pathsep.join((str(h), str(h / "src")))),
        check=True,
    )
    observed = gate.load(dst)
    installed = set(observed["installed"])
    items = observed["results"]
    require(
        len(installed) == 43
        and not installed.intersection(names)
        and items.keys() == names.keys(),
        "input cohort",
    )
    cases = []
    for key, row in sorted(items.items()):
        token = row["copy"]
        for focus in (token, row["twin"]):
            q = event(
                key, routes, snapshot=dict(instance=token), interval=dict(focus=[focus])
            )
            cases.append((key, token, focus == token, q))
    answers = replay(binary, bundle, [case[-1] for case in cases])
    starts = 0
    for (key, token, match, _), answer in zip(cases, answers, strict=True):
        expected = (
            ("begin" if match else "blocked") if key in required else "unspecified"
        )
        require(
            answer.get("decision") == expected
            and answer["snapshot"]["instance"] == token
            and answer["snapshot"]["recipient"]["source"] == key,
            f"{key} {match} {answer}",
        )
        starts += expected == "begin"
    return installed, items, starts, digest(canonical(answers))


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
            == gate.load(prior / "summary.json")["program"],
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

        def batch(label, keys):
            return compare(
                out,
                label,
                {k: names[k] for k in keys},
                binary,
                bundle,
                routes,
                required,
            )

        installed, items, starts, a = batch("controls", ctrl)
        frozen = [gate.digest(p) for p in (binary, here / "host.py", here / "study.py")]
        rest = sorted(
            names.keys() - set(ctrl), reverse=int(os.environ["PYTHONHASHSEED"]) == 93
        )
        other, extra, more, b = batch("transfer", rest)
        require(
            frozen
            == [gate.digest(p) for p in (binary, here / "host.py", here / "study.py")]
            and pins == freeze()
            and installed == other,
            "reader drift",
        )
        items.update(extra)
        refusals = items[ctrl[0]]["held"]
        require(
            all(x["held"] == refusals for x in items.values())
            and starts == 2
            and more == 138
            and len({x[k] for x in items.values() for k in ("copy", "twin")}) == 516,
            "cohorts",
        )
        counts = {
            why: sum(why in x["held"] for x in items.values()) for why in refusals
        }
        stats = dict(
            headers=len(items),
            bindings=len(required),
            omitted=len(names.keys() - required),
            transfer=len(extra),
            assisted=starts + more,
            stacks=counts["debited stack"],
            handoff=counts["prior declaration"],
            reordered=counts["revised sheet"],
            ambiguous=counts["contested"],
            stale=counts["stale review"],
            installed=len(installed),
            unsupported=len(names.keys() - installed),
            refusals=sum(counts.values()),
        )
        result = dict(
            stats=stats,
            prior=len(preserved),
            controls=ctrl,
            answers=[a, b],
            counts=counts,
            installed_overlap=sorted(installed & required),
            probe=frozen[1],
            observations=digest(canonical(items)),
            required=digest(canonical(sorted(required))),
            catalog=pins["catalog"],
        )
        (out / "summary.json").write_bytes(canonical(result) + b"\n")
        return stats

    with gate.experiment(
        "h5-rank-inventory-identity",
        here / "plan.json",
        prior / "summary.json",
        dict(identity="worker"),
        pins,
        construct=construct,
    ) as receipt:
        print(receipt.stem, gate.load(receipt)["measurements"])


if __name__ == "__main__":
    run(Path(sys.argv[1]).resolve())
