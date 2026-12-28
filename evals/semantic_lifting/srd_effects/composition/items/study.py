"""Compare the complete parent and the installed worker. Private artifacts stay local."""

import json, os, sys, subprocess, shutil
from pathlib import Path
from tempfile import TemporaryDirectory
import gate
from semantic_lifting.common_program import compile_all
from semantic_lifting.items import release, extend
from semantic_lifting.gold_space import read_gold, project_gold
from semantic_lifting.reviewed import canonical, digest, require
from cases import verify

HERE = Path(__file__).parent
BASE = Path(os.environ["EQ"]) / "transfer17"
OUT = Path(os.environ["IT"])
WORKER = Path(os.environ["CARGO_TARGET_DIR"]) / "debug" / "attacks"
BUNDLE = Path(os.environ["BU"]) / "apps/live_control_server/services/attack_bundle"


def tree(paths):
    return digest(canonical([(p.name, gate.digest(p)) for p in sorted(paths)]))


def pins():
    for ext in ("", ".compiled", ".gold"):
        require(
            gate.digest(BASE.with_suffix(ext))
            == gate.digest(BASE.with_name("transfer71" + ext)),
            "paired parent",
        )
    require(
        gate.digest(BASE)
        == gate.digest(HERE.parent / "equipment/transfer-receipt.json"),
        "prior receipt",
    )
    return dict(
        gold=gate.digest(BASE.with_suffix(".gold")),
        compiled=gate.digest(BASE.with_suffix(".compiled")),
        compiler=tree(Path("semantic_lifting").rglob("*.py")),
        engine=gate.digest(WORKER),
        harness=tree(HERE.glob("*.py")),
        roles=gate.digest(HERE / "roles.json"),
        bundle=tree(p for p in BUNDLE.glob("*.json") if p.name != "items.json"),
    )


def setting(stage, f):
    return (
        {"implementation": digest(canonical(f))}
        if stage == "control"
        else {"graph": f["roles"]}
    )


def parent(stage):
    return BASE if stage == "control" else OUT / "control17"


def family(stage, f):
    return "h4-inventory-" + digest(canonical(f))[:12] + "-" + stage


def run(stage, out):
    transfer = stage == "transfer"
    raw = BASE.with_suffix(".gold").read_bytes()
    g, u = read_gold(raw, gate.load(BASE)["graph"])
    src = json.loads(raw)["graph"]["sources"]
    roles = gate.load(HERE / "roles.json")
    if not transfer:
        roles = {k: v for k, v in roles.items() if "restore" in v}
    for k, links in roles.items():
        g.nodes[k]["item_roles"] = sorted(links)
        for role, v in links.items():
            g.edges.append(
                dict(subject=k, predicate="uses_concept", object=v, item_role=role)
            )
    raw = project_gold(
        g,
        u,
        release=src["release"],
        overlays=src["overlays"] + [digest(canonical(roles))],
    )
    g, u = read_gold(raw, digest(raw))
    rows, holds = compile_all(g, u)
    prior = gate.load(BASE.with_suffix(".compiled"))
    require(
        holds == prior["stops"] and rows.keys() - prior["rows"].keys() == roles.keys(),
        str([holds.get(k) for k in roles]),
    )
    require(all(canonical(rows[k]) == canonical(v) for k, v in prior["rows"].items()), "program drift")
    bundle = release(g, rows)
    removed = 0
    for e in [e for e in g.edges if "item_role" in e]:
        g.edges.remove(e)
        good, bad = {}, {}
        extend(g, u, "h4.action/1", good, bad)
        require(set(bad) == {e["subject"]}, "orphan grant")
        g.edges.append(e)
        removed += 1
    with TemporaryDirectory(dir=OUT) as tmp:
        path = Path(tmp)
        for f in BUNDLE.glob("*.json"):
            if f.name != "items.json":
                shutil.copy(f, path / f.name)
        (path / "items.json").write_bytes(canonical(bundle))
        with subprocess.Popen(
            [WORKER, tmp, "--stdio"], stdin=subprocess.PIPE, stdout=subprocess.PIPE
        ) as worker:

            def send(x):
                worker.stdin.write(canonical(dict(item=x)) + b"\n")
                worker.stdin.flush()
                return json.loads(worker.stdout.readline())

            proof = verify(send, bundle, transfer)
            worker.stdin.close()
            require(worker.wait() == 0, "worker")
    if transfer:
        require(
            gate.load(parent(stage))["proof"].items() <= proof.items(), "lost control"
        )
    gear = {k: v for k, v in g.nodes.items() if k.startswith("equipment_gear_")}
    require(len(gear) == 82 and len(gate.load(BASE)["trials"]) == 38, "inventory")
    result = dict(
        proof=proof,
        graph=digest(raw),
        bundle=digest(canonical(bundle)),
        removed=removed,
        parent=gate.digest(parent(stage)),
        programs={k: rows[k]["sha256"] for k in roles},
    )
    out.write_bytes(canonical(result))
    out.with_suffix(".bundle").write_bytes(canonical(bundle))
    out.with_suffix(".gold").write_bytes(raw)
    return dict(
        prior=len(prior["rows"]),
        gear=len(gear),
        removed=removed,
        verified=len(proof),
        refusals=sum(v == "invalid" for v in proof.values()),
    )


if __name__ == "__main__":
    stage = sys.argv[1]
    require(stage in ("control", "transfer"), "stage")
    f = pins()
    if stage == "transfer":
        require(
            f == gate.load(HERE / "control-plan.json")["freeze"]
            and gate.digest(parent(stage)) == gate.digest(OUT / "control71"),
            "freeze",
        )

    def construct():
        values = run(stage, Path(sys.argv[2]))
        require(f == pins(), "drift")
        return values

    with gate.experiment(
        family(stage, f),
        HERE / (stage + "-plan.json"),
        parent(stage),
        setting(stage, f),
        f,
        check=len(sys.argv) == 2,
        construct=construct,
    ) as receipt:
        if receipt:
            print(
                receipt.stem,
                gate.load(receipt)["measurements"],
                gate.digest(sys.argv[2]),
            )
