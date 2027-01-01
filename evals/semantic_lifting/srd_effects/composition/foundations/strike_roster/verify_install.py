"""Compare installed JSON-lines responses with the frozen composition replay."""

from pathlib import Path
from unittest.mock import patch
import json
import subprocess
import sys

from semantic_lifting.reviewed import canonical, digest, require
from ..strike_worker import replay

here = Path(__file__).resolve().parent


def run(binary, bundle):
    proof = json.loads((here / "summary.json").read_bytes())
    reference = json.loads((here.parent / "strike_worker/summary.json").read_bytes())
    raw = (bundle / "owned_attacks.json").read_bytes()
    require(digest(raw) == proof["bundle"], "different release")
    installed = json.loads(raw)
    programs = installed["programs"]
    controls = json.loads((here.parent / "owned_strikes/control.json").read_bytes())
    first = {
        k
        for card in installed["actors"].values()
        for k, m in card["actions"].items()
        if m["at"] in controls
    }
    require(len(first) == 2, "control scope")
    with subprocess.Popen(
        [binary, bundle, "--stdio"], stdin=subprocess.PIPE, stdout=subprocess.PIPE
    ) as worker:

        def ask(request):
            worker.stdin.write(canonical(request) + b"\n")
            worker.stdin.flush()
            return json.loads(worker.stdout.readline())

        def send(_paths, _programs, *, cases):
            return [
                ask(dict(owned_attack=dict(release=proof["bundle"], query=q)))
                for q in cases
            ]

        invalid = {"status": "invalid"}
        key = min(first)
        body = programs[key]["ports"]["offer"]["profile"]
        q = replay.request(key, body, min(body["distances"]))
        envelope = dict(release=proof["bundle"], query=q)
        for bad in [
            dict(owned_attack=envelope, extra=True),
            dict(owned_attack=dict(envelope, programs=programs)),
            dict(owned_attack=dict(envelope, release="stale")),
            dict(owned_attack=dict(envelope, query=dict(q, action="missing"))),
        ]:
            require(ask(bad) == invalid, "unexpected admission")
        with patch.object(replay, "batch", send):
            for name, keys in (
                ("controls", first),
                ("transfer", programs.keys() - first),
            ):
                stats, traces = replay.play(None, programs, keys, True)
                require(digest(canonical(traces)) == reference[name], "trace drift")
                print(
                    name, len(keys), stats["paid"], stats["refused"], stats["replayed"]
                )
        worker.stdin.close()
        require(worker.wait() == 0, "worker exit")


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
