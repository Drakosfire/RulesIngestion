"""Pass generated rank facts through the real Buddy process boundary."""

import json
import sys
from hashlib import sha256
from itertools import permutations
from pathlib import Path

from apps.live_control_server.services import attack_worker as worker


def canonical(data):
    return json.dumps(
        data, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False
    ).encode()


def run(out):
    bundle = out / "bundle"
    program = json.loads((bundle / "progression.json").read_bytes())["ports"][
        "progression"
    ]
    mixed = json.loads((bundle / "permissions.json").read_bytes())["mixed"]
    tracks = sorted(program["tracks"])
    levels = program["levels"]
    first, second = tracks[:2]
    example = dict(rank_lookup=dict(ranks=[[first, 1]], total=1))
    invalid = dict(status="invalid")
    assert worker.ask(example) == invalid
    worker.stop()
    worker.BUNDLE = bundle
    checks = singles = pairs = matching = 0
    h = sha256()

    def compare(total, inputs):
        payload = dict(rank_lookup=dict(ranks=inputs, total=total))
        answer = worker.ask(payload)
        assert answer.pop("total") == total
        individual = answer.pop("tracks")
        assert set(individual) == dict(inputs).keys()
        h.update(canonical([inputs, answer, individual]))
        return answer, individual

    for total in range(1, len(levels) + 1):
        for track in tracks:
            compare(total, [(track, total)])
            singles += 1
        for a, b in permutations(tracks, 2):
            for n in range(1, total):
                row, values = compare(total, [(a, n), (b, total - n)])
                pairs += 1
                if (
                    a == mixed["caster"]
                    and b == mixed["other"]
                    and total - n in mixed["ranks"]
                ):
                    assert row["bonus"] == mixed["proficiency"][str(total)]
                    cap = {
                        str(i): int(v)
                        for i in range(1, 10)
                        if (v := values[a][f"Spell Slots Level {i}"]) is not None
                    }
                    assert cap == mixed["slots"][str(n)]
                    matching += 1
    for i, cell in enumerate(levels):
        points = cell["threshold"]
        for p, rank in [(points, i + 1), (points + 1, i + 1)] + (
            [(points - 1, i)] if i else []
        ):
            actual = worker.ask(dict(rank_lookup=dict(points=p)))
            assert actual == dict(**levels[rank - 1], tracks={}, total=rank)
            checks += 1
    faults = [
        dict(points=-1),
        dict(points=True),
        dict(points=0, ranks=[[first, 1]], total=1),
        dict(ranks=[[first, 1], [first, 1]], total=2),
        dict(ranks=[], total=0),
        dict(ranks=[[second, 1]], total=2),
        dict(ranks=[[first, 20], [second, 1]], total=21),
        dict(ranks=[[first, False]], total=1),
        dict(ranks=[["uncited", 2]], total=2),
        dict(ranks=[[first, 1]], total=1, bonus=9),
        dict(ranks=[[first, 0], [second, 1]], total=1),
    ]
    for fault in faults:
        assert worker.ask(dict(rank_lookup=fault)) == invalid
    assert worker.ask(dict(**example, capability={})) == invalid
    replay = worker.ask(example)
    worker.stop()
    assert "total" in replay and worker.ask(example) == replay
    worker.stop()
    return dict(
        singles=singles,
        pairs=pairs,
        mixed=matching,
        thresholds=checks,
        holds=len(faults) + 2,
        replay=1,
        trace=h.hexdigest(),
    )


if __name__ == "__main__":
    if not __debug__:
        raise ValueError("assertions disabled")
    directory = Path(sys.argv[1])
    (directory / "observed.json").write_bytes(canonical(run(directory)))
