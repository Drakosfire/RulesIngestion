from pathlib import Path
import json
from hashlib import sha256


def test_rank_proof():
    root = (
        Path(__file__).resolve().parents[2]
        / "evals/semantic_lifting/srd_effects/composition/foundations/rank_axes"
    )
    content = (root / "summary.json").read_bytes()
    assert (
        sha256(content).hexdigest()
        == "af61b481dd4f0fb6d5edce2e22f435eebf5092ce7fdb643a4f9deefd8423047d"
    )
    summary = json.loads(content)
    stats = summary["stats"]
    assert stats == dict(
        negative=31,
        sheets=12,
        independent=37,
        tables=13,
        levels=20,
        retained=174,
        singles=12 * 20,
        pairs=12 * 11 * sum(range(1, 20)),
    )
    assert summary["host"] == dict(
        pairs=stats["pairs"], singles=stats["singles"], sheets=12, refused=4
    )
    assert (
        summary["previous"]
        == json.loads((root.parent / "graph_composition/summary.json").read_bytes())[
            "revision"
        ]
    )
    assert (
        summary["policy"]
        == sha256(
            json.dumps(
                json.loads((root / "roles.json").read_bytes()),
                sort_keys=True,
                separators=(",", ":"),
            ).encode()
        ).hexdigest()
    )
