"""Lower witnessed score groups without deriving criteria from printed text."""

from semantic_lifting.reviewed import require
from semantic_lifting.srd_program import one


def compile_entry(graph, root, tracks, cite):
    edges = [e for e in graph.edges if e["predicate"].startswith("entry_")]
    bindings = {k for k, n in graph.nodes.items() if "entry_binding" in n}
    mode = graph.nodes[root]["rank_policy"].get("entry")
    if not edges and not bindings and "entry" not in graph.nodes[root]["rank_policy"]:
        return None
    require(mode == "all_held_and_new", "entry scope")

    def take(key, p, fields=()):
        hits = [e for e in edges if e["subject"] == key and e["predicate"] == p]
        require(
            len(hits) == 1
            and set(hits[0]) == {"subject", "predicate", "object", *fields},
            "missing or ambiguous " + p,
        )
        edges.remove(hits[0])
        return hits[0]

    k = take(root, "entry_policy")["object"]
    require(bindings == {k}, "policy identity")
    policy = cite(k)
    spec = policy["entry_binding"]
    data = policy["mechanics"]
    require(
        set(spec) == {"operators", "threshold", "scope", "table", "refs"}
        and spec["refs"] == sorted(graph.links(k, "supported_by"))
        and set(data) == {"scope", spec["threshold"]}
        and data["scope"] == spec["scope"] == "new_and_current_classes"
        and type(data[spec["threshold"]]) is int,
        "entry basis",
    )
    table = one(
        graph.links(k, "uses_concept", "primary_ability_reference"), "reference"
    )
    overview = cite(table)
    require(
        table == spec["table"]
        and len(overview["rows"])
        == len(overview["row_source_unit_ids"])
        == len(tracks),
        "overview width",
    )
    operators = spec["operators"]
    require(
        len(operators) == 2 and set(operators.values()) == {"all", "any"}, "operators"
    )
    seen = set()
    clauses = {}
    for track in sorted(tracks):
        source = take(track, "entry_source")["object"]
        relationship = take(source, "entry_requires", ("owner",))
        require(
            relationship["owner"] == track and relationship["object"] == k,
            "source",
        )
        cite(source)
        link = take(track, "entry_traits", ("row", "heading", "mode"))
        i = link["row"]
        require(type(i) is int and 0 <= i < len(tracks) and i not in seen, "row")
        seen.add(i)
        witness = graph.nodes[track]["definition_witness"]
        row = overview["rows"][i]
        require(
            len(row) == 4
            and row[0] == witness["title"]
            and overview["row_source_unit_ids"][i]
            in graph.links(table, "supported_by"),
            "overview binding",
        )
        owner = link["object"]
        traits = cite(owner)
        require(
            any(
                graph.evidence[r].get("pdf_page") == witness["page"]
                for r in graph.links(owner, "supported_by")
            ),
            "trait owner",
        )
        matches = [r for r in traits["rows"] if r and r[0] == link["heading"]]
        require(matches == [[link["heading"], row[2]]], "trait disagreement")
        group = [
            e
            for e in edges
            if e["subject"] == owner and e["predicate"] == "entry_score"
        ]
        require(group and link["mode"] in ("all", "any"), "score group")
        fields = {}
        for member in group:
            edges.remove(member)
            pos = member.get("position")
            require(
                set(member) == {"subject", "predicate", "object", "label", "position"}
                and type(pos) is int
                and 0 <= pos < len(group)
                and pos not in fields,
                "attribute index",
            )
            label = member["label"]
            field = member["object"]
            attr = cite(field)
            require(
                attr.get("type") == "Concept"
                and isinstance(label, str)
                and label
                and attr.get("ability_label") == label,
                "attribute witness",
            )
            fields[pos] = (field, label)
        ordered = [fields[j] for j in range(len(group))]
        op = one(
            (word for word, join in operators.items() if join == link["mode"]), "join"
        )
        require(
            len(set(fields.values())) == len(fields)
            and (" " + op + " ").join(label for _, label in ordered) == row[2]
            and (len(group) > 1 or link["mode"] == "all"),
            "score disagreement",
        )
        clauses[track] = {
            "mode": link["mode"],
            "fields": [field for field, _ in ordered],
        }
    require(not edges, "unused entry edges")
    return dict(scope=mode, minimum=data[spec["threshold"]], clauses=clauses)
