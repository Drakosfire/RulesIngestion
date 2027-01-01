"""Reviewed Gold vocabulary. Only the offline overlay reads printed qualifiers."""

from collections import defaultdict
from semantic_lifting.rank_collections import proof
from semantic_lifting.reviewed import canonical, digest, require

ORIGINS = ("trait", "feature")
MEMBERSHIP = "magic_attunement_prerequisites"
TAG = "monster_class_tag_attunement"
TAG_UNIT = "3409de241e803a9f0de914ff7660c475acfd668d11be46f13d955eebf087e3c5"


def recover_tag(g, units, book):
    # As in fixed grants, prove both page locators before admitting a joined unit.
    text = units[TAG_UNIT].replace("'", "’").replace('"Equipment."', "“Equipment.”")
    split = text.index("a class tag")
    expected = {
        f"pdf:{book}:{p}:{digest(part.strip().encode())}"
        for p, part in [(255, text[:split]), (256, text[split:])]
    }
    refs = [
        e for e in g.edges if e["subject"] == TAG and e["predicate"] == "supported_by"
    ]
    require(
        len(refs) == 2
        and g.links(TAG, "supported_by") == expected
        and TAG_UNIT in g.evidence,
        "tag witness",
    )
    for edge in refs:
        edge["predicate"] = "located_by"
    g.edges.append(dict(subject=TAG, predicate="supported_by", object=TAG_UNIT))


def settle(g, units, edges):
    require(
        g.nodes[TAG]["mechanics"]
        == dict(class_tags_count=True, scope="attunement_only")
        and canonical(g.nodes[MEMBERSHIP]["minimum_trait_or_feature_spells"]) == b"1",
        "membership basis",
    )
    index = defaultdict(list)
    for k, node in g.nodes.items():
        if w := node.get("definition_witness"):
            index[w["family"], w["title"]].append(k)

    def lookup(family, title):
        matches = index[family, title]
        require(len(matches) == 1, "ambiguous or missing prerequisite")
        return matches[0]

    additions = []
    for e in edges:
        k, root = e["subject"], e["object"]
        w = g.nodes[k]["definition_witness"]
        require(
            w["family"] == "magic item"
            and w["page"] == g.evidence[e["evidence"]]["pdf_page"],
            "wrong header",
        )
        facts = []

        def add(rule, field, value, family=None):
            facts.append(
                dict(
                    subject=k,
                    predicate="recipient_fact",
                    object=value if family else rule,
                    field=field,
                    rule=rule,
                    value=value,
                    family=family,
                )
            )

        clause = e["qualifier"]
        if clause == "a Spellcaster":
            for origin in ORIGINS:
                add(MEMBERSHIP, "spell_source", origin)
        elif " or a Creature Attuned to a " in clause:
            left, right = clause.split(" or a Creature Attuned to a ")
            for field, kind, label in (
                ("species", "species", left.removeprefix("a ")),
                ("active_bond", "magic item", right),
            ):
                other = lookup(kind, label)
                require(
                    other != k and other in g.links(k, "uses_concept"),
                    "unrelated prerequisite",
                )
                add(root, field, other, kind)
        elif clause:
            require(clause.startswith("a "), "article")
            for label in (
                clause[2:].replace(", or ", ", ").replace(" or ", ", ").split(", ")
            ):
                other = lookup("class", label)
                add(MEMBERSHIP, "membership", other, "class")
                add(TAG, "scoped_tag", other, "class")
        dependencies = {root} | {f[k] for f in facts for k in ("rule", "object")}
        additions.extend(facts)
        additions.append(
            dict(
                subject=k,
                predicate="recipient_requirement",
                object=root,
                witness=digest(canonical(e)),
                owner=digest(canonical(w)),
                basis=proof(g, dependencies),
                source_hash=digest(units[e["evidence"]].encode()),
                alternatives=digest(canonical(sorted(facts, key=canonical))),
            )
        )
    g.edges.extend(additions)
    return additions
