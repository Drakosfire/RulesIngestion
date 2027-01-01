"""Attach source-backed target observations to an otherwise unchanged action release."""

from hashlib import sha256
from pathlib import Path
from copy import deepcopy
import os, subprocess, sys, gate
from semantic_lifting import common_program
from semantic_lifting.reviewed import Review, Slice, canonical, digest, require
from semantic_lifting.gold_space import read_gold, project_gold
from ..components.components import location
from ..components.study import spans
from ..choice_roster.study import history
from .binding import bounded, verify, targets

here = Path(__file__).resolve().parent


def freeze():
    root = Path(os.environ["R"])
    f = root / os.environ["F"]
    installed = Path(os.environ["CGOUT"])
    physical = Path(os.environ["NSA"])
    files = dict(
        catalog=Path(os.environ["CDI"]),
        gold=installed / "projection.gold",
        roster=Path(os.environ["CGOUT"]) / "owned_attacks.json",
        composition=f / "attack_composition/comparison.json",
        earlier=f / "choice_roster/summary.json",
        permissions=f / "owned_strikes/roles.json",
        physical=f / "printed_attacks/summary.json",
        decisions=physical / "decisions.json",
        segments=physical / "segments.json",
        reader=root / "semantic_lifting/owned_strikes.py",
        installation=f / "conditional_hit_roster/study.py",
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
    prior = here.parent / "conditional_hit_roster/summary.json"

    def construct():
        baseline = gate.load(prior)
        require(
            pins["gold"] == baseline["graph"] and pins["roster"] == baseline["bundle"],
            "release",
        )
        root = Path(os.environ["CGOUT"])
        data = gate.load(root / "owned_attacks.json")
        source = data["source"]
        require(source == pins["source"], "revision")
        path = root / "projection.gold"
        g, u = read_gold(path.read_bytes(), pins["gold"])
        owners = set(data["actors"])
        values = gate.load(here / "values.json")
        headers = bounded(g, spans(os.environ["SRD"]), owners, source)
        policy = gate.load(here.parent / "conditional_hits/policy.json")
        domain, label = policy["ordering"], policy["grant"]["condition"]
        edges = deepcopy(g.edges)
        existing = {e["subject"]: e for e in edges if "starting_values" in e}
        require(
            owners == existing.keys()
            and values.keys() == {v["at"] for v in data["actors"].values()},
            "owner scope",
        )
        pilot = {
            k
            for k, v in data["actors"].items()
            if v["at"] in {"364@313,39", "337@63,528"}
        }
        reverse = os.environ.get("PYTHONHASHSEED") == "93"
        refused = 0
        for group in [pilot, owners - pilot]:
            for k in sorted(group, reverse=reverse):
                node = g.nodes[k]
                loc = location(node["definition_witness"])
                require(loc == data["actors"][k]["at"], "definition")
                f = values[loc]
                rows = headers[k]
                verify(node, rows, f, domain, label)
                for mutation, bad in [
                    (dict(f, speed=f["speed"] + 1), rows),
                    (dict(f, immune=not f["immune"]), rows),
                    (
                        dict(f, size=[next(s for s in domain if s not in f["size"])]),
                        rows,
                    ),
                    (f, rows[:-1]),
                    (f, rows + rows),
                ]:
                    try:
                        verify(node, bad, mutation, domain, label)
                    except Review:
                        refused += 1
                existing[k].update(
                    target_observations=f, header_sha256=digest(canonical(rows))
                )
        updated = Slice(g.nodes, edges, g.evidence)
        meta = gate.load(path)["graph"]["sources"]
        raw = project_gold(
            updated,
            u,
            release=meta["release"],
            overlays=meta["overlays"] + [digest(canonical(values))],
        )
        graph, units = read_gold(raw, digest(raw))
        subjects = targets(graph, owners, source, headers, domain, label)
        for k in sorted(owners):
            item = existing[k]
            other = next(a for a in sorted(owners) if a != k)
            try:
                targets(
                    Slice(g.nodes, [dict(item, subject=other)], g.evidence),
                    {other},
                    source,
                    headers,
                    domain,
                    label,
                )
            except Review:
                refused += 1
        built, held = common_program.compile_all(graph, units)
        require(
            (built, held) == common_program.compile_all(g, u)
            and all(built[k]["program"] == p for k, p in data["programs"].items()),
            "program drift",
        )
        history(graph, data, built)
        data.update(graph=digest(raw), subjects=subjects)
        stats = dict(
            preserved=len(data["programs"]),
            controls=len(pilot),
            transfer=len(owners - pilot),
            immune=sum(s["immunities"][label] for s in subjects.values()),
            refused=refused,
            history=len(data["previous"]),
            reopened=len(subjects),
        )
        require(
            stats
            == dict(
                preserved=345,
                controls=2,
                transfer=244,
                immune=7,
                refused=1476,
                history=4,
                reopened=246,
            ),
            "scope",
        )
        require(
            sum(len(s["properties"]["size"]) > 1 for s in subjects.values()) == 29,
            "size alternatives",
        )
        bundle = canonical(data)
        summary = dict(
            stats=stats,
            graph=data["graph"],
            bundle=digest(bundle),
            catalog=pins["catalog"],
            inputs={
                k: gate.digest(here / k)
                for k in (
                    "study.py",
                    "binding.py",
                    "values.json",
                    "plan.json",
                    "verify_install.py",
                )
            },
        )
        out.mkdir()
        (out / "projection.gold").write_bytes(raw)
        (out / "owned_attacks.json").write_bytes(bundle)
        (out / "summary.json").write_bytes(canonical(summary) + b"\n")
        return stats

    with gate.experiment(
        "h5-roster-target-facts",
        here / "plan.json",
        prior,
        dict(binding="target"),
        pins,
        construct=construct,
    ) as receipt:
        print(receipt.stem, gate.load(receipt)["measurements"])


if __name__ == "__main__":
    run(Path(sys.argv[1]))
