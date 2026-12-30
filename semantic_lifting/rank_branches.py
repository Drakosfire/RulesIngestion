"""Lower witnessed advancement occurrences. Never grant every clause of a heading."""

from collections import defaultdict
from .reviewed import canonical, digest, require


def compile_branches(g, root, tracks, cite):
    policy = g.nodes[root]["rank_policy"]
    edges = [e for e in g.edges if e["predicate"] == "branch_choice"]
    if "branches" not in policy:
        require(not edges, "undeclared choices")
        return None
    require(
        policy["branches"] is True
        and len(edges) == len(tracks)
        and {e["subject"] for e in edges} == tracks.keys()
        and len({e["object"] for e in edges}) == len(tracks),
        "incomplete branches",
    )
    support = defaultdict(dict)
    seen = set()
    for e in g.edges:
        if e["predicate"] != "feature_evidence_for":
            continue
        key = e["subject"]
        require(
            key not in seen and cite(key)["type"] == "Rule" and type(e["rank"]) is int,
            "feature witness",
        )
        seen.add(key)
        support[e["anchor"]][key] = (e["object"], e["rank"])
    out = {}
    for e in edges:
        require(
            set(e) == {"predicate", "subject", "object", "rule", "table", "witness"},
            "choice fields",
        )
        job, branch, rule, table = (
            e[k] for k in ("subject", "object", "rule", "table")
        )
        track = tracks[job]
        require(
            track["table"] == table
            and g.links(branch, "subclass_of") == {job}
            and rule in g.links(branch, "uses_concept")
            and job in g.links(rule, "uses_concept"),
            "choice ownership",
        )
        ix = cite(table)["feature_index"]
        label = cite(branch)["definition_witness"]
        detail = cite(rule)
        at = detail.get("class_level")
        require(
            ix["job"] == job
            and ix["branch"] == branch
            and label["family"] == "subclass"
            and isinstance(label["title"], str)
            and label["title"].strip()
            and digest(canonical([job, branch, rule, detail, ix])) == e["witness"],
            "branch witness",
        )
        require(
            type(at) is int
            and 1 <= at <= len(track["rows"])
            and canonical(detail.get("mechanics"))
            == canonical(
                dict(
                    choice_count=1,
                    feature_level_source=job + "_level",
                    grant_features_at_or_below_level=True,
                )
            ),
            "branch timing",
        )
        definitions = {}
        for pos, head in sorted(ix["headings"].items()):
            owner, rank = head["owner"], head["rank"]
            claims = support.pop(pos, {})
            require(
                isinstance(head["title"], str)
                and head["title"].strip()
                and head["job"] == job
                and owner in (branch, job)
                and type(rank) is int
                and 1 <= rank <= len(track["rows"])
                and (owner == job or rank >= at)
                and claims
                and set(claims.values()) == {(owner, rank)},
                "feature ownership",
            )
            definitions[pos] = dict(
                owner=owner, rank=rank, title=head["title"], refs=sorted(claims)
            )
        require(
            sum(
                rule in h["refs"] and h["owner"] == job and h["rank"] == at
                for h in definitions.values()
            )
            == 1,
            "missing choice rule",
        )
        require(any(d["owner"] == branch for d in definitions.values()), "empty branch")
        places = [
            (n, i, label)
            for n, row in enumerate(track["rows"], 1)
            for i, label in enumerate((row["Class Features"] or "").split(", "))
            if label
        ]
        entries = ix["entries"]
        require(
            all(type(x["rank"]) is int and type(x["index"]) is int for x in entries)
            and [(x["rank"], x["index"], x["label"]) for x in entries] == places,
            "occurrence order",
        )
        used = set()
        for x in entries:
            ids = x["anchors"]
            require(
                ids and len(ids) == len(set(ids)) and set(ids) <= definitions.keys(),
                "occurrence links",
            )
            ordinary = [a for a in ids if definitions[a]["owner"] == job]
            mode = (
                "branch"
                if not ordinary
                else "repeat"
                if ordinary[0] in used
                else "first"
            )
            require(x["mode"] == mode and len(ordinary) <= 1, "occurrence role")
            for a in ids:
                h = definitions[a]
                require(
                    (x["rank"] > h["rank"] and a in used and h["owner"] == job)
                    if mode == "repeat"
                    else (a not in used and x["rank"] == h["rank"]),
                    "occurrence rank",
                )
            used.update(ids)
        require(used == definitions.keys(), "unreachable feature")
        out[job] = dict(
            at=at,
            choice=rule,
            branches={branch: label["title"]},
            definitions=definitions,
            entries=entries,
        )
    require(not support, "unowned evidence")
    return out
