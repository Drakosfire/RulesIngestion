"""Attach missing facts to their cited owners, keeping the native claims intact."""

from semantic_lifting.reviewed import require


def bind(g, key, facts, phase):
    rules = g.links(key, "has_rule")
    for o in sorted(rules):
        node = g.nodes[o]
        patch = facts.get(o, {})
        if phase == "convergence":
            require(
                all(node.get("mechanics", {}).get(k) == v for k, v in patch.items()),
                "previous facts",
            )
            patch = {}

        if patch:
            require(
                g.links(o, "supported_by") & g.evidence.keys(), "missing local evidence"
            )
            m = node.setdefault("mechanics", {})
            require(not patch.keys() & m.keys(), "overwriting a native claim")
            m.update(patch)
        meta = node.setdefault("semantics", {})
        meta.update(
            domain="interaction",
            linked_fields=sorted(node.get("mechanics", {})),
            owner_count=len(rules),
            reviewed_role="appearance"
            if phase in {"illusions", "convergence"}
            else phase,
            disclose=phase in {"detection", "convergence"},
        )


def bind_header(g, units, directory, manifest):
    """Reattach original evidence only when both physical locators agree."""
    from semantic_lifting.physical_bindings import verify_units
    from semantic_lifting.reviewed import digest
    import json

    found = None
    pair = manifest["bindings"]
    require(
        len(pair) == 2 and pair[0]["page"] + 1 == pair[1]["page"], "nonadjacent pages"
    )
    for index, record in enumerate(pair):
        stem = f"SRD_CC_v5.2.1_p{record['page'] - 1}"
        folder = directory / stem
        require(
            digest((folder / (stem + ".png")).read_bytes()) == record["image"], "render"
        )
        data = (folder / "stageB.evidence_units.json").read_bytes()
        verified = verify_units(record, data)
        picked = [x for x in json.loads(data)["units"] if x["unit_id"] in verified]
        text = " ".join(
            [picked[0]["text"].replace(" — ", " ", 1), *(x["text"] for x in picked[1:])]
        )
        normalized = " ".join(text.replace("'", "’").split())
        require(digest(normalized.encode()) == record["locator"], "page anchor")
        locator = f"pdf:{manifest['edition']}:{record['page']}:{record['locator']}"
        refs = [
            e
            for e in g.edges
            if e["object"] == locator and e["predicate"] == "supported_by"
        ]
        require(len(refs) == 1, "ambiguous page")
        owner = refs[0]["subject"]
        require(found in (None, owner), "inconsistent subject")
        found = owner
        node = g.nodes[owner]
        ordered = json.loads(data)["units"]
        if index == 0:
            require(
                picked == ordered[-len(picked) :]
                and all(
                    any(
                        x.replace("'", "’") == node["name"]
                        for x in row["structural_path"]
                    )
                    for row in picked
                ),
                "wrong header owner or page ending",
            )
            require(
                normalized.endswith(
                    "Casting Time: " + node["casting_time"] + " Range: " + node["range"]
                ),
                "cast header",
            )
        else:
            require(
                picked == ordered[:1] and not picked[0]["structural_path"],
                "not continuation",
            )
            require(
                normalized
                == "Components: "
                + node["components"]
                + " Duration: "
                + node["duration"],
                "continuation",
            )
        for row in picked:
            uid = row["unit_id"]
            require(
                g.evidence.setdefault(uid, verified[uid]) == verified[uid]
                and units.setdefault(uid, row["text"]) == row["text"],
                "changed evidence",
            )
            g.edges.append(dict(refs[0], object=uid))
        # A PDF anchor locates a claim. Only the verified units are readable support.
        refs[0]["predicate"] = "located_by"
    return found
