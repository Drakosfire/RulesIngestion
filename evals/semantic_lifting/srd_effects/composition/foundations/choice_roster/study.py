"""Install graph-bound parent actions without widening earlier grants."""

from copy import deepcopy
from hashlib import sha256
import os
from pathlib import Path
import subprocess
import sys
import gate
from semantic_lifting import common_program
from semantic_lifting.reviewed import digest, canonical, require, Review
from semantic_lifting.gold_space import read_gold
from ..strike_roster.roster import project
from ..repeated_roster.study import install as install_repeat
from ..components.components import location

here = Path(__file__).resolve().parent


def freeze():
    root = Path(os.environ["R"])
    f = root / os.environ["F"]
    installed = Path(os.environ["CAOUT"])
    physical = Path(os.environ["NSA"])
    files = dict(
        catalog=Path(os.environ["CAI"]),
        gold=installed / "projection.gold",
        parents=installed / "parents.json",
        roster=Path(os.environ["MUOUT"]) / "owned_attacks.json",
        policy=f / "choice_offers/policy.json",
        trial=f / "choice_worker/replay.py",
        controls=f / "choice_offers/control.json",
        reference=f / "repeated_worker/summary.json",
        projector=f / "strike_roster/roster.py",
        repeated=root / "semantic_lifting/repeated_offers.py",
        composition=f / "attack_composition/comparison.json",
        earlier=f / "repeated_roster/summary.json",
        permissions=f / "owned_strikes/roles.json",
        physical=f / "printed_attacks/summary.json",
        decisions=physical / "decisions.json",
        segments=physical / "segments.json",
        reader=root / "semantic_lifting/owned_strikes.py",
        compiler=root / "semantic_lifting/common_program.py",
        space=root / "semantic_lifting/gold_space.py",
    )
    for name in ("allocation", "life", "subscriptions"):
        files[name] = (
            Path(os.environ["FCR"])
            / "apps/live_control_server/services/attack_bundle"
            / (name + ".json")
        )
    pins = {k: gate.digest(p) for k, p in files.items()}
    for key, repo, rev in (("engine", "E", "CBENGINE"), ("buddy", "FCR", "MUMERGE")):
        pins[key] = sha256(
            subprocess.check_output(
                ["git", "rev-parse", os.environ[rev] + "^{tree}"], cwd=os.environ[repo]
            )
        ).hexdigest()
    return pins


def install(g, cards, key, row):
    node = g.nodes[key]
    ws = node["component_witnesses"]
    require(len(ws) == 1 and ws[0]["section"] == "Actions", "ambiguous parent")
    w = ws[0]
    owner = w["owner"]
    program = row["program"]
    seq = program["ports"]["offer"]["sequence"]
    require(
        owner in cards
        and owner == seq["owner"]
        and not program["held"]
        and digest(canonical(program)) == row["sha256"]
        and node["sequence_source"] == g.nodes[owner]["definition_witness"]["source"],
        "owner",
    )
    actions = cards[owner]["actions"]
    require(
        key not in actions
        and len(seq["choices"]) > 1
        and all(
            child in actions and actions[child]["sha256"] == pin
            for child, pin in seq["choices"].items()
        ),
        "wrong child",
    )
    actions[key] = dict(
        title=w["title"].removesuffix("."), at=location(w), sha256=row["sha256"]
    )


def history(g, bundle, built):
    singles = {
        k: built[k]
        for k, v in bundle["programs"].items()
        if "profile" in v["ports"]["offer"]
    }
    rebuilt = project(g, singles)
    for k in sorted(bundle["programs"].keys() - singles.keys()):
        if "choices" in built[k]["program"]["ports"]["offer"]["sequence"]:
            install(g, rebuilt, k, built[k])
        else:
            install_repeat(g, rebuilt, k, built[k])
    require(rebuilt == bundle["actors"], "graph roster drift")
    for i, entry in enumerate(bundle["previous"]):
        ids = entry["actions"]
        prior = dict(
            schema=bundle["schema"],
            source=bundle["source"],
            graph=entry["graph"],
            actors={
                actor: dict(card, actions=subset)
                for actor, card in rebuilt.items()
                if (subset := {k: v for k, v in card["actions"].items() if k in ids})
            },
            programs={k: bundle["programs"][k] for k in ids},
        )
        if i:
            prior["previous"] = bundle["previous"][:i]
        require(digest(canonical(prior)) == entry["release"], "earlier release drift")


def run(out):
    pins = freeze()
    prior = here.parent / "choice_worker/summary.json"

    def construct():
        baseline = gate.load(prior)
        require(
            baseline["parents"] == pins["parents"]
            and baseline["catalog"] == pins["catalog"],
            "worker drift",
        )
        old = gate.load(Path(os.environ["MUOUT"]) / "owned_attacks.json")
        data = deepcopy(old)
        g, u = read_gold(
            (Path(os.environ["CAOUT"]) / "projection.gold").read_bytes(), pins["gold"]
        )
        built, _ = common_program.compile_all(g, u)
        parents = gate.load(Path(os.environ["CAOUT"]) / "parents.json")
        existing = old["programs"]
        require(
            not existing.keys() & parents.keys()
            and all(built[k] == v for k, v in parents.items())
            and all(built[k]["program"] == v for k, v in existing.items()),
            "compiled roster drift",
        )
        cards = data["actors"]
        locs = gate.load(here.parent / "choice_offers/control.json")
        first = {
            k for k in parents if location(g.nodes[k]["component_witnesses"][0]) in locs
        }
        reverse = os.environ.get("PYTHONHASHSEED") == "93"
        refused = 0
        for group in [first, parents.keys() - first]:
            for k in sorted(group, reverse=reverse):
                changed = deepcopy(built[k])
                seq = changed["program"]["ports"]["offer"]["sequence"]
                foreign = next(
                    key
                    for key in sorted(existing)
                    if "profile" in existing[key]["ports"]["offer"]
                    and existing[key]["ports"]["offer"]["profile"]["owner"]
                    != seq["owner"]
                )
                del seq["choices"][sorted(seq["choices"])[-1]]
                seq["choices"][foreign] = built[foreign]["sha256"]
                changed["sha256"] = digest(canonical(changed["program"]))
                try:
                    install(g, cards, k, changed)
                except Review:
                    refused += 1
                install(g, cards, k, built[k])
                data["programs"][k] = built[k]["program"]
        data["graph"] = pins["gold"]
        data["previous"].append(
            dict(release=pins["roster"], graph=old["graph"], actions=sorted(existing))
        )
        history(g, data, built)
        stats = dict(
            preserved=len(existing),
            controls=len(first),
            transfer=len(parents) - len(first),
            owners=len(cards),
            refused=refused,
            history=len(data["previous"]),
            actions=len(data["programs"]),
        )
        require(
            stats
            == dict(
                preserved=313,
                controls=2,
                transfer=12,
                owners=234,
                refused=14,
                history=3,
                actions=327,
            ),
            "scope drift",
        )
        bundle = canonical(data)
        summary = dict(
            stats=stats,
            graph=data["graph"],
            bundle=digest(bundle),
            catalog=pins["catalog"],
            inputs={
                k: gate.digest(here / k)
                for k in ("study.py", "plan.json", "verify_install.py")
            },
        )
        out.mkdir()
        (out / "owned_attacks.json").write_bytes(bundle)
        (out / "summary.json").write_bytes(canonical(summary) + b"\n")
        return stats

    with gate.experiment(
        "h5-choice-roster",
        here / "plan.json",
        prior,
        dict(installation="choices"),
        pins,
        construct=construct,
    ) as receipt:
        print(receipt.stem, gate.load(receipt)["measurements"])


if __name__ == "__main__":
    run(Path(sys.argv[1]))
