"""Verify private #200 output against exported bytes and previous release."""

import json
import sys
from pathlib import Path

from semantic_lifting.reviewed import canonical, digest, require


def check(old, new, proof):
    def read(p):
        return json.loads(p.read_bytes())

    require(
        {p.name for p in old.glob("*.json")} == {p.name for p in new.glob("*.json")},
        "inventory",
    )
    for p in old.glob("*.json"):
        if p.stem not in {"factory", "saves"}:
            require(p.read_bytes() == (new / p.name).read_bytes(), p.name)
    receipts = read(proof)
    require(
        digest(proof.read_bytes())
        == "cd2229fd7396a00b7e06d577866c07b228a565efb5b64d80b19e3ea8ee3bc310",
        "unverified projection",
    )
    previous = read(old / "factory.json")
    current = read(new / "factory.json")
    pin = current.pop("canonical_sha256")
    require(
        digest(canonical(current)) == pin
        and current["evidence"]["graph"]["release"] == receipts["release"],
        "release",
    )
    expected = read(old / "saves.json")
    catalog = read(new / "saves.json")
    for k, row in reversed(list(receipts["routes"].items())):
        route = current["decision"]["routes"].pop()
        (step,) = route["steps"]
        entry = catalog["timed"].pop()
        require(
            step.pop("program") == entry["program"] == digest(canonical(row))
            and route == row
            and entry["action"] == k,
            "program",
        )
        require(
            entry["slots"] == list(range(step["level"], 10)) and entry["references"],
            "sheet action",
        )
        for ids in row["proof"].values():
            require(set(ids) <= current["evidence"]["units"].keys(), "evidence")
    require(
        catalog == expected and current["decision"] == previous["decision"],
        "regression",
    )
    print(pin)


if __name__ == "__main__":
    check(*map(Path, sys.argv[1:]))
