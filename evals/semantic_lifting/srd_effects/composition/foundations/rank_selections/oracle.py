"""Compare the exact lowered artifact to a separate read of the printed tables."""

from collections import Counter
from hashlib import sha256

from semantic_lifting.reviewed import canonical, require
from .source import read


def compare(g, port, pdf, ids):
    heads, rows, classes = read(pdf)
    titles = {g.nodes[k]["name"]: k for k in ids}
    require(
        len(titles) == len(ids) == 339 and set(titles) == set(heads), "catalog mismatch"
    )
    for title, key in titles.items():
        n = g.nodes[key]
        require(
            (
                n["level"],
                n["school"],
                sorted(n["classes"]),
                n["definition_witness"]["page"],
            )
            == heads[title],
            "printed identity",
        )
    raw = {}
    for table, n in g.nodes.items():
        if "selection_witness" not in n:
            continue
        (owner,) = g.links(table, "class_list_for")
        pages = {g.evidence[i]["pdf_page"] for i in g.links(table, "supported_by")}
        for title, school, _ in n["rows"]:
            k = owner, title.replace("'", "’")
            require(k not in raw and k in rows and rows[k][2] in pages, "list locator")
            raw[k] = (n["list_tier"], school, rows[k][2])
    require(raw == rows, "physical row drift")

    counts = Counter(membership=len(rows), headers=len(heads))
    sources = port["selection"]["sources"]
    require(
        port["selection"]["labels"] == {v: k for k, v in titles.items()},
        "display identity",
    )
    controls = ["sorcerer", "wizard"]
    expected = {c for _, _, group, _ in heads.values() for c in group}
    require(set(sources) == expected, "caster drift")
    trace = sha256()
    for owner in controls + sorted(expected - set(controls)):
        profile = sources[owner]
        options = {}
        holds = {}
        for title, (tier, school, group, _) in heads.items():
            if owner not in group:
                continue
            key = titles[title]
            if (owner, title) not in rows:
                holds[key] = "missing_row"
            elif rows[owner, title][:2] != (tier, school):
                holds[key] = "conflicting_classification"
            else:
                options[key] = tier
        require(
            options == profile["options"] and holds == profile["holds"], "option drift"
        )
        require(
            profile["requires_collection"] == (owner == "wizard"), "collection gate"
        )
        counts["transfer" if owner not in controls else "controls"] += 1
        counts["book"] += int(profile["requires_collection"])
        counts["held_pairs"] += len(holds)
        counts["agreed"] += len(options)
        src = classes[owner]
        for rank, values in enumerate(src["rows"], 1):
            fields = dict(zip(src["columns"], values, strict=True))
            limit = int(fields["Prepared Spells"])
            free = int(fields.get("Cantrips", "0"))
            max_tier = (
                int(fields["Slot Level"])
                if "Slot Level" in fields
                else sum(
                    v != "—"
                    for k, v in fields.items()
                    if k.startswith("Spell Slots Level ")
                )
            )
            row = port["tracks"][owner]["rows"][rank - 1]
            pools = port["pools"]
            if owner in pools["independent"]:
                tier = int(row[pools["independent"][owner]["tier"]])
            else:
                tier = max(
                    i
                    for i, k in enumerate(pools["sources"][owner]["fields"], 1)
                    if row[k]
                )
            require(
                (
                    tier,
                    int(row[profile["prepared"]]),
                    int(row.get(profile["cantrips"], 0)),
                )
                == (max_tier, limit, free),
                "rank limit",
            )
            counts["limits"] += 1
            for key in sorted(ids):
                status = holds.get(key, "outside")
                if key in options:
                    t = options[key]
                    status = (
                        "higher"
                        if t > tier
                        else "collection"
                        if t and profile["requires_collection"]
                        else "cantrip"
                        if not t
                        else "ordinary"
                    )
                counts["tiers"] += 1
                counts[status] += 1
                trace.update(
                    canonical([owner, rank, key, free, limit, max_tier, status])
                )
    # The multiclass example has a tier-three payment schedule.
    # Neither contributing class can select a tier-three spell at those ranks.
    for owner, rank, ceiling in (("ranger", 4, 1), ("sorcerer", 3, 2)):
        row = port["tracks"][owner]["rows"][rank - 1]
        require(
            sum(bool(row[k]) for k in port["pools"]["sources"][owner]["fields"])
            == ceiling
            and any(v == 3 for v in sources[owner]["options"].values()),
            "mixed scope",
        )
        counts["scope"] += 1
    return dict(counts), trace.hexdigest()
