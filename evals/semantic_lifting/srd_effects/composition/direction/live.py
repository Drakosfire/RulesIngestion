"""Package the reviewed equipment transfer. No inference or executable overlays."""

from hashlib import sha256
import json
from pathlib import Path
import sys

HERE = Path(__file__).parent


def encode(data):
    return json.dumps(
        data, sort_keys=True, ensure_ascii=False, separators=(",", ":")
    ).encode()


def package(rows):
    approved = json.loads(
        (HERE.parent / "equipment/transfer-receipt.json").read_bytes()
    )["programs"]
    evidence = json.loads((HERE / "live-evidence.json").read_bytes())
    grants = {}
    for key, pin in approved.items():
        program = rows[key]["program"]
        if sha256(encode(program)).hexdigest() != pin or program["held"]:
            raise ValueError("Unverified program")
        terms = program["ports"]["offer"]
        if terms["action"] == "Attack":
            equipment = pin
            continue
        if terms["action"] != "Reaction" or not terms["loadout"]:
            raise ValueError("Unsupported response")
        source = evidence["owners"][key]
        expected = {
            ("replace", None): ("replace", "maneuver"),
            ("spend", "Bonus Action"): ("order", "order"),
        }
        cost = terms["cost"]
        if expected.get((cost["activation"], cost.get("action"))) != (
            source["operation"],
            source["feature"],
        ):
            raise ValueError("Unverified activation")
        grants[key] = dict(program=program, digest=pin, **source)
    if grants.keys() != evidence["owners"].keys():
        raise ValueError("Unexpected grants")
    return dict(attack=equipment, grants=grants, riders=evidence["riders"])


if __name__ == "__main__":
    Path(sys.argv[2]).write_bytes(
        encode(package(json.loads(Path(sys.argv[1]).read_bytes())["rows"])) + b"\n"
    )
