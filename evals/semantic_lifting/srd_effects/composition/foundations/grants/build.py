"""SRD first-level profile. Source predicates are host facts, never client claims."""

import sys
from pathlib import Path
import gate
from semantic_lifting import activation, communication
from semantic_lifting.damage import Damage
from semantic_lifting.gold_space import read_gold
from semantic_lifting.reviewed import canonical, require, Review
from semantic_lifting.funding import program

HERE = Path(__file__).resolve().parent
PARTY = HERE.parent / "party"
FULL = "full"


def extract(g):
    r = Damage(g, {})

    def capacity(table, col, feature):
        t = r.node(table)
        row = dict(zip(t["columns"], t["rows"][0], strict=True))
        require(
            row["Level"] == "1" and feature in row["Class Features"].split(", "),
            "level grant",
        )
        return int(row[col])

    line = "gnome_forest"
    job = "druid_druidic"
    spell = r.concept(job, "always_prepared_by_druidic_feature")
    require(
        spell
        == r.mechanics(job)["always_prepared"]
        == r.concept(line, "forest_gnome_spell_separate_trait_resource_context")
        and job
        in r.links("druid_progression", "uses_concept", "druid_level_1_feature"),
        "dual grant",
    )
    root = r.node(spell)
    require(
        root["range"] == "Self"
        and root["level"] == 1
        and root["components"] == "V, S"
        and root["duration"] == "10 minutes",
        "casting scope",
    )
    modes = activation.project(r, spell, {})
    require(
        set(modes) == {"action", "ritual"}
        and "spell_ritual_general" in r.links(spell, "uses_concept"),
        "casting modes",
    )
    rule = r.single(spell, "has_rule")
    m = dict(r.mechanics(rule))
    require(r.node(rule)["semantics"]["recipient"] == "caster", "recipient")
    rounds = 600 // r.mechanics("combat_round_duration")["approx_seconds"]
    channel = communication.lower(
        r, dict(duration=rounds), root, m, {k: rule for k in m}
    )
    require(channel and not m, "unsupported effect")
    slot = r.mechanics("druid_spell_slots")
    trait = r.mechanics(line)
    require(
        trait["slot_cast_allowed"] is True
        and trait["free_uses_source"] == "proficiency_bonus"
        and r.concept(line, "owned_slot_route_obeys_spell_slot_limit")
        == "spell_one_slot_per_turn",
        "slot grant",
    )
    price = r.mechanics(r.concept(line, "forest_gnome_eligible_slot_route"))
    require(price["requires_slot_at_least_spell_level"] is True, "slot floor")
    accounts = {
        "slot:1": dict(
            label="Level 1 slot",
            capacity=capacity(slot["table"], "Spell Slots Level 1", "Druidic"),
            recover={slot["reset_event"]: FULL},
        ),
        line: dict(
            label="Lineage",
            capacity=r.mechanics("proficiency_table")["bands"][0]["bonus"],
            recover={trait["refresh"]: FULL},
        ),
    }

    def cast(op, pool, units, turns=0):
        return dict(
            action=spell,
            label=root["name"],
            operation=op,
            pool=pool,
            units=units,
            turns=turns,
            effect=dict(
                kind="communication",
                rounds=rounds,
                components=root["components"],
                **channel,
            ),
        )

    normal = cast("paid", "slot:1", price["slots_spent_on_cast"])
    ritual = cast(modes["ritual"]["action"], None, 0, modes["ritual"]["turns"])
    grants = {
        job: [normal, ritual],
        line: [normal, ritual, cast(modes["action"]["action"], line, 1)],
    }
    predicates = {
        job: dict(job="Druid", level=1),
        line: dict(origin="Forest Gnome", level=1),
    }
    for key, label, role, owner in [
        (
            "fighter_second_wind",
            "Second Wind",
            "shared_second_wind_resource",
            "Fighter",
        ),
        ("rage_entry", "Rage", "resource_limit_context", "Barbarian"),
    ]:
        terms = r.mechanics(key)
        pool = r.concept(key, role)
        stock = r.mechanics(pool)
        require(
            terms["action"] == "Bonus Action"
            and "bonus_action_grant" in r.links(key, "uses_concept"),
            "operation",
        )
        if "healing_addends" in terms:
            require(
                terms["resource"] == pool
                and terms["healing_addends"] == ["d10", "fighter_level"]
                and "healing_cap" in r.links(key, "uses_concept"),
                "heal",
            )
            effect = dict(
                kind="heal", sides=int(terms["healing_addends"][0][1:]), add=1
            )
            col = stock["column"]
            recover = {
                stock["short_rest"]: stock["short_rest_recovery"],
                stock["long_rest"]: FULL,
            }
            units = terms["cost"]
        else:
            require(
                stock["long_rest_restores"] == "all_expended"
                and terms["forbidden_armor"] == "Heavy",
                "activation only",
            )
            effect = dict(kind="manual", forbid=terms["forbidden_armor"])
            col = stock["count_basis"]
            recover = dict(
                finish_short_rest=stock["short_rest_restores"], finish_long_rest=FULL
            )
            units = terms["uses_spent"]
        accounts[pool] = dict(
            label=label, capacity=capacity(stock["table"], col, label), recover=recover
        )
        grants[key] = [
            dict(
                action=key,
                label=label,
                operation="bonus",
                pool=pool,
                units=units,
                turns=0,
                effect=effect,
            )
        ]
        predicates[key] = dict(job=owner, level=1)
    predicates[job]["accounts"] = ["slot:1"]
    predicates[line]["accounts"] = [line]
    for source in set(grants) - {job, line}:
        predicates[source]["accounts"] = [grants[source][0]["pool"]]
    proof = dict(nodes=r.proof, edges=sorted(r.edges), predicates=predicates)
    return dict(predicates=predicates, **program(accounts, grants, proof))


def crew():
    accounts = dict(crew=dict(label="Crew", capacity=3, recover=dict(scene=1)))
    grants = {
        role: [
            dict(
                action="hoist",
                label="Hoist",
                operation="work",
                pool="crew",
                units=n,
                turns=0,
                effect=dict(kind="manual"),
            )
        ]
        for role, n in [("deck", 2), ("mate", 1)]
    }
    return program(accounts, grants, dict(profile="crew"))


def run(gold, menu, out, baseline=None):
    def construct():
        g, _ = read_gold(gold.read_bytes(), gate.digest(gold))
        artifact = extract(g)
        f = artifact["program"]["ports"]["funding"]
        assert sorted(len(c["sources"]) for c in f["choices"].values()) == [
            1,
            1,
            1,
            2,
            2,
        ]
        for role in [
            "shared_second_wind_resource",
            "forest_gnome_eligible_slot_route",
            "always_prepared_by_druidic_feature",
            "resource_limit_context",
            "beast_communication_skill_options",
        ]:
            edges = g.edges
            g.edges = [e for e in edges if e.get("role") != role]
            try:
                extract(g)
            except Review:
                pass
            else:
                raise AssertionError(role)
            finally:
                g.edges = edges
        out.mkdir(exist_ok=True)
        (out / "funding.json").write_bytes(canonical(artifact))
        (out / "crew.json").write_bytes(canonical(crew()))
        return dict(
            sources=len(artifact["predicates"]),
            alternatives=len(f["choices"]),
            accounts=len(f["accounts"]),
            recoveries=sum(len(a["recover"]) for a in f["accounts"].values()),
            controls=2,
            transfer=2,
        )

    frozen = dict(
        gold=gate.digest(gold),
        menu=gate.digest(menu),
        catalog=gate.digest(baseline or HERE.parents[2] / "catalog.csv"),
        choices=gate.digest(PARTY / "builds.py"),
    )
    with gate.experiment(
        "h4-grant-recovery",
        HERE / "plan.json",
        PARTY / "expected.sha256",
        dict(grants="executable"),
        frozen,
        construct=construct,
    ) as receipt:
        print(receipt.stem, gate.load(receipt)["measurements"])


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
