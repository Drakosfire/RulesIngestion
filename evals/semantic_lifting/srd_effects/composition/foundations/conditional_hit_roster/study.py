"""Install graph-bound hit grants without widening earlier grants."""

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
from ..choice_roster.study import history
from ..components.study import spans
from ..strike_roster.roster import anchor
from semantic_lifting.gold_space import project_gold
from ..components.components import location

here = Path(__file__).resolve().parent


def freeze():
    root = Path(os.environ["R"])
    f = root / os.environ["F"]
    installed = Path(os.environ["CEOUT"])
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
        reader=root / "semantic_lifting/owned_strikes.py",
        offers=installed / "offers.json",
        reference=f / "choice_worker/summary.json",
        trial=f / "conditional_hit_worker/replay.py",
        source=Path(os.environ["SRD"]),
        prior_installer=f / "choice_roster/study.py",
        span_reader=f / "components/study.py",
        controls=f / "conditional_hits/control.json",
        policy=f / "conditional_hits/policy.json",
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
    for name in ("allocation", "life", "subscriptions"):
        files[name] = (
            Path(os.environ["FCR"])
            / "apps/live_control_server/services/attack_bundle"
            / (name + ".json")
        )
    pins = {k: gate.digest(p) for k, p in files.items()}
    for key, repo, rev in (("engine", "E", "CFENGINE"), ("buddy", "FCR", "CCMERGE")):
        pins[key] = sha256(
            subprocess.check_output(
                ["git", "rev-parse", os.environ[rev] + "^{tree}"], cwd=os.environ[repo]
            )
        ).hexdigest()
    return pins


def run(out):
    pins = freeze()
    prior = here.parent / "conditional_hit_worker/summary.json"

    def construct():
        baseline = gate.load(prior)
        require(
            baseline["offers"] == pins["offers"]
            and baseline["catalog"] == pins["catalog"],
            "worker drift",
        )
        old = gate.load(Path(os.environ["CCOUT"]) / "owned_attacks.json")
        data = deepcopy(old)
        g, u = read_gold(
            (Path(os.environ["CEOUT"]) / "projection.gold").read_bytes(), pins["gold"]
        )
        before = common_program.compile_all(g, u)
        rows = gate.load(Path(os.environ["CEOUT"]) / "offers.json")
        new = {g.nodes[k]["component_witnesses"][0]["owner"] for k in rows} - old[
            "actors"
        ].keys()
        values = gate.load(here / "values.json")
        require(len(new) == 12 and pins["source"] == old["source"], "new owners")
        updated = anchor(g, pins["source"], spans(os.environ["SRD"]), values, new)
        meta = gate.load(Path(os.environ["CEOUT"]) / "projection.gold")["graph"][
            "sources"
        ]
        raw = project_gold(
            updated,
            u,
            release=meta["release"],
            overlays=meta["overlays"] + [digest(canonical(values))],
        )
        g, u = read_gold(raw, digest(raw))
        built, holds = common_program.compile_all(g, u)
        require(before == (built, holds), "program drift")
        offers = rows
        existing = old["programs"]
        require(
            not existing.keys() & offers.keys()
            and all(built[k] == v for k, v in offers.items())
            and all(built[k]["program"] == v for k, v in existing.items()),
            "compiled roster drift",
        )
        cards = data["actors"]
        locs = gate.load(here.parent / "conditional_hits/control.json")
        first = {
            k for k in offers if location(g.nodes[k]["component_witnesses"][0]) in locs
        }
        reverse = os.environ.get("PYTHONHASHSEED") == "93"
        refused = 0
        for group in [first, offers.keys() - first]:
            for k in sorted(group, reverse=reverse):
                changed = deepcopy(built[k])
                profile = changed["program"]["ports"]["offer"]["profile"]
                profile["owner"] = next(
                    other
                    for other in sorted(old["actors"])
                    if other != profile["owner"]
                )
                changed["sha256"] = digest(canonical(changed["program"]))
                try:
                    project(g, {k: changed})
                except Review:
                    refused += 1
                (card,) = project(g, {k: built[k]}).items()
                owner, action = card
                actions = action.pop("actions")
                dest = cards.setdefault(owner, dict(action, actions={}))
                require(
                    dict(dest, actions={}) == dict(action, actions={})
                    and k not in dest["actions"],
                    "owner drift",
                )
                dest["actions"].update(actions)
                data["programs"][k] = built[k]["program"]
        data["graph"] = digest(raw)
        data["previous"].append(
            dict(release=pins["roster"], graph=old["graph"], actions=sorted(existing))
        )
        history(g, data, built)
        stats = dict(
            preserved=len(existing),
            controls=len(first),
            transfer=len(offers) - len(first),
            owners=len(cards),
            refused=refused,
            history=len(data["previous"]),
            actions=len(data["programs"]),
        )
        require(
            stats
            == dict(
                preserved=327,
                controls=2,
                transfer=16,
                owners=246,
                refused=18,
                history=4,
                actions=345,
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
                for k in ("study.py", "plan.json", "verify_install.py", "values.json")
            },
        )
        out.mkdir()
        (out / "projection.gold").write_bytes(raw)
        (out / "owned_attacks.json").write_bytes(bundle)
        (out / "summary.json").write_bytes(canonical(summary) + b"\n")
        return stats

    with gate.experiment(
        "h5-conditional-hit-roster",
        here / "plan.json",
        prior,
        dict(installation="conditional"),
        pins,
        construct=construct,
    ) as receipt:
        print(receipt.stem, gate.load(receipt)["measurements"])


if __name__ == "__main__":
    run(Path(sys.argv[1]))
