"""Exercise the frozen Buddy sheet rank reader in its own environment."""

import json
import os
import sys
from itertools import permutations
from pathlib import Path

from apps.live_control_server.services.action_economy import ranks_for


def check():
    party = json.loads((Path(os.environ["F"]) / "characters.json").read_text())
    labels = [a["job"] for a in party]
    assert len(set(labels)) == len(party) == 12
    fixtures = 0
    for source in labels:
        for rank in range(1, 21):
            expected = {source.lower(): rank}
            assert ranks_for(dict(classes=f"{source} {rank}", level=rank)) == expected
            fixtures += 1
    pairs = 0
    for a, b in permutations(labels, 2):
        for total in range(2, 21):
            for rank in range(1, total):
                expected = {a.lower(): rank, b.lower(): total - rank}
                assert (
                    ranks_for(
                        dict(classes=f"{a} {rank} / {b} {total - rank}", level=total)
                    )
                    == expected
                )
                pairs += 1
    for bad, total in [
        (f"{labels[0]} 1", 2),
        (f"{labels[0]} 1, {labels[0]} 1", 2),
        (f"{labels[0]} 20 / {labels[1]} 1", 21),
        (labels[0], 1),
    ]:
        assert ranks_for(dict(classes=bad, level=total)) == {}
    return dict(singles=fixtures, pairs=pairs, sheets=len(labels), refused=4)


if __name__ == "__main__":
    if not __debug__:
        raise ValueError("assertions disabled")
    Path(sys.argv[1]).write_text(json.dumps(check()))
