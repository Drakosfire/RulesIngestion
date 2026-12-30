"""Supply reviewed table and column roles to the existing Gold relationships."""

from semantic_lifting.reviewed import require, canonical, digest
from semantic_lifting.srd_program import one


def attach(g, spec):
    root = one([k for k, n in g.nodes.items() if "rank_policy" in n], "root")
    classes = g.links(root, "rank_track")
    owners = {k for k in classes if k + spec["rule_suffix"] in g.nodes}
    require("selection" not in g.nodes[root]["rank_policy"], "existing policy")
    g.nodes[root]["rank_policy"]["selection"] = dict(
        scope=spec["scope"], higher=spec["higher"], count=len(owners)
    )
    for owner in sorted(owners):
        rule = owner + spec["rule_suffix"]
        track = one(g.links(owner, "uses_progression"), "progression")
        fields = g.nodes[track]["progression_witness"]["columns"]
        g.edges.append(
            dict(
                subject=owner,
                predicate="selection_limits",
                object=rule,
                prepared=spec["prepared"],
                rule_hash=digest(canonical(g.nodes[rule]["mechanics"])),
                legend=owner + spec["legend_suffix"],
                cantrips=spec["cantrips"] if spec["cantrips"] in fields else None,
            )
        )
    legends = {owner + spec["legend_suffix"]: owner for owner in owners}
    for table, n in sorted(g.nodes.items()):
        if n.get("columns", [])[:2] != spec["columns"]:
            continue
        bound = g.links(table, "class_list_for")
        linked = g.links(table, "uses_concept")
        for e in g.edges:
            if (
                e["object"] == table
                and e["predicate"] == "uses_concept"
                and e.get("role") == spec["continuation"]
            ):
                linked |= g.links(e["subject"], "uses_concept")
        owner = one(
            bound | {legends[k] for k in linked if k in legends}, "list ownership"
        )
        require(owner in owners, "non-caster")
        legend = owner + spec["legend_suffix"]
        if not bound:
            g.edges.append(
                dict(subject=table, predicate="class_list_for", object=owner)
            )
        tiers = {
            g.nodes[e["subject"]]["level"]
            for e in g.edges
            if e["object"] == table
            and e.get("role") in spec["listed"]
            and e["predicate"] == "uses_concept"
        }
        tier = one(tiers, "list tier")
        require(n.get("list_tier", tier) == tier, "tier drift")
        n["list_tier"] = tier
        n["selection_witness"] = dict(
            size=len(n["rows"]), legend=legend, rows_hash=digest(canonical(n["rows"]))
        )
