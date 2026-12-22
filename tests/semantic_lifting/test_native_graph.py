from io import BytesIO
from zipfile import ZipFile

import pytest

from scripts.h4_transfer import descriptor, materialize
from semantic_lifting.reviewed import canonical, digest
from semantic_lifting.srd_program import Review


def fixture():
    buf = BytesIO()
    member = "rules_graph/srd-synthetic-gold.json"
    node = canonical(
        {
            "nodes": [{"id": "a"}, {"id": "b"}],
            "edges": [{"subject": "a", "predicate": "supported_by", "object": "e"}],
            "source": {},
            "evidence": {},
            "fixture": {"answer": "excluded"},
        }
    )
    with ZipFile(buf, "w") as z:
        z.writestr(member, node)
        z.writestr(
            "release-manifest.json",
            canonical(
                {
                    "git_commit": "parent",
                    "replay_revision": "test",
                    "sha256": {member: digest(node)},
                }
            ),
        )
        z.writestr("probe.py", "excluded")
    delta = {
        "ruleset": "test",
        "facts": {"b": {"level": 1}},
        "edges": [["b", "uses", "a"]],
    }
    patch = {
        "member": member,
        "sha256": digest(node),
        "review": {"disposition": "approved"},
        "revision": 3,
        "evidence": "e",
        "nodes": [{"id": "a", "kind": "event"}],
        "edges": [{"subject": "a", "predicate": "uses", "object": "b", "role": "test"}],
    }
    return buf.getvalue(), delta, patch


def test_native_materialization():
    data, meta = materialize(*fixture())
    assert meta == descriptor(data) and not meta["facts"] and not meta["edges"]
    assert b"excluded" not in data
    assert b'"role":"test"' in data and b'"level":1' in data
    assert materialize(*fixture())[0] == data


@pytest.mark.parametrize("key,value", [("sha256", "unknown"), ("evidence", "other")])
def test_require_pinned_source(key, value):
    data, delta, patch = fixture()
    patch[key] = value
    with pytest.raises(Review):
        materialize(data, delta, patch)


def test_no_overwrite():
    data, delta, patch = fixture()
    delta["facts"]["a"] = {"kind": "other"}
    with pytest.raises(Review, match="conflict"):
        materialize(data, delta, patch)
