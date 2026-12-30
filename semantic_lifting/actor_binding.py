"""Project evidence-backed class membership and mastery into installed programs."""

from collections import defaultdict
from semantic_lifting.first_level import Space, norm, mastery_domain
from semantic_lifting.reviewed import canonical, digest, require
from mechanical_definitions.class_grants import permissions


def relationships(g):
    """Normalize the reviewed SRD list roles. Never infer preparation from a list."""
    space = Space(g.nodes)
    spells = {
        norm(n["name"]): k
        for k, n in g.nodes.items()
        if n.get("kind") == "Spell" and n.get("level") in (0, 1)
    }
    edges = set()

    def link(s, p, o):
        require(s in g.nodes and o in g.nodes, (s, p, o))
        edges.add((s, p, o))

    for (job, tier), pool in space.spells.items():
        cls = job.lower()
        provider = "wizard_ability" if cls == "wizard" else cls + "_spell_ability"
        source = g.nodes[provider]
        values = g.links(provider, "uses_concept") & {
            "charisma",
            "intelligence",
            "wisdom",
        }
        if not values:
            stat = source.get("ability") or source["mechanics"]["ability"]
            values = {
                a
                for a in ("intelligence", "wisdom", "charisma")
                if a.startswith(stat.lower())
            }
        require(len(values) == 1, provider)
        ability = values.pop()
        table = cls + "_progression"
        link(cls, "uses_progression", table)
        link(cls, "casting_ability_rule", provider)
        link(provider, "casting_ability", ability)
        link(provider, "uses_concept", ability)
        for name, (table, _) in pool.items():
            key = spells[name]
            n = g.nodes[key]
            require(n["level"] == tier and cls in n["classes"], (key, table))
            link(table, "class_list_for", cls)
            link(key, "candidate_from", table)
            link(key, "uses_concept", cls)
    for job in space.jobs:
        cls = job.lower()
        table = cls + "_progression"
        first = dict(
            zip(g.nodes[table]["columns"], g.nodes[table]["rows"][0], strict=True)
        )
        if "Weapon Mastery" not in first["Class Features"]:
            continue
        source = ("barb" if job == "Barbarian" else cls) + "_weapon_mastery"
        link(cls, "grants_selection", source)
        link(source, "uses_progression", table)
        for k in mastery_domain(job, space.weapons):
            link(source, "may_master", k)
    return sorted(edges)


# Reviewed text witnesses for the two legacy PDF-only references, pages 58-59.
LOCATORS = {
    "49f28d6d994dbccb76a29c14b8c2d956b409ac8cc5a06586ec4d2d2e9961ae1f": "df86486f473c4a6217c5ed8bdae087ce5446a175663791e05eb3b41f4d65cdfe",
    "f413dd01be4fb169e7cb614f30f5f84f8ac1d95f97a88c0e70cc3a171d908e11": "97a91cc454fc6563ddb80bead7932927c628dcfd80b3dd918e72b006898ce642",
}


def extend(g):
    for edge in list(g.edges):
        if edge["predicate"] != "supported_by":
            continue
        locator = edge["object"]
        ref = LOCATORS.get(locator.split(":")[-1])
        if ref:
            require(
                g.evidence[ref]["pdf_page"] == int(locator.split(":")[2]), "page drift"
            )
            edge["predicate"] = "located_by"
            g.edges.append(dict(edge, predicate="supported_by", object=ref))
    for s, p, o in relationships(g):
        # The class and ability may be identity-only concepts. The typed
        # provider is the witness for the class/ability link.
        if p in ("casting_ability_rule", "casting_ability"):
            subject, provider = (s, o) if p == "casting_ability_rule" else (o, s)
            if not g.links(subject, "supported_by"):
                for ref in sorted(g.links(provider, "supported_by")):
                    g.edges.append(
                        dict(
                            subject=subject,
                            predicate="supported_by",
                            object=ref,
                            role="casting_identity",
                        )
                    )
        if o not in g.links(s, p):
            g.edges.append(dict(subject=s, predicate=p, object=o))
        if p == "candidate_from":
            if o not in g.links(
                s, "uses_concept", "spell_list_membership_preparation_not_asserted"
            ):
                g.edges.append(
                    dict(
                        subject=s,
                        predicate="uses_concept",
                        object=o,
                        role="spell_list_membership_preparation_not_asserted",
                    )
                )
            g.nodes[o]["list_tier"] = g.nodes[s]["level"]


def compile_bindings(g, bundles):
    tables = defaultdict(set)
    for e in g.edges:
        tables[e["subject"], e["predicate"]].add(e["object"])
    proof = {}
    for s, p, o in relationships(g):
        require(o in tables[s, p], (s, p, o))
        for v in (s, o):
            refs = tables[v, "supported_by"]
            require(refs and refs <= g.evidence.keys(), v)
            proof[v] = sorted(refs)
    admitted = bundles["permissions"]["actions"]
    additions = {}
    for family in ("catalog", "saves", "roll_grants"):
        doc = bundles[family]
        for section in ("rows", "recovery", "temporary", "timed"):
            for row in doc.get(section, []):
                k = row["action"]
                if not tables[k, "candidate_from"]:
                    continue
                require(k not in additions, k)
                existing = row["grants"] + admitted.get(k, [])
                generated = permissions(
                    g, dict(row, grants=[p for p in existing if "caster" in p])
                )
                additions[k] = []
                for a in generated:
                    (table,) = tables[a["caster"], "uses_progression"]
                    t = g.nodes[table]
                    first = dict(zip(t["columns"], t["rows"][0], strict=True))
                    pact = "Slot Level" in first
                    cap = first["Spell Slots" if pact else "Spell Slots Level 1"]
                    require(not pact or first["Slot Level"] == "1", table)
                    additions[k].append(
                        dict(
                            a,
                            rank=1,
                            progression_table=table,
                            proficiency=int(first["Proficiency Bonus"]),
                            capacities={"1": int(cap)},
                            pact=pact,
                        )
                    )
    gear = bundles["items"]
    kinds = {}
    for definition, b in gear["bindings"].items():
        if "weapon" not in b:
            continue
        w = gear["programs"][b["program"]]["ports"]["offer"]["weapons"][b["weapon"]]
        kinds[b["weapon"]] = dict(
            key=definition, property=w["mastery"], light="Light" in w["traits"]
        )
    require(len(kinds) == 38, "weapon definitions")
    selection = {}
    for (cls, p), sources in list(tables.items()):
        if p != "grants_selection":
            continue
        (source,) = sources
        (table,) = tables[source, "uses_progression"]
        t = g.nodes[table]
        first = dict(zip(t["columns"], t["rows"][0], strict=True))
        m = g.nodes[source].get("mechanics", {})
        cap = (
            first.get("Weapon Mastery")
            or m.get("kind_count")
            or m.get("weapon_kinds")
            or m["weapon_kind_count"]
        )
        allowed = {}
        for weapon in sorted(tables[source, "may_master"]):
            v = g.nodes[weapon]
            item = kinds[v["name"]]
            effect = g.concept(weapon, "listed_mastery_requires_unlock")
            require(
                item["property"] == v["mastery"]
                and effect == "mastery_" + v["mastery"].lower(),
                weapon,
            )
            require(
                tables[effect, "supported_by"]
                and tables[effect, "supported_by"] <= g.evidence.keys(),
                effect,
            )
            proof[effect] = sorted(tables[effect, "supported_by"])
            allowed[item["key"]] = dict(
                name=v["name"], effect=effect, property=v["mastery"]
            )
        selection[cls] = dict(
            source=source,
            limit=int(cap),
            allowed=allowed,
            rank=1,
            proficiency=int(first["Proficiency Bonus"]),
        )
    return dict(
        classes=additions, selection=selection, evidence=digest(canonical(proof))
    )
