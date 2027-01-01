"""Lower existing source ownership and formula roles to one ranked projection."""

from .common_program import SCHEMA
from .progression import compile_ranks
from .rank_collections import proof
from .rank_skills import sole
from .reviewed import canonical, digest, require


def derive(g, ranks, tracks=None):
    """Follow typed roles. The initial-rank example is outside this scope."""
    keys = set()

    def edge(subject, predicate, role=None):
        rows = [
            e
            for e in g.edges
            if (subject is None or e["subject"] == subject)
            and e["predicate"] == predicate
            and (role is None or e.get("role") == role)
        ]
        row = sole(rows, (predicate, role))
        keys.update((row["subject"], row["object"]))
        return row

    def bind(subject, role):
        return edge(subject, "uses_concept", role)["object"]

    # The action rule and the character creation rule corroborate the same sum.
    roll = edge(None, "uses_concept", "spell_bonus")
    attack = roll["object"]
    sheet = bind(roll["subject"], "sheet_bonus")
    policy = bind(sheet, "ability_source_context")
    require(g.nodes[policy].get("subject") == "grant_instance", "grant policy")
    dc = bind(policy, "context")
    require(
        bind(dc, "ability_source_context") == policy
        and edge(dc, "ability_policy")["object"] == policy,
        "independent difficulty owner",
    )
    source = sole(
        [
            e["subject"]
            for e in g.edges
            if e["predicate"] == "uses_concept"
            and e["object"] == policy
            and e.get("role") == "context"
            and g.nodes[e["subject"]].get("mechanics", {}).get("ability_basis")
            == "source_class"
        ],
        "source association",
    )
    keys.add(source)

    basis = edge(None, "rank_basis", "bonus")
    total = basis["object"]
    root = basis["subject"]
    require(
        all(
            bind(k, "proficiency_based_on_total_character_level") == total
            for k in (attack, dc)
        )
        and g.nodes[total]["mechanics"]
        == dict(level_basis="total_character_level", table=root),
        "aggregate basis",
    )
    modifier = edge(dc, "spellcasting_ability_modifier")["object"]
    require(edge(root, "growth_basis", "modifier")["object"] == modifier, "score basis")
    terms = ["spellcasting_ability_modifier", "proficiency_bonus"]
    require(g.nodes[attack].get("mechanics") == dict(adds=terms), "attack operands")
    bases = {}
    for output, rule in (("attack", sheet), ("difficulty", dc)):
        m = g.nodes[rule].get("mechanics", {})
        require(
            set(m) == {"adds", "base"}
            and m["adds"] == terms
            and type(m["base"]) is int,
            "unsupported operands",
        )
        bases[output] = m["base"]

    domain = set(ranks["selection"]["sources"])
    require(
        {e["subject"] for e in g.edges if e["predicate"] == "casting_ability_rule"}
        == domain,
        "unaccounted source",
    )
    owners = domain if tracks is None else tracks
    require(owners and owners <= domain, "unknown owner")
    axes = set(ranks["training"]["axes"])
    inputs = {}
    for owner in sorted(owners):
        provider = edge(owner, "casting_ability_rule")["object"]
        axis = edge(provider, "casting_ability")["object"]
        earned = edge(provider, "feature_evidence_for")
        table = edge(owner, "uses_progression")["object"]
        track = ranks["tracks"][owner]
        require(
            table == track["table"]
            and axis in axes
            and g.links(provider, "uses_concept") & axes == {axis}
            and earned["object"] == owner
            and type(earned["rank"]) is int
            and earned["rank"] == 1,
            "source axis",
        )
        spec = g.nodes[provider]
        m = spec.get("mechanics", {})
        require(
            m.get("ability", axis.title()) == axis.title()
            and m.get("spell_class", owner) == owner
            and m.get("scope", owner + "_spells") == owner + "_spells"
            and spec.get("ability", axis[:3].upper()) == axis[:3].upper(),
            "source declaration",
        )
        inputs[owner] = axis
    return dict(inputs=inputs, bases=bases), keys


def compile_casting(g):
    prior = compile_ranks(g)
    port, keys = derive(g, prior["ports"]["progression"])
    port["progression"] = digest(canonical(prior))
    return dict(
        schema=SCHEMA,
        held=[],
        proof=digest(canonical([proof(g, keys), port])),
        ports=dict(ranked_offsets=port),
    )
