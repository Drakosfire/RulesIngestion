"""Run the actual Buddy fixture requests against both offline workers."""

import json
from pathlib import Path
import subprocess
import sys

TESTS = "live_attack paid_attack roll_cast derived_ac recipient_cast graph_cast cast_permissions".split()


def main():
    import pytest

    sys.path.insert(0, str(Path.cwd()))
    sys.path.insert(0, str(Path.cwd() / "src"))
    from apps.live_control_server.services import attack_worker

    outputs = []
    original = attack_worker.ask
    attack_worker.BUNDLE = Path(sys.argv[1])
    with subprocess.Popen(
        [sys.argv[2], sys.argv[3], "--stdio"],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
    ) as prior:

        def compare(data):
            raw = (
                json.dumps(data, allow_nan=False, separators=(",", ":")).encode()
                + b"\n"
            )
            prior.stdin.write(raw)
            prior.stdin.flush()
            expected = json.loads(prior.stdout.readline())
            actual = original(data)
            if expected != actual:
                raise AssertionError("worker drift")
            outputs.append([data, actual])
            return actual

        attack_worker.ask = compare
        try:
            code = pytest.main(
                [
                    "-p",
                    "no:cacheprovider",
                    "-q",
                    "-x",
                    *["tests/test_" + t + ".py" for t in TESTS],
                ]
            )
        finally:
            prior.stdin.close()
            attack_worker.stop()
        if code:
            raise SystemExit(code)
    Path(sys.argv[4]).write_text(json.dumps(outputs, sort_keys=True))


if __name__ == "__main__":
    main()
