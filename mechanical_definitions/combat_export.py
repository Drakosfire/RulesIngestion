"""Release the reviewed graph as a whole alongside unchanged H4 dependencies."""

import json
import os
import sys
from pathlib import Path

from mechanical_definitions.spell_index import pinned, sha256
from scripts import spell_projection as portfolio
from scripts.lifecycle_build import revision
from scripts.poison_projection import successor
from scripts.projection_probe import indexed
from semantic_lifting.action_factory import compile_factory
from semantic_lifting.attacks import compile_attacks
from semantic_lifting.damage import compile_damage
from semantic_lifting.multitarget import compile_batch
from semantic_lifting.physical_bindings import bind
from semantic_lifting.restoration import extend
from semantic_lifting.reviewed import canonical, digest, require
from semantic_lifting.save_condition import extend as add_conditions
from semantic_lifting.temporary import extend as add_grants

PINS = {
    "attacks": "7afdb4b785ef13e7cd9b1c903b7ce289f3d3d58afc9da744307f0cb96ec1a59a",
    "subscriptions": "1aef593a0d03085dac2750ff7ae9dd92ec4f3bb7073938dc8eb1558102a77df5",
    "allocation": "741159dfd4298ac15a2e0e2c38fc9ff0074b678c464107b9ebc62c982b09fe3a",
    "life": "fc6134bb68518b64c4748c817650c0c0d8cdf6045deb33fc75037de8bf949678",
    "selectors": "d7c1b0d2d86260f9f71157661d8f99d2e117093bd2b8236c134df824827fc9d6",
    "interactions": "935ee423cc52d8b2406ecf8f2f0056f6cd63c7966d485697e8a983fde85109a2",
}


GRAPH = "e519d271547e16e368078b45a364dfc89dd7d1ecb329e0a01880a1afae7ee96f"
PROFILES = {"wizard": "Intelligence", "warlock": "Charisma"}


def native(archive, amendment):
    patches = amendment.parent
    raw = archive.read_bytes()
    for name in portfolio.PATCHES:
        raw = portfolio.successor(
            raw, json.loads((patches / f"srd-{name}.json").read_bytes())
        )
    raw = successor(raw, json.loads(amendment.read_bytes()))
    require(digest(raw) == GRAPH, "unreviewed graph")
    raw = portfolio.successor(
        raw, json.loads((patches / "srd-ignition.json").read_bytes())
    )
    require(
        digest(raw)
        == "0f7e059e9312edd9e7800a4f8a8974723b820e4281828724b4a74ca7747b1f6c",
        "area graph",
    )
    raw = portfolio.successor(raw, json.loads((patches / "srd-line.json").read_bytes()))
    require(
        digest(raw)
        == "9d277f001fe5998e1805ecad2fb7c807ee0d1cd3dc8e371759bd01b508d0ab7d",
        "line graph",
    )
    raw = portfolio.successor(
        raw, json.loads((patches / "srd-restore.json").read_bytes())
    )
    require(
        digest(raw)
        == "c3d4a38df4ab5e58faf1c6814db1156d658c08058eb9420bde19bd961c89c26e",
        "recovery graph",
    )
    raw = portfolio.successor(
        raw, json.loads((patches / "srd-group.json").read_bytes())
    )
    require(
        digest(raw)
        == "ec768e6d0dddfa476803c00e3f9b8c4d936f5752c71aee4ea45175be6296bdcc",
        "group graph",
    )
    raw = portfolio.successor(
        raw, json.loads((patches / "srd-cover.json").read_bytes())
    )
    require(
        digest(raw)
        == "a0a502ac4160374e2ab2690fdb8caec2a0752396c78057f33e2880474949ac25",
        "direct graph",
    )
    raw = portfolio.successor(raw, json.loads((patches / "srd-wave.json").read_bytes()))
    require(
        digest(raw)
        == "754dc33f1d4b81fb983d3561af64b74a298a778e6a6727ac7c9dcec6f3093fe3",
        "cube graph",
    )
    raw = portfolio.successor(
        raw, json.loads((patches / "srd-fixed-area.json").read_bytes())
    )
    require(
        digest(raw)
        == "28691b66066303caf3d48bf789e56d7a903bc682a6e02c807a67108b86a10ef9",
        "linked graph",
    )
    raw = portfolio.successor(
        raw, json.loads((patches / "srd-hit-duration.json").read_bytes())
    )
    require(
        digest(raw)
        == "b6b3f60ac7f5b03d33272bfd6c491bb699859a3b45ee7fa8732b0cdc12f95556",
        "hit duration graph",
    )
    raw = portfolio.successor(
        raw, json.loads((patches / "srd-save-condition.json").read_bytes())
    )
    require(
        digest(raw)
        == "dc7ed6babafef9a21e709005165f70f434baaf24cb3f72aee76d96c344d6de12",
        "condition graph",
    )
    raw = portfolio.successor(
        raw, json.loads((patches / "srd-condition-hit.json").read_bytes())
    )
    require(
        digest(raw)
        == "23922e48a2bb9d1e646a303a2996c84aa04fb158c38103571b946261c44b9d80",
        "condition hit graph",
    )
    raw = portfolio.successor(
        raw, json.loads((patches / "srd-temporary.json").read_bytes())
    )
    require(
        digest(raw)
        == "d88963a9ffcad7424de319d1628201ed33a3b36bb9ff5fa8b747349afb84cd1a",
        "temporary pool graph",
    )
    raw = portfolio.successor(
        raw, json.loads((patches / "srd-secondary.json").read_bytes())
    )
    require(
        digest(raw)
        == "1a62df542965c1be79861e9ed1ec47a39f493cc18925b388677f2baf4b560850",
        "secondary graph",
    )
    raw = portfolio.successor(
        raw, json.loads((patches / "srd-lethal.json").read_bytes())
    )
    require(
        digest(raw)
        == "d526e43f88ac0612f0dab0c0564fe919cdac2e41d7e1b26166082243adbaf6e2",
        "lethal graph",
    )
    raw = portfolio.successor(
        raw, json.loads((patches / "srd-cleanse.json").read_bytes())
    )
    require(
        digest(raw)
        == "b039e7845d6593eca307592a3755eafbbb727d8ea0ab3f71482d870ebc0ad650",
        "removal graph",
    )
    raw = portfolio.successor(
        raw, json.loads((patches / "srd-prevention.json").read_bytes())
    )
    require(
        digest(raw)
        == "1ec73c725e844669f156226e394744fba3e95b6887d919fff6339ab44bdfc472",
        "prevention graph",
    )
    raw = portfolio.successor(
        raw, json.loads((patches / "srd-type-save.json").read_bytes())
    )
    require(
        digest(raw)
        == "79af176b16fe0d2c0bb604917f1184e277d0f323c0850a0e6ca877caae1f0d2d",
        "type graph",
    )
    raw = portfolio.successor(
        raw, json.loads((patches / "srd-mixed-save.json").read_bytes())
    )
    require(
        digest(raw)
        == "9049174c661d9fa5b078d6151b3a0308aa895de371791b48a3f2d7ec5ca66489",
        "mixed graph",
    )
    raw = portfolio.successor(
        raw, json.loads((patches / "srd-component-pools.json").read_bytes())
    )
    require(
        digest(raw)
        == "9e344998ce8de83dc4ae966eec532370a68aa5a46e251601e2afaffd16528d0b",
        "component graph",
    )
    raw = portfolio.successor(
        raw, json.loads((patches / "srd-next-attack.json").read_bytes())
    )
    require(
        digest(raw)
        == "e817333e3d85c3a256fdc3c60c95c936569c61d916146210c65f003b6d62e22f",
        "next attack graph",
    )
    raw = portfolio.successor(
        raw, json.loads((patches / "srd-delayed-damage.json").read_bytes())
    )
    require(
        digest(raw)
        == "97dcfed7371a591b34cd22ce98e5f5cf37afb22762d18172441c4722a7530149",
        "delayed damage graph",
    )
    return raw


def build(archive, amendment):
    return project_base(native(archive, amendment), amendment)


def project_base(raw, amendment):
    patches = amendment.parent
    graph, meta = portfolio.project(raw, portfolio.descriptor(raw))
    evidence = pinned(
        patches / "srd-evidence-bindings.json",
        "df4f5d0dcc7012127726133420d9a1759077162a0fd6f927034a8c9b1fd6eb04",
    )
    graph = bind(graph, meta, json.loads(evidence), Path(os.environ["M32"]))
    meta["physical_bindings"] = digest(evidence)
    found = extend(indexed(graph), portfolio.discover(graph, meta))
    found = add_grants(indexed(graph), add_conditions(indexed(graph), found))
    selected = {key for key, (routes, _) in found.items() if "attack" in routes}
    require(selected, "empty attacks")
    rev = digest(
        revision().encode()
        + (portfolio.ROOT / "semantic_lifting/attacks.py").read_bytes()
        + (portfolio.ROOT / "semantic_lifting/physical_bindings.py").read_bytes()
        + (portfolio.ROOT / "semantic_lifting/next_attack.py").read_bytes()
        + (portfolio.ROOT / "semantic_lifting/delayed_damage.py").read_bytes()
        + (portfolio.ROOT / "semantic_lifting/prevention.py").read_bytes()
        + (portfolio.ROOT / "semantic_lifting/save_condition.py").read_bytes()
    )
    artifact = compile_attacks(graph, meta, selected, PINS["interactions"], rev)
    for route in artifact["decision"]["routes"]:
        require(route == found[route["id"]][0]["attack"], "projection drift")
    portfolio.compare(found, {"attacks": artifact})
    return graph, artifact, found, meta


def list_profile(graph, key):
    """Bind list eligibility only. Actual preparation is an accepted-sheet fact."""
    require(graph is not None, "missing grant graph")
    node = graph.nodes[key]
    supported = {"cleric": "Wisdom", "bard": "Charisma"}
    require(
        len(node["classes"]) == 1 and node["classes"][0] in supported, "class profile"
    )
    cls = node["classes"][0]
    ability = supported[cls]
    provider = cls + "_spell_ability"
    roles = [
        e
        for e in graph.edges
        if e["subject"] == key
        and e["predicate"] == "uses_concept"
        and (e.get("role") or "").endswith("_list_membership_preparation_not_asserted")
    ]
    require(
        len(roles) == 1
        and cls in node["classes"]
        and cls in graph.links(key, "uses_concept"),
        "ambiguous grant",
    )
    table = roles[0]["object"]
    for source in (provider, table):
        refs = graph.links(source, "supported_by")
        require(refs and refs <= graph.evidence.keys(), "unsupported grant")
    terms = graph.nodes[provider]
    require(
        graph.links(provider, "uses_concept") == {cls, ability.lower()}
        and terms.get("mechanics", {}).get("ability", ability) == ability,
        "class ability",
    )
    rows = graph.nodes[table]
    tier = "cantrip" if node["level"] == 0 else f"level{node['level']}"
    require(
        table.startswith(f"{cls}_{tier}_list_")
        and rows["columns"][:2] == ["Spell", "School"]
        and sum(r[:2] == [node["name"], node["school"]] for r in rows["rows"]) == 1,
        "spell list",
    )
    return {cls: ability}


def delayed_profile(graph, key, op, *, attack):
    """Limit release to the established paid Wizard profile with reciprocal identity."""
    require(graph is not None, "missing eligibility")
    node = graph.nodes[key]
    delayed = op["delayed"]
    level = node["level"]
    kind = op.get("kind") if attack else op.get("damage_type")
    require(
        1 <= level <= 9
        and node.get("duration") == "Instantaneous"
        and node.get("range")
        and node.get("components")
        and delayed.get("trigger") == ("hit" if attack else "failed_save")
        and delayed.get("when") == "end_target_next_turn"
        and delayed.get("damage_type") == kind
        and delayed.get("sides") == op["sides"]
        and type(delayed.get("base")) is int
        and delayed["base"] > 0
        and delayed.get("growth")
        == (op["growth"] if attack else {"basis": "fixed", "base": level})
        and (
            delayed.get("critical") == "ask_damage_dice_scope"
            if attack
            else "critical" not in delayed
        )
        and op.get("miss" if attack else "success") == {"kind": "floor", "divisor": 2}
        and not {
            "on_hit",
            "on_failure",
            "mixed",
            "terrain",
            "selection",
            "direct",
            "area_effect",
            "consequences",
            "on_death",
        }
        & op.keys(),
        "incomplete delayed event",
    )
    tables = graph.links(key, "uses_concept", "listed_in_not_prepared")
    prefix = f"wizard_level{level}_spell_list"
    candidates = [t for t in tables if t == prefix or t.startswith(prefix + "_p")]
    require(
        len(candidates) == 1
        and "wizard" in node["classes"]
        and "wizard" in graph.links(key, "uses_concept"),
        "wizard list",
    )
    table = candidates[0]
    for source in (table, "wizard_ability"):
        refs = graph.links(source, "supported_by")
        require(refs and refs <= graph.evidence.keys(), "grant evidence")
    ability = graph.nodes["wizard_ability"]
    rows = graph.nodes[table]
    require(
        graph.links("wizard_ability", "uses_concept", "source") == {"wizard"}
        and ability.get("feature_scope") == "wizard_spellcasting"
        and ability.get("ability_kind") == "fixed"
        and ability.get("ability") == "INT"
        and rows["columns"][:2] == ["Spell", "School"]
        and sum(r[:2] == [node["name"], node["school"]] for r in rows["rows"]) == 1
        and key
        in graph.links(
            table, "uses_concept", "listed_spell_identity_not_grant_or_preparation"
        ),
        "unverified wizard grant",
    )
    return {"wizard": PROFILES["wizard"]}


def catalog_row(node, route, book, graph=None):
    (spec,) = route["steps"]
    name = node["name"]
    (entry,) = [row for row in book["spells"] if row["name"] == name]
    require(
        node["level"] == spec["level"] and spec["op"] == "attack", "source mismatch"
    )
    row = {
        "action": route["id"],
        "name": name,
        "type": spec["kind"],
        "references": [f"SRD 5.2.1 {entry['page']}"],
    }
    next_roll = spec.get("on_hit", {}).get("kind") == "next_attack"
    profiles = PROFILES
    later = "delayed" in spec
    if later:
        profiles = delayed_profile(graph, route["id"], spec, attack=True)
        _, row["references"] = references(node, node["level"], book)
        row.update(
            delayed=spec["delayed"],
            miss=spec["miss"],
            range=node["range"],
            components=node["components"],
        )
    if next_roll:
        require(spec["price"] == 1, "next roll payment")
        profiles = list_profile(graph, route["id"])
        _, row["references"] = references(node, node["level"], book)
    if "on_hit" in spec:
        require(
            node.get("duration") == ("1 round" if next_roll else "Instantaneous")
            and node.get("casting_time") == "Action"
            and node.get("range")
            and node.get("components"),
            "missing attack requirements",
        )
        row.update(
            on_hit=spec["on_hit"], range=node["range"], components=node["components"]
        )
    grants = []
    if spec["price"]:
        require(
            1 <= spec["level"] <= 3
            and spec["growth"].get("base") == spec["level"]
            and spec["price"] == 1
            and spec["limit"] == 1
            and spec["growth"]["basis"] == "slot"
            and (next_roll or "wizard" in node["classes"]),
            "unqualified pool",
        )
        # Retain the reviewed live attack slot ceiling.
        row["slots"] = list(range(spec["level"], 10 if next_roll or later else 4))
        classes = sorted(profiles) if next_roll else ["wizard"]
    else:
        require(
            spec["level"] == 0 and spec["growth"]["basis"] == "character", "cantrip"
        )
        anchor = book["anchors"].get(sha256(name.lower().encode()).hexdigest())
        if anchor:
            require(anchor["level"] == 0, "source level")
            row["references"].append(f"PHB-2024 {anchor['page']}")
        classes = sorted(PROFILES.keys() & set(node["classes"]))
        # A printed invocation grant is distinct from a Warlock class spell.
        grants.append(
            {
                "caster": "warlock",
                "source": "Eldritch Invocations",
                "ability": PROFILES["warlock"],
            }
        )
    for cls in classes:
        grant = {"caster": cls, "source": cls.title(), "ability": profiles[cls]}
        if (
            not spec["price"]
            and cls == spec["source"]
            and grant["ability"] == spec["ability"]
        ):
            grant["feature"] = spec["feature"]
        grants.append(grant)
    require(classes, "unsupported casting profile")
    return {**row, "grants": grants}


FACTORY = "92b76827da52e3e07c5347ea4fbe53ce5f15a02612e9c528ba4438c463143495"


def checked(source, key, pin):
    art = json.loads((source / (key + ".json")).read_bytes())
    require(
        art.pop("canonical_sha256") == pin and digest(canonical(art)) == pin,
        "decision drift",
    )
    return {**art, "canonical_sha256": pin}


def references(node, level, book):
    name = node["name"]
    (entry,) = [r for r in book["spells"] if r["name"] == name]
    refs = [f"SRD 5.2.1 {entry['page']}"]
    anchor = book["anchors"].get(sha256(name.lower().encode()).hexdigest())
    if anchor and anchor["level"] == level:
        refs.append(f"PHB-2024 {anchor['page']}")
    return name, refs


def recovery_row(graph, route, book):
    node = graph.nodes[route["id"]]
    (step,) = route["steps"]
    level = step["level"]
    name, refs = references(node, level, book)
    # Accepted sheet grant still required. Class list membership alone is insufficient.
    ability = graph.nodes["cleric_spell_ability"]
    require(
        "cleric" in node["classes"]
        and ability["mechanics"]["ability"] == "Wisdom"
        and graph.links("cleric_spell_ability", "supported_by")
        and graph.links("cleric_spell_ability", "supported_by")
        <= graph.evidence.keys(),
        "unsupported healing grant",
    )
    return {
        "action": route["id"],
        "name": name,
        "references": refs,
        "grants": [
            {
                "caster": "cleric",
                "source": "Cleric",
                "ability": ability["mechanics"]["ability"],
            }
        ],
        "slots": list(range(level, 10)),
        "recovery": True,
        **({"removal": step["removal"]} if step["op"] == "end_conditions" else {}),
        "program": digest(canonical(route)),
    }


def temporary_row(node, route, book):
    (step,) = route["steps"]
    level = step["level"]
    name, refs = references(node, level, book)
    require(
        step["op"] == "grant_temporary_hp"
        and step["target"] == "caster"
        and step["range"] == node["range"] == "Self"
        and step["casting_time"] == node["casting_time"] == "Action"
        and step["components"] == node["components"]
        and level == node["level"]
        and 1 <= level <= 9
        and "wizard" in node["classes"],
        "unsupported temporary grant",
    )
    return {
        "action": route["id"],
        "name": name,
        "references": refs,
        "grants": [
            {"caster": "wizard", "source": "Wizard", "ability": PROFILES["wizard"]}
        ],
        "slots": list(range(level, 10)),
        "program": digest(canonical(route)),
        "temporary": True,
    }


def condition_row(node, route, book):
    (step,) = route["steps"]
    level = step["level"]
    name, refs = references(node, level, book)
    require(
        step["op"] == "save_condition"
        and step["target"] == "simultaneous"
        and step["range"] == node["range"] == "Self"
        and step["components"] == node["components"]
        and level == node["level"]
        and 1 <= level <= 9
        and "wizard" in node["classes"]
        and step["on_failure"]
        and "damage" not in step,
        "unsupported condition grant",
    )
    return {
        "action": route["id"],
        "name": name,
        "references": refs,
        "grants": [
            {"caster": "wizard", "source": "Wizard", "ability": PROFILES["wizard"]}
        ],
        "slots": list(range(level, 10)),
        "program": digest(canonical(route)),
        "save": {
            "shape": "cone",
            "extent": step["cone_feet"],
            "ability": step["ability"].lower(),
            "range": step["range"],
            "components": step["components"],
            "on_failure": step["on_failure"],
        },
    }


def save_row(node, route, book, graph=None):
    (step,) = route["steps"]
    damage = step["damage"]
    level = step["level"]
    paid = level > 0
    profiles = {"wizard": "Intelligence", "cleric": "Wisdom"}
    if "delayed" in damage:
        require(
            paid and step.get("target") == "area_members" and step.get("radius"),
            "delayed area",
        )
        profiles = delayed_profile(graph, route["id"], damage, attack=False)
    if "on_failure" in damage or "perception" in damage:
        require(
            not paid
            and step["target"] == "single"
            and damage.get("on_failure", {}).get("kind") == "next_attack"
            and damage.get("perception") == "see_or_hear",
            "save modifier",
        )
        profiles = list_profile(graph, route["id"])
    classes = sorted(profiles.keys() & set(node["classes"]))
    area = step["target"] == "area_members"
    selected = step["target"] == "selected_recipients"
    if "on_death" in damage:
        require(
            area
            and damage["on_death"] == {"kind": "frozen_statue", "until": "thawed"}
            and not ({"direct", "area_effect", "consequences"} & damage.keys()),
            "unsupported death outcome",
        )
    require(("selection" in damage) == selected, "selection mismatch")
    if selected:
        plan = damage["selection"]
        require(
            paid
            and damage["growth"]["basis"] == "fixed"
            and plan["base_slot"] == level
            and plan["unique_targets"] is True
            and plan["first_visible_required"] is True
            and plan["target_kinds"] == ["creature", "object"]
            and node["range"] == f"{plan['first_range_feet']} feet"
            and damage["direct"]["visible"] is False
            and not ({"shape", "radius", "width", "extent"} & step.keys())
            and all(
                type(plan[k]) is int and plan[k] > 0
                for k in (
                    "first_range_feet",
                    "secondary_from_first_feet",
                    "base_secondary_count",
                    "extra_secondary_per_slot",
                )
            )
            and 1
            + plan["base_secondary_count"]
            + (9 - level) * plan["extra_secondary_per_slot"]
            <= 7,
            "unsupported selected recipients",
        )
    require(
        step["op"] == "save_damage"
        and level == node["level"]
        and 0 <= level <= 9
        and step["price"] == int(paid)
        and (
            not paid or (step["turn_limit"] == 1 and damage["growth"]["base"] == level)
        )
        and (area or selected or step["target"] == "single")
        and damage["scope"] == ("simultaneous" if area or selected else "one")
        and not step["concentration"]
        and classes
        and damage["growth"]["basis"] in ({"slot", "fixed"} if paid else {"character"})
        and node["casting_time"] == "Action"
        and node["duration"] == "Instantaneous",
        "unsupported save profile",
    )
    name, refs = references(node, level, book)
    linked = step.get("shape") == "adjacent_cubes"
    if linked:
        require(
            type(step.get("maximum_cubes")) is int
            and step["maximum_cubes"] >= 2
            and type(step.get("range_feet")) is int
            and step["range_feet"] > 0
            and node["range"] == f"{step['range_feet']} feet"
            and "radius" not in step,
            "linked area",
        )
    else:
        require(
            not ({"maximum_cubes", "range_feet"} & step.keys()),
            "unexpected linked terms",
        )
    if "shape" in step or "area_effect" in damage or "width" in step:
        require(
            area
            and step.get("shape")
            in {"sphere", "cone", "line", "cube", "adjacent_cubes"}
            and type(step.get("extent")) is int
            and step["extent"] > 0,
            "missing shape",
        )
        if step["shape"] == "line":
            require(
                type(step.get("width")) is int
                and step["width"] > 0
                and "radius" not in step,
                "line width",
            )
        else:
            require("width" not in step, "unexpected width")
    return {
        "action": route["id"],
        "name": name,
        "type": damage["damage_type"],
        "references": refs,
        "grants": [
            {"caster": cls, "source": cls.title(), "ability": profiles[cls]}
            for cls in classes
        ],
        **({"slots": list(range(level, 10))} if paid else {}),
        "save": {
            **(
                {"consequences": damage["consequences"]}
                if "consequences" in damage
                else {}
            ),
            **{
                key: damage[key]
                for key in (
                    "on_failure",
                    "perception",
                    "delayed",
                    "pools",
                    "terrain",
                    "mixed",
                    "type_save",
                    "object_damage",
                    "visible",
                    "alternative",
                )
                if key in damage
            },
            **({"on_death": damage["on_death"]} if "on_death" in damage else {}),
            **({"selection": damage["selection"]} if selected else {}),
            **({"direct": damage["direct"]} if "direct" in damage else {}),
            "ability": step["ability"],
            **(
                {"area_effect": damage["area_effect"]}
                if "area_effect" in damage
                else {}
            ),
            **(
                {
                    "shape": step["shape"],
                    "extent": step["extent"],
                    **(
                        {
                            "maximum_cubes": step["maximum_cubes"],
                            "range_feet": step["range_feet"],
                        }
                        if linked
                        else {}
                    ),
                    **({"width": step["width"]} if "width" in step else {}),
                }
                if "shape" in step
                else {"radius": step["radius"] if area else None}
            ),
            "components": node["components"],
            "range": node["range"],
        },
    }


def save_release(graph, found, source, book, meta):
    prior = checked(source, "factory", FACTORY)
    require(
        "lost" not in portfolio.compare(found, {"factory": prior}).values(),
        "lost route",
    )
    rev = digest(
        revision().encode()
        + b"".join(
            (portfolio.ROOT / "semantic_lifting" / name).read_bytes()
            for name in (
                "action_factory.py",
                "damage.py",
                "consequences.py",
                "direct_save.py",
                "multitarget.py",
                "restoration.py",
                "cleanse.py",
                "save_condition.py",
                "temporary.py",
                "secondary.py",
                "type_save.py",
                "mixed_save.py",
                "physical_bindings.py",
                "next_attack.py",
                "delayed_damage.py",
            )
        )
    )
    keys = sorted(k for k, (routes, _) in found.items() if "damage" in routes)
    previous = {r["id"]: r["steps"][0]["program"] for r in prior["decision"]["routes"]}
    programs = {}
    for key in keys:
        art = compile_damage(graph, meta, key, rev)
        if key in previous:
            pinned_program = checked(source, key, previous[key])
            require(
                canonical(art["decision"]) == canonical(pinned_program["decision"]),
                "changed program",
            )
            art = pinned_program
        programs[key] = art
    batch = compile_batch(
        graph,
        meta,
        list(programs.values()),
        checked(source, "interactions", PINS["interactions"]),
        rev,
    )
    (life,) = [k for k, (routes, _) in found.items() if "lifecycle" in routes]
    recoveries = [
        routes["recovery"] for routes, _ in found.values() if "recovery" in routes
    ]
    conditions = [
        routes["condition"] for routes, _ in found.values() if "condition" in routes
    ]
    temporary = [
        routes["temporary"] for routes, _ in found.values() if "temporary" in routes
    ]
    buffers = [temporary_row(graph.nodes[r["id"]], r, book) for r in temporary]
    healing = [recovery_row(graph, route, book) for route in recoveries]
    factory = compile_factory(
        graph,
        meta,
        batch,
        checked(source, life, previous[life]),
        rev,
        recoveries=recoveries,
        temporary=temporary,
        conditions=conditions,
    )
    require(
        "lost" not in portfolio.compare(found, {"factory": factory}).values(),
        "factory drift",
    )
    rows = [
        save_row(graph.nodes[key], found[key][0]["damage"], book, graph) for key in keys
    ]
    for row in rows:
        row["program"] = programs[row["action"]]["canonical_sha256"]
    rows.extend(condition_row(graph.nodes[r["id"]], r, book) for r in conditions)
    identities = [
        (r["name"], ref) for r in rows + healing + buffers for ref in r["references"]
    ]
    require(len(set(identities)) == len(identities), "ambiguous saves")
    return {
        **{k: canonical(v) for k, v in programs.items()},
        "factory": canonical(factory),
        "multitarget": canonical(batch),
        "saves": canonical(
            {
                "pin": batch["canonical_sha256"],
                "rows": rows,
                "recovery": healing,
                "temporary": buffers,
            }
        ),
    }


def export(archive, amendment, source, index, out, enriched=None):
    raw_graph = native(archive, amendment)
    graph, artifact, found, meta = project_base(raw_graph, amendment)
    book = json.loads(
        pinned(
            index, "6886e124325e3769e1070b0c417bc69568b107d829c92b5332e8b97a2484db07"
        )
    )
    payload = {}
    for key, pin in PINS.items():
        raw = (
            canonical(artifact)
            if key == "attacks"
            else (source / (key + ".json")).read_bytes()
        )
        art = json.loads(raw)
        if art.pop("canonical_sha256") != pin or digest(canonical(art)) != pin:
            raise ValueError("Unreviewed decision")
        payload[key] = raw
    rows = [
        catalog_row(graph.nodes[r["id"]], r, book, graph)
        for r in artifact["decision"]["routes"]
    ]
    identities = [(r["name"], ref) for r in rows for ref in r["references"]]
    require(len(set(identities)) == len(identities), "ambiguous catalog")
    payload.update(save_release(graph, found, source, book, meta))
    from mechanical_definitions.touch_export import attach, joined

    payload["catalog"] = (
        json.dumps(
            {"ruleset": "srd-5.2.1", "pin": PINS["attacks"], "rows": rows}, indent=2
        )
        + "\n"
    ).encode()
    additions = attach(graph, found, joined(archive), payload, book, references)
    if enriched is not None:
        from mechanical_definitions.sense_export import append_grants

        additions.update(append_grants(
            raw_graph, enriched, found, joined(archive),
            payload, book, references,
        ))
    out.mkdir(exist_ok=False)
    for key, raw in payload.items():
        (out / (key + ".json")).write_bytes(raw)
    return additions


if __name__ == "__main__":
    export(*map(Path, sys.argv[1:]))
