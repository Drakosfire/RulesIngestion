"""Compile the allocation → life transition from supported SRD graph roles."""

from semantic_lifting.derive import Route
from semantic_lifting.reviewed import canonical, digest, require


def compile_life(g, meta, subscription, revision):
    r = Route(g, {})
    check = subscription["rule_id"]
    allocation = r.concept(check, "damage_policy")
    hp = r.concept(allocation, "allocation")
    buffer = r.concept(hp, "damage_allocation_context")
    drop = r.concept(hp, "living_drop")
    trigger = r.concept(drop, "turn_check")
    threshold = r.concept(trigger, "resolution")
    stable = r.concept(trigger, "stable_creature_does_not_roll")
    require(stable == r.concept(buffer, "damage_and_stability_context"), "stability")
    inert = r.concept(drop, "inert")
    condition = r.single(drop, "uses_concept", "context")
    for node in (
        check,
        allocation,
        hp,
        buffer,
        drop,
        trigger,
        threshold,
        stable,
        inert,
    ):
        r.node(node)
    for node in (
        inert,
        r.concept(drop, "combat"),
        r.concept(drop, "movement"),
        r.concept(drop, "awareness"),
    ):
        require(condition in r.links(node, "uses_concept"), "condition owner")
    require(
        r.field(drop, "grant_until") == "regain_hit_points"
        and r.field(inert, "inherited_lifetimes")
        == {"incapacitated": "source", "prone": "independent"}
        and r.field(inert, "mechanics.prone_persists") is True
        and r.field(inert, "mechanics.applies_conditions")
        == ["Incapacitated", "Prone"],
        "grant scope",
    )

    def mechanics(source, role):
        return r.field(r.concept(source, role), "mechanics")

    massive = mechanics(hp, "remainder")
    require(
        massive
        == {
            "trigger": "damage_drops_character_to_zero",
            "damage_basis": "remainder_after_drop",
            "inclusive": True,
            "threshold": "maximum_hp",
        },
        "drop semantics",
    )
    monster = mechanics(trigger, "gm_monster_exception")
    require(
        monster
        == {"dies_on_drop_to_zero": True, "exception": "gm_treats_as_character"},
        "scope",
    )
    when = r.field(trigger, "mechanics")
    require(
        when
        == {
            "event": "start_of_own_turn",
            "hp": 0,
            "requires_living": True,
            "skip_if_stable": True,
            "target_scope": "character_death_rules",
        },
        "turn",
    )
    require(
        mechanics(trigger, "character_death_save_scope")["trigger_hp"] == when["hp"],
        "scope",
    )
    require(
        r.field(r.concept(trigger, "dead_creature_excluded"), "requires_revival")
        is True,
        "death",
    )
    require(
        set(mechanics(threshold, "reset")["reset_on"])
        == {"regain_hit_points", "become_stable"},
        "reset",
    )
    require(
        mechanics(stable, "recovery") == {"cap": "maximum_hp", "excess": "lost"},
        "healing",
    )
    require(
        mechanics(buffer, "wake")["restores_consciousness_at_zero"] is False
        and mechanics(buffer, "healing")["counts_as_healing"] is False
        and set(mechanics(buffer, "replacement")["choices"]) == {"keep_old", "take_new"}
        and "finish_long_rest" in mechanics(buffer, "expiration")["end_events"],
        "temporary HP",
    )
    status = r.field(stable, "mechanics")
    require(
        status["hp"] == 0
        and status["remains_unconscious"] is True
        and status["stop_on_damage"] is True,
        "stable",
    )
    die, unit = status["untreated_recovery"].split("_")
    require(unit == "hours" and die.startswith("1d"), "recovery")
    at_zero = mechanics(buffer, "damage_at_zero_context")
    require(at_zero["lethal_threshold"] == "maximum_hit_points", "lethality")
    natural = r.concept(threshold, "natural_roll_overrides")
    aid = mechanics(stable, "first_aid")
    require(aid["target_hp"] == 0, "aid")
    movement = r.concept(drop, "movement")
    rules = {
        "turn": when["event"],
        "lethal_max": mechanics(hp, "maximum_loss")["maximum_hp_lethal_threshold"],
        "at_zero": at_zero,
        "saves": r.field(threshold, "mechanics"),
        "natural": r.field(natural, "mechanics"),
        "faces": r.field(natural, "faces"),
        "aid": aid,
        "hours_die": int(die[2:]),
        "recovery_hp": status["untreated_recovery_hp"],
        "condition": condition,
        "consequences": {
            **mechanics(drop, "combat"),
            "speed": r.field(movement, "speed"),
            "can_increase": r.field(movement, "can_increase"),
            "aware": r.field(r.concept(drop, "awareness"), "aware"),
            "drop_held": r.field(inert, "drop_held"),
            "lifetimes": r.field(inert, "inherited_lifetimes"),
        },
    }
    step = {
        "op": "life_after_allocation",
        "subscription": subscription["canonical_sha256"],
        "rules": rules,
    }
    units = {i: g.evidence[i] for ids in r.proof.values() for i in ids}
    body = {
        "schema_version": "rules_formal_artifact_v2",
        "rule_id": hp,
        "rule_version": str(meta["revision"]),
        "ruleset_id": meta["ruleset"],
        "decision": {
            "routes": [
                {"id": hp, "steps": [step], "proof": r.proof, "edges": sorted(r.edges)}
            ]
        },
        "evidence": {"graph": meta, "units": units},
        "compiler": {"id": "rulesingestion.life", "revision": revision},
        "review": meta["review"],
    }
    return dict(body, canonical_sha256=digest(canonical(body)))
