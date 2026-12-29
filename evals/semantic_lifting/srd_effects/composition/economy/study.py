"""Preflight and paired economy checks. Private snapshots stay local."""

import json, os, sys, shutil, subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
import gate
from semantic_lifting import economy as ec
from semantic_lifting.gold_space import project_gold, read_gold
from semantic_lifting.reviewed import digest, canonical, require, Review
from evals.semantic_lifting.srd_effects.composition.items.cases import verify

HERE = Path(__file__).parent
BASE = Path(os.environ["IT"]) / "transfer17"
BUNDLE = Path(os.environ["BU"]) / "apps/live_control_server/services/attack_bundle"
WORKER = Path(os.environ["CARGO_TARGET_DIR"]) / "debug/attacks"
GOLD = BASE.with_suffix(".gold")


def trial(port, tmp, scenario):
    (tmp / "economy.json").write_bytes(canonical(port))
    with subprocess.Popen(
        [WORKER, tmp, "--stdio"], stdin=subprocess.PIPE, stdout=subprocess.PIPE
    ) as proc:

        def ask(**data):
            proc.stdin.write(canonical(data) + b"\n")
            proc.stdin.flush()
            return json.loads(proc.stdout.readline())

        result = scenario(ask)
        proc.stdin.close()
        require(proc.wait() == 0, "worker")
        return result


def actor(*features):
    return dict(
        actor="a",
        owner="a",
        event="e",
        windows=dict(own="t", turn="t", round="r", rest="s"),
        features=list(features),
        receipts=[],
    )


def choose(send, q, k, expect=True, source=None):
    p = send(economy=q)
    require(p["status"] == "quoted", "construction")
    options = [v for v in p["choices"][k] if source is None or v["source"] == source]
    require(bool(options) == expect, str((k, source, q)))
    if not expect:
        return
    q["receipts"].extend(options[0]["receipts"])
    q["event"] += "."
    return options[0]["receipts"][0]


def standard(send):
    proof = verify(lambda x: send(item=x), gate.load(BUNDLE / "items.json"), True)
    require(proof == gate.load(BASE)["proof"], "prior inventory")
    q = actor("Fighter:5", "maneuver")
    q["resource"] = "weapon"
    first = choose(send, q, "Attack")
    choose(send, q, "Attack", False)
    q.pop("resource")
    second = choose(send, q, "replace")
    require(
        second["parent"] == first["parent"]
        and second["units"] == 0
        and second["sequence"] == 2,
        "replace",
    )
    choose(send, q, "Attack", False)
    choose(send, q, "Magic", False)
    choose(send, q, "bonus_paid")
    q.update(owner="other", trigger="offer")
    choose(send, q, "response_paid", False)
    q["windows"]["turn"] = "next"
    choose(send, q, "response_paid")
    q["windows"]["turn"] = "third"
    choose(send, q, "respond", False)
    q["windows"]["own"] = "third"
    choose(send, q, "respond")
    q = actor("reactive")
    q.update(trigger="offer", owner="other")
    choose(send, q, "respond")
    choose(send, q, "respond", False)
    q["windows"]["turn"] = "next"
    choose(send, q, "respond")
    q = actor("order")
    choose(send, q, "order")
    choose(send, q, "bonus", False)
    q = actor("Fighter:5", "haste", "surge")
    choose(send, q, "Magic")
    choose(send, q, "Magic", False)
    require(choose(send, q, "Attack", source="opportunity")["capacity"] == 1, "limited")
    choose(send, q, "Attack", False, "opportunity")
    choose(send, q, "Attack", source="surge")
    choose(send, q, "Attack", source="surge")
    choose(send, q, "Attack", False)
    q["windows"]["own"] = "next"
    choose(send, q, "Attack", False, "surge")
    q = actor("Fighter:5", "slow")
    choose(send, q, "Attack")
    choose(send, q, "Attack", False)
    choose(send, q, "bonus", False)
    q.update(trigger="offer")
    choose(send, q, "respond", False)
    q = actor("slow")
    choose(send, q, "bonus")
    choose(send, q, "Attack", False)
    q = actor("Fighter:5", "Ranger:5")
    require(choose(send, q, "Attack")["capacity"] == 2, "nonstacking")
    q = actor("incapacitated")
    choose(send, q, "Attack", False)
    choose(send, q, "bonus", False)
    return len(proof)


def points(send):
    q = actor("boost")
    choose(send, q, "pair")
    choose(send, q, "pair", False)
    choose(send, q, "single", source="points")
    choose(send, q, "single", source="gift")
    choose(send, q, "single", False)
    q.update(trigger="event")
    choose(send, q, "guard")
    q["windows"]["turn"] = "later"
    choose(send, q, "all")
    choose(send, q, "guard", False)
    q["windows"]["round"] = "later"
    choose(send, q, "guard")
    choose(send, q, "move")
    q["units"] = 6
    choose(send, q, "move", False)
    return len(
        [k for k in ("single", "pair", "all") if k in send(economy=q)["choices"]]
    )


def directions():
    from evals.semantic_lifting.srd_effects.composition.direction import facts, replay

    baseline = HERE.parent / "direction"
    pins = gate.load(baseline / "control-plan.json")["freeze"]
    for key, path in facts.inputs().items():
        require(gate.digest(path) == pins["input-" + key], "source changed")
    profile = facts.profile(facts.evidence())
    cases = Path(os.environ["IT"]).parent / "direction" / "transfer17.compiled"
    rows = gate.load(cases)["rows"]
    paths = dict(probe=WORKER.with_name("composition-probe"), bundle=BUNDLE)
    counts = []
    for key, expected in gate.load(baseline / "transfer-receipt.json")[
        "proofs"
    ].items():
        programs = {k: rows[k]["program"] for k in (key, "spell_slow")}
        require(
            digest(canonical(programs[key])) == expected["program"], "program changed"
        )
        actual = replay.verify(
            paths, programs, key, profile, expected["kind"] == "action option"
        )
        require(actual.items() <= expected.items(), "direction regression")
        counts.append(actual["settled"])
    return sum(counts)


def construct():
    raw = GOLD.read_bytes()
    source = json.loads(raw)["graph"]["sources"]
    g, u = read_gold(raw, gate.load(BASE)["graph"])
    ec.bind(g)
    updated = project_gold(
        g,
        u,
        release=source["release"],
        overlays=source["overlays"] + [gate.digest(ec.__file__)],
    )
    g, u = read_gold(updated, digest(updated))
    port = ec.compile_policy(g)
    removed = 0
    for edge in list(g.edges):
        if edge["subject"] != ec.ROOT or edge.get("role") not in ec.ROLES:
            continue
        g.edges.remove(edge)
        try:
            ec.compile_policy(g)
        except Review:
            removed += 1
        g.edges.append(edge)
    require(removed == len(ec.ROLES), "dangling role")
    with TemporaryDirectory() as path:
        tmp = Path(path)
        for p in BUNDLE.glob("*.json"):
            shutil.copy(p, tmp / p.name)
        binary = gate.digest(WORKER)
        items = trial(port, tmp, standard)
        choices = trial(ec.program(gate.load(HERE / "points.json")), tmp, points)
        require(binary == gate.digest(WORKER), "changed consumer")
    out = Path(sys.argv[1])
    out.with_suffix(".json").write_bytes(canonical(port))
    out.write_bytes(
        canonical(
            dict(
                graph=digest(updated),
                worker=binary,
                port=port["proof"],
                casting=len(port["casting"]),
                scenarios=gate.digest(__file__),
                transfer=gate.digest(HERE / "points.json"),
            )
        )
    )
    return dict(
        directions=directions(),
        items=items,
        allowances=len(port["ports"]["economy"]["pools"]),
        point_choices=choices,
        removed=removed,
        refused=sum(x == "invalid" for x in gate.load(BASE)["proof"].values()),
    )


if __name__ == "__main__":
    require(
        gate.digest(BASE) == gate.digest(HERE.parent / "items/transfer-receipt.json"),
        "item baseline",
    )
    frozen = dict(gold=gate.digest(GOLD), items=gate.digest(BUNDLE / "items.json"))
    with gate.experiment(
        "h4-shared-windows-v1",
        HERE / "plan.json",
        BASE,
        {"accounting": "shared-windows"},
        frozen,
        check=len(sys.argv) == 1,
        construct=construct,
    ) as receipt:
        if receipt:
            print(receipt.stem, gate.load(receipt)["measurements"])
