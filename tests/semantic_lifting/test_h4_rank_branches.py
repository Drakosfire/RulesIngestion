import json
from pathlib import Path
import pytest
from semantic_lifting.rank_branches import compile_branches
from semantic_lifting.srd_program import Slice
from semantic_lifting.reviewed import Review, canonical, digest


def example():
    nodes = {"root": {"rank_policy": {"branches": True}}}
    edges = []
    tracks = {}
    for job in ("pilot", "diver"):
        branch, rule, feat, table = (
            job + suffix for suffix in ("-echo", "-pick", "-gift", "-grid")
        )
        at = 2 if job == "pilot" else 1
        a, b = job + "/a", job + "/b"
        rows = [{"Class Features": None} for _ in range(3)]
        rows[at - 1]["Class Features"] = "Choose"
        rows[2]["Class Features"] = "Focus"
        tracks[job] = dict(rows=rows, table=table)
        nodes[branch] = dict(definition_witness=dict(family="subclass", title="Echo"))
        nodes[rule] = dict(
            type="Rule",
            class_level=at,
            mechanics=dict(
                choice_count=1,
                feature_level_source=job + "_level",
                grant_features_at_or_below_level=True,
            ),
        )
        nodes[feat] = dict(type="Rule")
        ix = dict(
            job=job,
            branch=branch,
            headings={
                a: dict(job=job, owner=job, title="Choose", rank=at),
                b: dict(job=job, owner=branch, title="Focus", rank=3),
            },
            entries=[
                dict(label="Choose", mode="first", rank=at, index=0, anchors=[a]),
                dict(label="Focus", mode="branch", rank=3, index=0, anchors=[b]),
            ],
        )
        nodes[table] = dict(feature_index=ix)
        edges.extend(
            [
                dict(
                    subject=job,
                    predicate="branch_choice",
                    object=branch,
                    rule=rule,
                    table=table,
                    witness=digest(canonical([job, branch, rule, nodes[rule], ix])),
                ),
                dict(subject=branch, predicate="subclass_of", object=job),
                dict(subject=branch, predicate="uses_concept", object=rule),
                dict(subject=rule, predicate="uses_concept", object=job),
                dict(
                    subject=rule,
                    predicate="feature_evidence_for",
                    object=job,
                    rank=at,
                    anchor=a,
                ),
                dict(
                    subject=feat,
                    predicate="feature_evidence_for",
                    object=branch,
                    rank=3,
                    anchor=b,
                ),
            ]
        )
    return Slice(nodes, edges, {}), tracks


def test_titles_are_not_identities():
    g, tracks = example()
    out = compile_branches(g, "root", tracks, g.nodes.__getitem__)
    assert {k: v["at"] for k, v in out.items()} == {"pilot": 2, "diver": 1}
    assert out["pilot"]["branches"] == {"pilot-echo": "Echo"}
    assert out["diver"]["definitions"]["diver/b"]["refs"] == ["diver-gift"]


@pytest.mark.parametrize(
    "problem",
    ["missing", "foreign", "repeat", "row", "bool", "owner", "early", "duplicate"],
)
def test_bad_claims(problem):
    g, tracks = example()
    edge = g.edges[0]
    table = g.nodes["pilot-grid"]["feature_index"]
    if problem == "missing":
        g.edges.pop()
    elif problem == "foreign":
        edge["object"] = "diver-echo"
    elif problem == "repeat":
        table["entries"][1]["mode"] = "repeat"
    elif problem == "row":
        tracks["pilot"]["rows"][1]["Class Features"] = None
    elif problem == "bool":
        table["entries"][0]["index"] = False
    elif problem == "owner":
        g.edges[5]["object"] = "pilot"
    elif problem == "early":
        table["headings"]["pilot/b"]["rank"] = 1
    else:
        g.edges.append(edge)
    edge["witness"] = digest(
        canonical(["pilot", "pilot-echo", "pilot-pick", g.nodes["pilot-pick"], table])
    )
    with pytest.raises(Review):
        compile_branches(g, "root", tracks, g.nodes.__getitem__)


def test_published_domain():
    folder = Path(
        "evals/semantic_lifting/srd_effects/composition/foundations/rank_branches"
    )
    summary = json.loads((folder / "summary.json").read_bytes())
    assert summary["stats"] == dict(
        controls=2,
        transfer=10,
        headings=232,
        anchors=413,
        occurrences=258,
        repeats=49,
        rules=12,
        selected=216,
        unresolved=216,
        pairs=25080,
        prior=1,
        invalid=6,
        physical=7,
        completed_roles=7,
        actions=174,
    )
    assert (
        summary["previous"]
        == json.loads((folder / "plan.json").read_bytes())["freeze"]["gold"]
    )
