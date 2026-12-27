"""Publish per-root evidence from the pinned final comparison. No spell allowlist."""

import csv
from hashlib import sha256
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
REPORT = "053087433f00a023bdf75b09a9155e7dcaca6226d1deaae46f8b79f3256a5eb2"


def read(path, pin):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != pin:
        raise ValueError("changed input " + path.name)
    return raw.decode()


def digest(data):
    return sha256(
        json.dumps(
            data, sort_keys=True, ensure_ascii=False, separators=(",", ":")
        ).encode()
    ).hexdigest()


def catalog(path):
    final = json.loads(read(path, REPORT))
    data = json.loads(read(path.with_suffix(".compiled"), final["programs"]))
    pins = json.loads(
        (HERE.parent / "composition/common/h4-common-rebuild.json").read_bytes()
    )["freeze"]
    baseline = list(
        csv.DictReader(read(HERE / "results/actions.csv", pins["catalog"]).splitlines())
    )
    ids = {r["spell"] for r in baseline}
    if (
        len(ids) != 339
        or data["revision"] != pins["revision"]
        or set(data["rows"]) | set(data["holds"]) != ids
    ):
        raise ValueError("wrong graph")
    parity = final["parity"]
    worker = parity["worker"]
    for prior in baseline:
        key = prior["spell"]
        row = data["rows"].get(key, {})
        program = row.get("program", {})
        ports = program.get("ports", {})
        entry = [k for k in ("attack", "save", "automatic") if k in ports]
        consumers = sorted(
            {k for name in entry for k in ports[name] if k != "entry"}
            | ({"repeat"} if "repeat" in ports else set())
        )
        actor = worker["settled"].get(key, 0)
        stages = 14 if key in worker["stages"] else 0
        case = parity["reports"].get(key, {})
        counts = case.get("counts", {})
        settled = counts.get("settled", 0)
        component = counts.get("component", 0)
        complete = bool(actor or stages or settled)
        if (
            complete != (prior["status"] == "constructed")
            or bool(component) != bool(program.get("held"))
            or bool(row) != bool(component or complete)
        ):
            raise ValueError("unverified " + key)
        if row and digest(program) != row["sha256"]:
            raise ValueError("wrong program " + key)
        yield dict(
            spell=key,
            name=prior["name"],
            pages=prior["pages"],
            status=prior["status"],
            previous_linked=prior["linked_action"],
            common="complete" if complete else "component" if component else "outside",
            entry=" ".join(entry),
            consumers=" ".join(consumers),
            proposals=actor,
            lifecycle=stages,
            settlements=settled,
            refusals=counts.get("hold", 0),
            components=component,
            program_sha256=row.get("sha256", ""),
            proof_sha256=digest(row["proof"]) if row else "",
            binding_sha256=worker["bindings"].get(key, ""),
            trace_sha256=worker["stages"].get(key, case.get("sha256", "")),
            remaining=prior["remaining"],
        )


if __name__ == "__main__":
    rows = list(catalog(Path(sys.argv[1])))
    writer = csv.DictWriter(sys.stdout, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
