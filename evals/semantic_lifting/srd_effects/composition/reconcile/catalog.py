"""Refresh measured columns in the maintained catalog. Never feed reviews to the compiler."""

import csv
import io
import os
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path
from hashlib import sha256

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CATALOG = ROOT / "catalog.csv"
TABLES = ROOT / "spell_coverage/results"
REPORT = "bbd408c9b93cb1ac2223a492152058fb15a5d9f9923971033c51c3f2e283249b"
GOLD = "308915b5db581858a087481e5b823442a88c8dc6aed914adb2c8f6178c3248bd"
OCCURRENCES = "c586c1fec547f1769e7e0c52b47c2aa6f0ef632e7d3ce394bc1d1fe1eb0d296c"
HELD260 = "424feee30c628ff8ff85af3afd426f52fa3f9edb75b891f3e8834096da045a2b"
ALIASES = "41b5659c32e33a7e7799db2e8d6558aeaae9d0ee61d3b06e94dba4484b707aa9"
AREA_CONTROL = "fdef5b795fd646674f2a9b8766ed5e2359b3365b209567cfc441a7bb6ba60501"
AREA_TRANSFER = "755d4ccc40813950ef785aa664c5ede812c9ed1fffb5ca105149864d57e93e49"
HELD259 = "4f2ba82226d89b03279cd18aaebb2f7fd6d3b68eeec792f976b3b029dd12c7ef"
MOTION = "0dcba7d88b51bbdca1888ad0a7b796d8ad9498e9f2cc6a8a1db124e8df9692d2"
CLOUD_CONTROL = "245bfa076814e8b8a095c4014b0bf744b31894b647fe4f30955fc4eeca4ed750"
CLOUD_TRANSFER = "1ef54432779296e150dece5c9d4dab62edb3cb5f8a1d1491c4ee610f20e16f40"
LINKED = {
    "hit": "ef4b2d152342fc085c8922b144219ae3f027428220668d11ac09aa6907c5980a",
    "hit-transfer": "1f4a2868515ce40131b60b639229220b1133dd4205d49b300272c2bce1a884da",
    "grant": "8174c80b5dc6b145a1030fede5cf6b91b15be82ff05315391b2e0f2396086027",
    "grant-transfer": "f6a0b736a8fc8d57aba9e117c7cebc5c65028dde2e8ad901443cf08ffceb59e6",
    "light": "deb5e991cc4eeef9564b43eebe5b80e01dcc20af4b8c8aa7a41e862f8964a10a",
    "light-transfer": "3f540b66a19d5f5bfb78fad3ad89cfcf50a5c16273032631f16787220a9b31cc",
    "light-convergence-transfer": "ac72e6218bba2350eb771671b931005d0269bb76eb2e1daa1dfb4c629a569cba",
    "growth": "80424101510bfa0327e4d132639368caa35a65f59e2d37be2366737fd8f91b30",
    "wards": "c741c03750282bfcf0fbe30d128f5d6fcf3722a0a77080114d6c089548615552",
    "wards-transfer": "57c8a2d912736188b5b10e4bbcf296f931128bab0c918503c0c2978314e2ca2f",
    "detection": "4f85403d16ce6474fa0464db4eaa9c84a3c02becf50f69636218c66778a29121",
    "detection-transfer": "ef7af6c8c948c9df37d0030ef2fdc8fbe1d71069fd010cb0910b5ba2ed33130e",
    "illusions": "dfbb3eaae3ad027429d59b482b2d5e2e6f5114ce54987d8195874baadfe9793f",
    "illusions-transfer": "858d90b858feaa6afc6d021f4740bfbd01214a9309f9f368f7825e750581ba50",
    "convergence": "c055e6fa08d8cd1f48cb331c5c7c94b926f33cb17ec32e9eb5c710b1c516c692",
    "communication": "d6833ac9b386756730f92666f09b795d0c134d1b07b0edd41c234a2c324933b7",
    "communication-transfer": "10ba22fd6b93db55ec302d84b37267bf8cd9c5999c991251688aa4a2eacce73b",
    "movement": "1c2ad59883078774cec7c39f4cc85e61647288adaf6c119a5c8b6f65f4e28bd4",
    "movement-transfer": "c711d89dd7574a76473f29d12e088357a5f96f9b426603075b1f1c1e3b1bbd80",
    "control": "2eedc0d8f9efdb0b842b405029cb08e17f6856653b174fc0e15d8e0f21790c4b",
    "control-transfer": "8f6908b3dc652b7e7530e0f2229f942b58963e100e6331dccb546a967f0e0249",
    "synthesis": "e7951e16500f0a3bed5c67df12494704eaeb8f16a54fbb1a6910db19949fda6b",
    "predicates": "8d2443f53d4b9e4d7902bbb49d39f4069bd0c26ec18f45259905120011a50c94",
    "predicates-transfer": "97642b1b1f8498924999d91d52ae9311b8bba6efa0e468dacccaa0a99da5cfd6",
    "entities": "18f2822652fa1e88c1b2b5665b0cf2cbb6dcbdcef1fd7d7f4bbb38391c4607a8",
    "entities-transfer": "f61dba254e7a72947b290784e0167e0103e9a819daa3864eb388c8363024b3dc",
    "enclosures": "4c4404eb13a621a9da3d0dbe69bfc65a1a7d20a1676707ac28069e8443ff426c",
    "enclosures-transfer": "2ba849784ff297535bac481e8b00f8b965c4cb25f5a6aee970effba4b78cf20a",
    "integration": "478ba7d8a68e3c6e76ca93c89f8d51b2c0131bc0e9355831f92ae334980b3b41",
}
AREA_DIAGNOSTICS = [
    "area_inventory_stop",
    "area_reconstruction_stop",
    "area_components",
    "motion_fields_stop",
    "crossing_stop",
    "stationary_replay",
]
TRIAL_FIELDS = [
    "tested_assertion",
    "without_assertion_stop",
    "occurrence_screen",
    "single_area_stop",
    "subscription_stop",
    "alias_stop",
]
HISTORICAL = {
    "closure": "3406136372139b073430fa6ae19377cd0c3e8d248c62b7b6c4082e8d71ee6eba",
    "transfer": "f1cbbd89a885f5537109f472f4c3c96136e03b29dfb3747497726ba897bf0989",
    "spells": "47e924d12c6936edc9d7e73fe8b2496b588a32343506ff2bb1efb8d01ec8e67c",
}
REVIEW = ["gap_family", "related_capability", "remaining"]
DEFINITION_PROOF = "f65eb12039b45bd023875880b674cb454ed0a90903dfedf3453b5ab4291ae6d7"
DEFINITION_FIELDS = ["source_family", "source_title", "source_location", "definition_owner",
                     "ownership_basis", "evidence_members", "progression_table"]
COMPONENT_PROOF = "4d4149136132bb41faded6b9ae37e5e5bed42eac60df660de8cb88af6dc327d0"
COMPONENT_FIELDS = [
    "graph_record", "component_owner", "printed_components", "component_state",
    "previous_owner", "related_records", "concept_refs", "locator_refs",
]
HOST_FIELDS = ["buddy_route", "buddy_evidence"]
FEATURE_FIELDS = ["feature_owner", "feature_heading", "feature_anchor", "feature_ranks"]
PRE_JOINT_FIELDS = [
    "id",
    "name",
    "kind",
    "status",
    *REVIEW,
    "basis",
    "source_pages",
    "pdf_pages",
    "level",
    "duration",
    "codes",
    "judgment",
    "needs",
    "roles",
    "owner",
    "casting_modes",
    "timing_stop",
    "reader",
    "stop",
    "area_binding",
    "area_detail",
    "entry_stop",
    "full_stop",
    "clock_after",
    "capacity_after",
    "earlier_review",
    "prior_obligation",
    "planning_needs",
    "unresolved_references",
    "program_sha256",
    "trace_sha256",
    "source_refs",
    *TRIAL_FIELDS,
    *AREA_DIAGNOSTICS,
    "first_level_scope",
    "shared_proof",
    "conditional_proof",
    "binding_proof",
    *DEFINITION_FIELDS,
    *COMPONENT_FIELDS,
    *FEATURE_FIELDS,
    *HOST_FIELDS,
]
FIELDS = [*PRE_JOINT_FIELDS, "joint_program_sha256"]


def check(condition, reason):
    if not condition:
        raise ValueError(reason)


def verified(path, expected):
    raw = path.read_bytes()
    check(sha256(raw).hexdigest() == expected, path.name + " drift")
    return raw


def read(path, key):
    with path.open(newline="") as f:
        records = list(csv.DictReader(f))
    result = {r[key]: r for r in records}
    check(len(records) == len(result) and all(result), "duplicate or empty identity")
    return result


def snapshots():
    pins = json.loads((HERE / "plan.json").read_text())["freeze"]
    verified(TABLES / "areas.csv", pins["areas.csv"])
    for name, pin in HISTORICAL.items():
        verified(TABLES / (name + ".csv"), pin)
    now, old, closure = [
        read(TABLES / (n + ".csv"), "spell") for n in ("areas", "transfer", "closure")
    ]
    held = {k for k, v in now.items() if v["status"] == "held"}
    check(
        len(now) == 339
        and now.keys() == old.keys()
        and len(held) == 262
        and held <= closure.keys(),
        "historical coverage",
    )
    for k in held:
        check(
            old[k]["remaining"] == now[k]["remaining"]
            and old[k]["entry_stop"]
            and old[k]["full_stop"],
            "missing historical probe " + k,
        )
    return now, old, closure, held


def annotations():
    return {
        k: {f: v[f] for f in REVIEW}
        for k, v in read(CATALOG, "id").items()
        if v["kind"] == "spell" and v["status"] == "held"
    }


def joined(items):
    return "|".join(map(str, sorted(set(items))))


def evidence(graph):
    """Index native IDs. A related rule is not automatically a player-facing action."""
    nodes = defaultdict(dict)
    roles = defaultdict(set)
    owners = defaultdict(set)
    refs = defaultdict(set)
    pages = {
        v["evidence_ref_id"]: d["payload"]["pdf_page"]
        for v in graph["sources"]["evidence"]
        for d in v["domain_metadata"]
        if d["payload"].get("pdf_page")
    }
    edges = []
    for a in graph["assertions"]:
        key = a["subject_entity_id"]
        pred = a["predicate"].removeprefix("gold:")
        value = a["value"].get("value", a["value"].get("entity_id"))
        data = a["metadata"]["domain_metadata"][0]["payload"]
        if pred == "field":
            nodes[key][".".join(data)] = value
        elif pred == "supported_by":
            refs[key].add(value)
        elif pred in ("uses_concept", "has_rule"):
            edges.append((key, pred, value, data.get("role")))
    creatures = {
        k
        for k, p, v, r in edges
        if p == "uses_concept"
        and v == "monster"
        and k.startswith("monster_")
        and (k[-1].isdigit() or k.endswith("_opening"))
    }
    species = set(
        "dragonborn dwarf elf gnome goliath halfling human orc tiefling".split()
    )
    classes = {k for k, p, v, r in edges if p == "has_rule" and r == "class_feature"}
    for k, p, v, r in edges:
        if p == "has_rule":
            owners[v].add(k)
            if r in {
                "creature_action",
                "class_feature",
                "grapple_option",
                "shove_option",
                "damage_option",
            }:
                roles[v].add(r)
        if p != "uses_concept":
            continue
        if k == "glossary_action_choices" and r == "listed_action":
            roles[v].add("listed_action")
        if k == "six_abilities" and r == "ability":
            roles[v].add("ability_score")
        if (
            v in classes
            and nodes[k].get("type") == "Rule"
            and ("class_level" in nodes[k] or "mechanics.action" in nodes[k])
        ):
            owners[k].add(v)
        if r in {"legendary_action_pool", "class_feature"}:
            roles[k].add(r)
            owners[k].add(v)
        if (
            nodes[k].get("type") == "Rule"
            and not r
            and (v in creatures or v in species)
        ):
            roles[k].add("creature_rule" if v in creatures else "species_rule")
            owners[k].add(v)
    for k, m in nodes.items():
        if m.get("kind") == "Feature identity":
            roles[k].add("feature")
        if k.startswith(("rage_", "metamagic_")) or "minimum_class_level" in m:
            roles[k].add("feature_rule")
        if "class_level" in m:
            roles[k].add("class_level")
        if (
            k.startswith(("invocation_", "boon_", "feat_"))
            and k
            not in {
                "feat_category",
                "feat_benefits",
                "feat_repeatability",
                "feat_prerequisites",
            }
            or k == "magic_initiate"
        ):
            roles[k].add("feature_rule")
        for f in ("action", "actions", "reaction", "activation_action"):
            if "mechanics." + f in m:
                roles[k].add(f + "_field")

    def source(k):
        keys = refs[k]
        return dict(
            source_refs=joined(keys),
            pdf_pages=joined(pages[x] for x in keys if x in pages),
        )

    inventory = {}
    for k, tags in roles.items():
        m = nodes[k]
        if m.get("kind") == "Spell":
            continue
        if "listed_action" in tags:
            kind = "action"
        elif "ability_score" in tags:
            kind = "ability"
        elif tags & {
            "creature_action",
            "legendary_action_pool",
            "grapple_option",
            "shove_option",
            "damage_option",
        }:
            kind = "action option"
        elif tags & {
            "feature",
            "class_level",
            "class_feature",
            "species_rule",
            "feature_rule",
        }:
            kind = "ability evidence"
        else:
            kind = "action or trait evidence"
        name = (
            m.get("name")
            or m.get("label")
            or ("Magic" if k == "magic_action" else k.replace("_", " ").title())
        )
        if kind == "ability" and not refs[k]:
            owners[k].add("six_abilities")
            refs[k].update(refs["six_abilities"])
            tags.add("list_evidence")
        inventory[k] = dict(
            id=k,
            name=name,
            kind=kind,
            status="unassessed",
            basis="Gold identity or rule only",
            roles=joined(tags),
            owner=joined(owners[k]),
            **source(k),
        )
    return nodes, inventory, source


def trials(result, study, aliases):
    held = {k for k, row in result.items() if row["status"] == "held"}
    arms = study["arms"]
    group = set(study["cohort"])
    check(
        len(held) == 260
        and set(study["facts"]) == set(study["screen"]) == held
        and len(group) == 6
        and aliases.keys() <= group <= held,
        "study coverage",
    )
    for k in held:
        row = result[k]
        check(
            arms["restored"]["stops"][k] == [row["reader"], row["stop"]],
            "changed reference " + k,
        )
        owner, section, field, _ = study["facts"][k]
        row.update(
            tested_assertion=".".join([owner, section, field]),
            without_assertion_stop=" / ".join(arms["withdraw"]["stops"][k]),
            occurrence_screen=study["screen"][k],
        )
        for arm, col in (
            ("single", "single_area_stop"),
            ("subscriptions", "subscription_stop"),
        ):
            if k in ({"spell_insect_plague"} if arm == "single" else group):
                route, stop = arms[arm]["stops"][k]
                check(route == "areas", "missing area result")
                row[col] = stop
        if k in aliases:
            check(
                aliases[k]["before"]
                == ["areas", row.get("single_area_stop") or row["subscription_stop"]],
                "alias parent",
            )
            row["alias_stop"] = aliases[k]["after"][1]


def area_trials(result, trial, motion):
    """Record observed component limits without qualifying a partial action."""
    held = {k for k, v in result.items() if v["status"] == "held"}
    arms = trial["arms"]
    inventory = arms["inventory"]["stops"]
    detailed = arms["whole"]["stops"]
    crossings = arms["crossing"]["stops"]
    check(
        len(held) == 259
        and inventory.keys() == held
        and len(detailed) == 6
        and detailed.keys() == trial["components"].keys() < held
        and len(crossings) == 2
        and crossings.keys()
        == motion["stops"].keys()
        == trial["fragments"].keys()
        < detailed.keys()
        and not arms["stationary"]["stops"],
        "area trial coverage",
    )
    for k, reason in inventory.items():
        row = result[k]
        row["area_inventory_stop"] = reason
        if k in detailed:
            observed = trial["components"][k]
            shape = observed.get("shape")
            row["area_reconstruction_stop"] = detailed[k]
            row["area_components"] = joined(
                [
                    shape["kind"]
                    if shape
                    else "shape refused (" + observed["shape_stop"] + ")",
                    *observed.get("continuous", {}),
                ]
            )
        if k in crossings:
            fragment = trial["fragments"][k]
            check(
                not row["program_sha256"]
                and not row["trace_sha256"]
                and fragment["accepted"] + fragment["refused"] == fragment["relabeled"],
                "partial cast",
            )
            row.update(
                motion_fields_stop=motion["stops"][k],
                crossing_stop=crossings[k],
                stationary_replay=f"diagnostic only, {fragment['accepted']} settled, {fragment['refused']} refused",
            )


OFFER_CONTROL = "a85bdd40a563a711bb34d4096677b2e3f94708e075746b9a14c87850db724958"
OFFER_TRANSFER = "30d6cd8e9ed0eba5eedb63ef2346c53cd08d55ef8aa23125b94c0dc4979af1cb"


def offered(directory):
    first = paired(directory / "control17", directory / "control71", OFFER_CONTROL)
    last = paired(directory / "transfer17", directory / "transfer71", OFFER_TRANSFER)
    check(
        first["proofs"].items() <= last["proofs"].items()
        and set(last["proofs"]) == {first["new"], last["new"]}
        and len(last["proofs"]) == 2,
        "offer transfer",
    )
    check(
        first["baseline"] == last["baseline"] == LINKED["integration"], "offer baseline"
    )
    rows = json.loads(verified(directory / "transfer17.gold", last["graph"]))["graph"]
    verified(directory / "transfer71.gold", last["graph"])
    nodes, _, source = evidence(rows)
    result = {}
    for k, r in last["proofs"].items():
        check(
            nodes[k]["kind"] == "Action"
            and nodes[k]["name"] == r["name"]
            and r["settled"] >= 10
            and r["refused"] >= 12,
            "unqualified offer",
        )
        result[k] = dict(
            id=k,
            name=r["name"],
            kind=r["kind"],
            status="constructed",
            basis="offline immediate strike / "
            + ("control" if k == first["new"] else "frozen transfer"),
            roles=joined(nodes[k]["roles"]),
            owner=joined(r["sources"]),
            reader="offers",
            program_sha256=r["program"],
            trace_sha256=r["trace"],
            **source(k),
        )
    return result


EQUIPMENT_CONTROL = "208b3a23d6316764ec8a0707e1bbdacac9c7efa82e399fca859b8bd8b8099aa8"
EQUIPMENT_TRANSFER = "e879e26ab062faedce32c1853e0024906669430837866c4e6d35fc06d531919c"


def activated(result):
    directory = HERE.parent / "activated"
    control = json.loads(
        verified(
            directory / "control.json",
            "38b88f07128be4c23eecb413140481230b77067310b24c3718ed6e53689f5544",
        )
    )
    transfer = json.loads(
        verified(
            directory / "transfer.json",
            "56121894dc754ee2283042e5365aa5ab1dbce6c277c5091ca5af943a922dca08",
        )
    )
    check(
        all(control[k] == transfer[k] for k in ("worker", "compiler", "scenarios"))
        and control["outcomes"].items() <= transfer["outcomes"].items(),
        "changed activation consumers",
    )
    grants = json.loads(
        verified(directory / "transfer-programs.json", transfer["release"])
    )["grants"]
    check(grants.keys() == transfer["outcomes"].keys(), "activation proof coverage")
    owner = json.loads((directory / "footwork.json").read_bytes())
    k = owner["id"]
    check(k not in result and list(control["outcomes"]) == [k], "activation owner")
    result[k] = dict(
        id=k,
        name=owner["name"],
        kind="ability",
        status="constructed",
        basis="paid self activation / independent expiry",
        owner="handbook",
        reader="activated",
        roles=joined([*owner["links"], *owner["rules"]]),
        program_sha256=grants[k]["digest"],
        trace_sha256=transfer["outcomes"][k],
        pdf_pages=joined(owner["pages"]),
        source_refs=grants[k]["program"]["proof"],
    )
    for row in json.loads(
        verified(
            directory / "transfer-gold.json",
            "5ce610f7a02d3e0ba16ff9e24d8ed1b72f0ce0c663b906cf13159895d9308317",
        )
    ):
        item = result[row["native"]]
        key = row["id"]
        check(
            item["status"] == "unassessed" and (key in grants) == ("hold" not in row),
            "transfer drift",
        )
        item.update(reader="activated", basis="frozen self activation / " + row["name"])
        if "hold" in row:
            item.update(
                status="held",
                remaining=row["hold"]
                + (
                    " / Dodge and Focus debit"
                    if "bundled" in row["hold"]
                    else " / Second Wind, half speed"
                ),
            )
        else:
            item.update(
                program_sha256=grants[key]["digest"],
                trace_sha256=transfer["outcomes"][key],
                status="partial" if "selection" in row else "constructed",
                remaining="Dash and Hide options" if "selection" in row else "",
            )

    release = directory / "projection"
    before = json.loads(verified(
        release / "control-receipt.json",
        "f3d7a44866e566db97f59a939ac909e0ef792a63090ad1b35496f82611c97f42",
    ))
    after = json.loads(verified(
        release / "transfer-receipt.json",
        "504a6fd6fe08192077895231cc9dfef42b94623a4dcd94b9ed2dc465b05b7613",
    ))
    programs = json.loads(verified(release / "transfer-programs.json", after["programs"]))["grants"]
    links = json.loads(verified(release / "transfer-sources.json", after["sources"]))
    check(before["results"].items() < after["results"].items() and
          before["preserved_items"] == after["preserved_items"] == 40 and
          after["held"] == 2 and programs.keys() == links.keys() == after["results"].keys(),
          "self grant transfer")
    for option, grant in programs.items():
        binding = links[option]
        native = option.partition(".")[0]
        check(grant["digest"] == binding["digest"] and result[native]["reader"] == "activated",
              "unverified binding")
        result[native].update(
            basis="verified self projection / " + grant["name"],
            related_capability=("pinned party sheet" if option in before["results"]
                                else "synthetic SRD sheet only"),
            program_sha256=grant["digest"],
            trace_sha256=after["results"][option],
        )


def standard(result):
    directory = HERE.parent / "foundations"
    proof = json.loads(verified(
        directory / "control-proof.json",
        "a87de2c1daf38e2bb6190db064ede7c77d2256efa9741b52cae8eba9528bc6e8",
    ))
    rules = json.loads(verified(
        directory / "relationships.json",
        "b9afb3998a3a318f168b6db9b69ddd26121f3309e659970178a3c6930efe7b27",
    ))["rules"]
    check(set(rules) == {k for k, v in result.items() if v.get("kind") == "action"},
          "ordinary menu drift")
    # Assessment of the standard form only. Equipment and spell decisions
    # remain independent rows and language or space is always GM-supplied.
    limits = {
        "action_attack": "Equipment changes and unsupported masteries",
        "action_ready": "Spell release limited to verified action-time target providers",
        "action_utilize": "Object consequences require GM outcome or a supported item",
        "magic_action": "Needs an admitted spell or magic item and verified grant",
        "action_hide": "GM reports loud sounds and other unobserved reveals",
        "action_influence": "GM advances out-of-combat hours and clears retry after the wait",
    }
    for k, forms in rules.items():
        row = result[k]
        remaining = limits.get(k, "")
        row.update(
            status="partial" if remaining else "constructed",
            reader="standard",
            program_sha256=proof["program"],
            basis="standard action / " + joined(forms),
            related_capability="Combat / placed actor and GM-observed facts",
            remaining=remaining,
        )
    grant = result["rogue_cunning_action"]
    check(grant["remaining"] == "Dash and Hide options", "Cunning Action scope changed")
    grant.update(
        status="constructed", remaining="",
        basis="verified alternative cost / Dash, Disengage, Hide",
        related_capability="ordinary program " + proof["program"],
    )


def interventions():
    directory = HERE.parent / "interventions"
    control = json.loads(
        verified(
            directory / "control.json",
            "bc29abb5765aaa25fd52dc9520c4bde2ac63cbcef6cf79cd4de5c4957ab5578c",
        )
    )
    transfer = json.loads(
        verified(
            directory / "transfer.json",
            "134c140ea01c6ef49e3e838b4e60db26537f2f259e7faec8e7612529ae679404",
        )
    )
    check(
        all(control[k] == transfer[k] for k in ("worker", "compiler", "scenarios"))
        and control["outcomes"].items() <= transfer["outcomes"].items(),
        "changed provisional comparison",
    )
    grants = json.loads(
        verified(directory / "transfer-programs.json", transfer["release"])
    )["grants"]
    check(grants.keys() == transfer["outcomes"].keys(), "missing intervention")
    result = {}
    for path, scope in (
        ("precision", "spell and other non-item attacks"),
        ("guided", "allied Reaction and other attack paths"),
    ):
        source = json.loads((directory / (path + ".json")).read_bytes())
        k = source["id"]
        g = grants[k]
        check(source["name"] == g["name"], "wrong intervention owner")
        result[k] = dict(
            id=k,
            name=g["name"],
            kind="ability",
            status="partial",
            remaining=scope,
            basis="ordinary weapon attacks / "
            + ("control" if k in control["outcomes"] else "self-only frozen transfer"),
            roles=joined([*source["links"], *source["rules"]]),
            owner="handbook",
            reader="interventions",
            program_sha256=g["digest"],
            trace_sha256=transfer["outcomes"][k],
            pdf_pages=joined(source["pages"]),
            source_refs=g["program"]["proof"],
        )
    return result


def equipped(directory):
    control = paired(
        directory / "control17", directory / "control71", EQUIPMENT_CONTROL
    )
    final = paired(
        directory / "transfer17", directory / "transfer71", EQUIPMENT_TRANSFER
    )
    check(
        control["prior"] == final["prior"] == OFFER_TRANSFER
        and len(control["trials"]) == 6
        and control["trials"].items() <= final["trials"].items()
        and len(final["trials"]) == 38,
        "weapon drift",
    )
    graph = json.loads(verified(directory / "transfer17.gold", final["graph"]))["graph"]
    verified(directory / "transfer71.gold", final["graph"])
    nodes, _, source = evidence(graph)
    results = {}
    for k, node in nodes.items():
        if (
            not {
                "properties",
                "category",
                "damage",
                "mastery",
                "cost",
                "weight",
                "name",
            }
            <= node.keys()
        ):
            continue
        name = node["name"]
        trial = final["trials"][name]
        check(node["mastery"] == trial["mastery"], "wrong mastery")
        held = trial["selected"] == "held"
        results[k] = dict(
            id=k,
            name=name,
            kind="weapon",
            status="partial" if held else "constructed",
            reader="equipment",
            owner="action_attack",
            roles=joined([node["category"], node["mastery"]]),
            basis="base hit and availability refusal / "
            + ("control" if name in control["trials"] else "frozen transfer")
            + " / "
            + node["mastery"]
            + " / "
            + trial["selected"],
            related_capability="actor equipment",
            remaining=(
                {
                    "Graze": "miss damage from the attack ability",
                    "Topple": "Constitution save on hit and Prone on failure",
                }[node["mastery"]]
                if held
                else ""
            ),
            gap_family="selected mastery" if held else "",
            program_sha256=trial["program"],
            trace_sha256=trial["trace"],
            **source(k),
        )
    check(len(results) == 38, "equipment population")
    from evals.semantic_lifting.srd_effects.composition.reconcile.gear import audit

    results.update(audit(nodes, source))
    attack = dict(
        reader="equipment",
        status="partial",
        basis="ordinary weapon and damaging unarmed strikes",
        remaining="Unarmed grapple and shove choices, equipment changes and unsupported masteries",
        program_sha256=final["programs"]["action_attack"],
        trace_sha256=final["trace"],
    )
    return attack, results


def shared(result):
    """Index the actor baseline separately from any grant or item verdict."""
    root = HERE.parent / "foundations"
    pin = "61ba63839b73a51c0e7a7c341243609a9aaa6908e668315b8e11c3ac64cd68e9"
    hashes = verified(root / "shared/expected.sha256", pin).decode().splitlines()
    trace = {name: h for h, name in (line.split() for line in hashes)}["trace.json"]
    clauses = verified(
        root / "party/clauses.txt",
        "180022ad4cd8f0b5a6d022ce06e2fbfabec0e1194aff148cc7c1ccaffeb54f2f",
    ).decode().splitlines()
    direct = defaultdict(set)
    scope = set()
    for i, clause in enumerate(clauses, 1):
        if clause.startswith("all|"):
            scope.add(i)
            for ref in clause.split("|")[2].split():
                direct[ref].add(i)
    check(scope == set(range(2, 28)) | set(range(103, 122)), "shared scope")
    for key, row in result.items():
        refs = []
        if row["first_level_scope"]:
            refs.append("actor:2-27,103-121")
        refs.extend(f"source:{i}" for i in sorted(direct[key]))
        row["shared_proof"] = trace + "#" + "|".join(refs) if refs else ""


def binding(result):
    """Index the sealed twelve-actor observations, including inspection holds."""
    path = HERE.parent / "foundations/binding/receipt.json"
    pin = "b06a26299449753b12cffec9d92c90b1e88a0454e7de4276a727034e7d0f2d03"
    receipt = json.loads(verified(path, pin))
    refs = receipt["index"]
    check(set(refs) <= result.keys()
          and Counter(result[k]["kind"] for k in refs) == {"weapon": 4, "spell": 33}
          and sum(map(len, refs.values())) == 75, "binding population")
    for key, row in result.items():
        row["binding_proof"] = receipt["trace"] + "#" + "|".join(refs[key]) if key in refs else ""


def conditional(nodes, result):
    """Scope evidence only. Never change action or spell admission here."""
    root = HERE.parent / "foundations" / "conditional"
    pin = "58bf3806253efebacd55786090f6facabf9b076285b9f52816f8c189f79c0632"
    hashes = verified(root / "expected.sha256", pin).decode().splitlines()
    trace = {name: h for h, name in (line.split() for line in hashes)}["trace.json"]
    refs = {}
    for key, row in result.items():
        if row["kind"] == "weapon":
            light = "Light" in nodes[key]["properties"].split(", ")
            refs[key] = "light:99" if light else "excluded:99"
        elif row["kind"] == "spell" and row["first_level_scope"]:
            refs[key] = "header:28-32,122"
    refs["magic_initiate"] = "source:38"
    check(
        set(refs) <= result.keys()
        and Counter(refs.values()) == {
            "header:28-32,122": 84, "source:38": 1, "light:99": 8, "excluded:99": 30,
        },
        "conditional population",
    )
    for key, row in result.items():
        row["conditional_proof"] = trace + "#" + refs[key] if key in refs else ""


def first_level(nodes, result):
    """Index the first-level audit. A domain is not a grant or an execution verdict."""
    from semantic_lifting.first_level import (
        BACKGROUND, FEATS, GIANTS, INVOCATIONS, STYLES, lists, norm,
    )
    from semantic_lifting.first_level_actor import FEATURES, TRAITS

    origins = defaultdict(set)
    names = {}
    for key, row in result.items():
        if row["kind"] in ("action", "weapon", "gear"):
            origins[key].add("standard" if row["kind"] == "action" else "equipment review")
        if row["kind"] == "spell" and nodes[key].get("level") in (0, 1):
            name = norm(nodes[key]["name"])
            check(name not in names, "ambiguous spell")
            names[name] = key
    found = set()
    for (job, tier), pool in lists(nodes).items():
        for name in pool:
            key = names[name]
            check(nodes[key]["level"] == tier, "list tier")
            origins[key].add(job)
            found.add(key)
    check(set(names.values()) == found and len(found) == 84, "first-level list drift")
    for job, sources in FEATURES.items():
        for key in sources.split():
            origins[key].add(job)
    for kind, sources in TRAITS.items():
        for suffix in sources.split():
            origins[kind.lower() + "_" + suffix].add(kind)
    for role, keys in [
        ("background", BACKGROUND.values()),
        ("origin feat", FEATS.values()),
        ("Fighter", ["feat_" + k for k in STYLES]),
        ("Warlock", ["invocation_" + k for k in INVOCATIONS]),
        ("Goliath", ["goliath_" + k for k in GIANTS]),
        ("Gnome", ["gnome_forest", "gnome_rock"]),
        ("Cleric", nodes["cleric_divine_order"]["mechanics.options"]),
        ("Druid", nodes["druid_primal_order"]["mechanics.options"]),
    ]:
        for key in keys:
            origins[key].add(role)
    for key, row in result.items():
        row["first_level_scope"] = joined(origins[key])


def funding(result):
    """Record host evidence after construction. Never supply these judgments to it."""
    result["spell_speak_with_animals"]["basis"] = "communication replay and first level dual grants"
    for key, remaining in {
        "druid_druidic": "other Druidic mechanics",
        "fighter_second_wind": "",
        "fighter_second_wind_uses": "",
        "rage_entry": "manual Rage consequences and lifetime",
        "rage_uses": "",
        "ranger_favored_enemy": "Higher ranks and separate spell attack continuations outside this profile",
        "magic_initiate": "Other selections, feat replacement, higher tiers and other lists",
        "orc_adrenaline_rush": "",
    }.items():
        item = result[key]
        check(item["kind"] == "ability evidence", "missing grant evidence")
        item.update(
            reader="funding",
            status="held" if key in {"druid_druidic","rage_entry"} else "partial" if remaining else "constructed",
            basis="composition/foundations/capabilities",
            related_capability="level one funded actions",
            remaining=remaining,
        )


def render(
    graph,
    report,
    reviews,
    replay,
    study,
    aliases,
    areas,
    trial,
    motion,
    clouds,
    linked,
    observed,
    offers,
    equipment,
):
    now, old, closure, held = snapshots()
    original = read(TABLES / "spells.csv", "spell")
    nodes, extra, source = evidence(graph)
    check(
        {k for k, m in nodes.items() if m.get("kind") == "Spell"} == now.keys(),
        "Graph spell coverage",
    )
    qualified = list(linked.values())[-1]["qualified"]
    promoted, refused = replay["new"], replay["held"]
    check(
        replay["roots"] == len(now)
        and set(promoted) <= held
        and set(refused) <= held - promoted.keys()
        and set(reviews) <= held
        and set(areas["new"]) <= held - promoted.keys()
        and set(clouds["new"]) <= held - promoted.keys() - areas["new"].keys()
        and set(reviews)
        >= held
        - promoted.keys()
        - areas["new"].keys()
        - clouds["new"].keys()
        - qualified.keys()
        and all(set(v) == set(REVIEW) and all(v.values()) for v in reviews.values()),
        "incomplete reconciliation",
    )
    a, b = report["binding"]["stops"], report["detail"]["stops"]
    expanded = report["detail"]["expanded"]
    check(
        a.keys() == b.keys()
        and len(a) == 64
        and a.keys() <= held
        and len(expanded) == 6
        and set(expanded) <= held,
        "probe coverage",
    )
    check(now.keys().isdisjoint(extra), "duplicate category")
    result = {}
    for k, v in now.items():
        row = {
            f: v[f]
            for f in (
                "name",
                "status",
                "casting_modes",
                "timing_stop",
                "reader",
                "stop",
                "program_sha256",
                "trace_sha256",
                "remaining",
            )
        }
        row.update(
            id=k,
            roles=joined(
                f
                for f in (
                    "mechanics.action",
                    "mechanics.actions",
                    "mechanics.reaction",
                    "mechanics.activation_action",
                )
                if f in nodes[k]
            ),
            kind="spell",
            source_pages=v["pages"],
            basis="existing offline replay",
            **source(k),
        )
        if k in held:
            row.update(
                reviews.get(k, {}),
                basis="review + owner detail"
                if k in expanded
                else "review + area binding"
                if k in a
                else "review + prior probes",
                area_binding=a.get(k, ""),
                area_detail=b[k] if k in expanded else "",
                earlier_review=closure[k]["review"],
                planning_needs=closure[k]["planning_needs"],
                owner=old[k]["owner"],
                prior_obligation=v["remaining"],
                unresolved_references=old[k]["unresolved_references"],
            )
        row.update(
            {
                f: original[k][f]
                for f in ("level", "duration", "codes", "judgment", "needs")
            }
        )
        row.update(
            {
                f: old[k][f]
                for f in ("entry_stop", "full_stop", "clock_after", "capacity_after")
            }
        )
        if k in held:
            row["roles"] = joined(filter(None, [row["roles"], old[k]["scope"]]))
        # Preserve the historical area probes and earlier obligations.
        if k in promoted:
            proof = promoted[k]
            check(proof["accepted"] >= 3 and proof["refused"] >= 5, "behavior")
            row.update(
                status="constructed",
                reader="areas",
                stop="",
                basis="offline occurrence replay",
                gap_family="",
                remaining="",
                related_capability="",
                program_sha256=proof["program"],
                trace_sha256=proof["trace"],
            )
        if k in refused:
            ((reader, reason),) = refused[k].items()
            row.update(
                reader=reader.removeprefix("semantic_lifting."),
                stop=reason,
                basis="frozen occurrence transfer",
            )
        result[k] = row
    trials(result, study, aliases)
    # Apply the measured delta only after validating the entire historical cohort.
    for k, proof in areas["new"].items():
        check(
            result[k]["status"] == "held"
            and proof["accepted"] >= 10
            and proof["refused"] >= 20,
            "area promotion",
        )
        result[k].update(
            status="constructed",
            reader="areas",
            stop="",
            basis="offline area composition replay",
            gap_family="",
            remaining="",
            related_capability="",
            program_sha256=proof["program"],
            trace_sha256=proof["trace"],
        )
    area_trials(result, trial, motion)
    # Preserve all 259 earlier probes, including the two stationary controls.
    for k, proof in clouds["new"].items():
        check(
            result[k]["status"] == "held"
            and proof["accepted"] == 20
            and proof["refused"] == 39
            and proof["relabeled"] == 59,
            "moving area promotion",
        )
        result[k].update(
            status="constructed",
            reader="areas",
            stop="",
            basis="offline moving area replay",
            gap_family="",
            remaining="",
            related_capability="",
            program_sha256=proof["program"],
            trace_sha256=proof["trace"],
        )
    done = set()
    for stage, arm in linked.items():
        check(
            arm["roots"] == 339 and arm["records"] == 81 + len(arm["qualified"]),
            "linked denominator",
        )
        check(
            set(arm["new"]) == arm["qualified"].keys() - done
            and done <= arm["qualified"].keys(),
            "linked delta",
        )
        for k, reason in arm["held"].items():
            check(result[k]["status"] == "held" and reason, "transfer diagnostic")
            if interaction_stage(stage):
                # Carry forward the latest stop only. Full intermediate stops
                # are retained in the digest-checked public phase receipts.
                if stage != next(reversed(linked)):
                    continue
                reason = reason.split(" among ")[0]
            result[k]["basis"] += " | " + stage + " / " + reason
            if "routes" in arm:
                routes = arm["routes"][k]
                check(
                    set(routes) == {"hit", "grant", "light"} and all(routes.values()),
                    "routing probes",
                )
                result[k]["basis"] += " | probes " + ", ".join(
                    f"{name}={routes[name]}" for name in ("hit", "grant", "light")
                )
        for k, proof in arm["qualified"].items():
            check(
                proof == qualified[k]
                and proof["accepted"] >= 3
                and proof["refused"] >= 5,
                "missing event proof",
            )
            if k not in done:
                check(result[k]["status"] == "held", "unexpected promotion")
                result[k].update(
                    status="constructed",
                    basis="offline " + stage + " replay",
                    reader="subscriptions",
                    stop="",
                    gap_family="",
                    remaining="",
                    related_capability="",
                    program_sha256=proof["program"],
                    trace_sha256=proof["trace"],
                )
                if not result[k]["casting_modes"]:
                    check(
                        observed[k] and result[k]["timing_stop"],
                        "unverified timing recovery",
                    )
                    result[k].update(
                        casting_modes=observed[k],
                        timing_stop="",
                        unresolved_references="0",
                    )
                done.add(k)
    result.update(extra)
    check(not result.keys() & offers.keys(), "competing identity")
    result.update(offers)
    adjustments = interventions()
    check(not result.keys() & adjustments.keys(), "duplicate intervention")
    result.update(adjustments)
    activated(result)
    attack, weapons = equipment
    check(not result.keys() & weapons.keys(), "duplicate equipment")
    result["action_attack"].update(attack)
    result.update(weapons)
    standard(result)
    funding(result)
    first_level(nodes, result)
    shared(result)
    conditional(nodes, result)
    binding(result)
    check(all(r["source_refs"] for r in result.values()), "missing source reference")
    definitions(result, os.environ.get("SRD_DEFINITION_GOLD"))
    components(result, os.environ.get("SRD_COMPONENT_GOLD"))
    advancement(result)
    features(result, os.environ.get("SRD_FEATURE_GOLD"))
    previous = rank_axes(graph_composition(action_host(equipment_host(host_coverage(locators(result, os.environ.get("SRD_LOCATOR_GOLD")))))))
    current = rank_entry(previous, os.environ.get("SRD_ENTRY_GOLD"))
    capacities = rank_pools(current, os.environ.get("SRD_POOL_GOLD"))
    lists = rank_selection(capacities, os.environ.get("SRD_SELECTION_GOLD"))
    changes = rank_changes(lists, os.environ.get("SRD_CHANGE_GOLD"))
    branches = rank_branches(changes, os.environ.get("SRD_BRANCH_GOLD"))
    growth = rank_growth(branches, os.environ.get("SRD_GROWTH_GOLD"))
    saves = rank_training(growth, os.environ.get("SRD_TRAINING_GOLD"))
    limits = rank_allowances(saves, os.environ.get("SRD_ALLOWANCE_GOLD"))
    prior = rank_alternatives(rank_observations(rank_collections(rank_fixed(rank_free_changes(rank_roster(rank_joining(rank_mixed_history(rank_mixed_awards(rank_acquisition(rank_gain_history(rank_advances(rank_feat_choices(rank_grant_choices(rank_skills(rank_scores(rank_funding(limits)))))))))))))))))
    return encode(rank_option_revisions(rank_option_worker(rank_mastery_domains(rank_equipment_training(rank_windows(prior))))))


def definitions(result, path):
    """Consume only the exact reopened audit artifact. Never qualify a runtime action."""
    from semantic_lifting.gold_space import read_gold
    from semantic_lifting.reviewed import canonical, digest
    from evals.semantic_lifting.srd_effects.composition.foundations.definitions.projection import measure

    root = HERE.parent / "foundations/definitions"
    proof = json.loads(verified(root / "summary.json", DEFINITION_PROOF))
    check(path, "set SRD_DEFINITION_GOLD to the verified definitions projection")
    raw = verified(Path(path), proof["revision"])
    graph, _ = read_gold(raw, proof["revision"])
    families, members = measure(graph)
    check(Counter(families.values()) == proof["population"], "source population")
    check(digest(canonical(members)) == proof["assignments"], "assignment drift")
    check(len(result) == proof["stats"]["prior"]
          and len(families.keys() & result.keys()) == proof["stats"]["existing"],
          "historical overlap")
    check({k for k,r in result.items() if r["kind"].endswith(" evidence")} == members.keys(),
          "missing evidence assignments")
    citations = defaultdict(set)
    tables = defaultdict(set)
    components = defaultdict(set)
    for edge in graph.edges:
        k,p,v = edge["subject"],edge["predicate"],edge["object"]
        if p == "supported_by":
            citations[k].add(v)
        elif p == "uses_progression":
            tables[k].add(v)
        elif p == "evidence_for":
            components[v].add(k)
    for k,family in families.items():
        title = graph.nodes[k]["definition_witness"]
        if k not in result:
            result[k] = dict(
                id=k, name=title["title"], kind=family, status="unassessed",
                reader="definitions", basis="source witness only",
                remaining="component coverage, execution and live proof",
                source_refs=joined(citations[k]), pdf_pages=str(title["page"]),
            )
        result[k].update(
            source_family=family, source_title=title["title"],
            source_location=f'{title["page"]}@{title["x"]},{title["y"]}',
        )
    for k,row in result.items():
        owner,basis = members.get(k, ("",""))
        check(not owner or owner in result, "orphan evidence")
        row.update(definition_owner=owner, ownership_basis=basis,
                   evidence_members=joined(components[k]), progression_table=joined(tables[k]))
        check(row["source_refs"],"missing citation")
    return result


def components(result, path):
    """Index all graph relationships without inferring grants from references."""
    from semantic_lifting.gold_space import read_gold
    from semantic_lifting.reviewed import canonical, digest
    from evals.semantic_lifting.srd_effects.composition.foundations.components.components import (
        location, measure, page_index,
    )

    root = HERE.parent / "foundations/components"
    proof = json.loads(verified(root / "summary.json", COMPONENT_PROOF))
    check(path, "set SRD_COMPONENT_GOLD to the verified component projection")
    graph, _ = read_gold(verified(Path(path), proof["revision"]), proof["revision"])
    grouped = measure(graph)
    check(digest(canonical(grouped)) == proof["assignments"], "component drift")
    check(len(graph.nodes.keys() & result.keys()) == proof["indexed"]
          and len(result.keys() - graph.nodes.keys()) == proof["outside"]
          and len(grouped.keys() - result.keys()) == proof["new_components"],
          "component index drift")
    check(Counter(v["type"] for k, v in graph.nodes.items() if k not in result)
          == proof["new_records"], "record coverage")
    sources = {v["definition_witness"]["source"] for v in graph.nodes.values()
               if "definition_witness" in v}
    check(len(sources) == 1, "different component sources")
    pages = page_index(graph, sources.pop())
    related = defaultdict(set)
    concepts = defaultdict(set)
    locations = defaultdict(set)
    cites = defaultdict(set)
    corrected = {}
    members = defaultdict(set)
    for e in graph.edges:
        k, p, v = e["subject"], e["predicate"], e["object"]
        if p == "supported_by":
            cites[k].add(v)
            continue
        if p == "located_by":
            locations[k].add(v)
            continue
        if p == "uses_concept":
            concepts[k].add(v)
            continue
        if p == "evidence_for":
            members[v].add(k)
            if "previous_owner" in e:
                check(result[k]["definition_owner"] == e["previous_owner"], "prior owner")
                corrected[k] = e["previous_owner"]
                result[k].update(definition_owner=v, ownership_basis=e["basis"])
        related[k].add(p + "=" + v)
    check(len(corrected) == proof["corrected"], "missing correction")
    for k, node in graph.nodes.items():
        marks = grouped.get(k, [])
        if k not in result:
            check(cites[k] or node["type"] == "Concept", "unsupported graph rule")
            result[k] = dict(
                id=k, name=" / ".join(m["title"] for m in marks) or k.replace("_", " "),
                kind="creature component" if marks else "supporting record",
                status="unassessed", reader="components", first_level_scope="",
                basis="printed component" if marks else "graph identity only",
                remaining="mechanical obligations, execution and live proof",
                source_refs=joined(cites[k]) or "gold:" + proof["revision"] + "#" + k,
                pdf_pages=joined(pages[k]),
            )
        result[k].update(
            graph_record=node["type"],
            component_owner=marks[0]["owner"] if marks else "",
            printed_components=joined(location(m) + " " + m["section"] + " " + m["title"]
                                      for m in marks),
            component_state=("bundled" if len(marks) > 1 else "individual") if marks else "",
            previous_owner=corrected.get(k, ""),
            evidence_members=joined(members[k]),
            related_records=joined(related[k]), concept_refs=joined(concepts[k]),
            locator_refs=joined(locations[k]),
        )
    shared({k: r for k, r in result.items() if r.get("reader") == "components"})
    return result


ADVANCEMENT_PROOF = "38ed8f7a7fed51921cefde78539aacd21b2a14067c880b1665c563e68d2f4417"


def advancement(result):
    """Link the reviewed, reproducible table receipt without publishing raw cells."""
    path = HERE.parent / "foundations/advancement/summary.json"
    proof = json.loads(verified(path, ADVANCEMENT_PROOF))
    tables = proof["measurements"]
    expected = {key for key, info in tables.items() if info["axis"] == "class"}
    check({r["progression_table"] for r in result.values() if r.get("source_family") == "class"}
          == expected and tables.keys() <= result.keys(), "progression coverage")
    for key, info in tables.items():
        row = result[key]
        check(row["kind"] == "supporting record" and row["basis"] == "graph identity only",
              "progression conflict")
        row.update(
            roles="progression|" + info["axis"],
            basis="{ranks} ranks, {cells} verified cells, {absent} printed dashes".format(**info),
            remaining="grant eligibility, composition and live proof",
        )
    return result


FEATURE_PROOF = "16ba1df2617bada84c428c0ebf914cfa6ff3d66654bf8b1354b91cef08daa258"


def features(result, path):
    """Index every witnessed heading by owner and rank without granting the rule."""
    from semantic_lifting.gold_space import read_gold
    from evals.semantic_lifting.srd_effects.composition.foundations.class_features.boundaries import measure

    root = HERE.parent / "foundations/class_features"
    proof = json.loads(verified(root / "summary.json", FEATURE_PROOF))
    check(path, "set SRD_FEATURE_GOLD to the verified class feature projection")
    graph, _ = read_gold(verified(Path(path), proof["revision"]), proof["revision"])
    check(measure(graph) == proof["report"], "feature boundary drift")
    heads = {}
    ranks = defaultdict(list)
    for node in graph.nodes.values():
        if "feature_index" not in node:
            continue
        ix = node["feature_index"]
        heads.update(ix["headings"])
        for occurrence in ix["entries"]:
            for pos in occurrence["anchors"]:
                ranks[pos].append(str(occurrence["rank"]))
    for edge in graph.edges:
        if edge["predicate"] != "feature_evidence_for":
            continue
        pos = edge["anchor"]
        head = heads[pos]
        row = result[edge["subject"]]
        check(row.get("definition_owner", "") in ("", head["owner"]), "feature owner")
        row.update(feature_owner=head["owner"], feature_heading=head["title"],
                   feature_anchor=pos, feature_ranks="|".join(ranks[pos]))
    return result


LOCATOR_PROOF = "f45e38a10deea1edce96b73f2df17b116d4b450c23a967d93deb33f7836acbbc"


def locators(result, path):
    """Restore verified historical routes without altering direct rule support."""
    from semantic_lifting.gold_space import read_gold
    from semantic_lifting.reviewed import canonical, digest

    root = HERE.parent / "foundations/source_locators"
    proof = json.loads(verified(root / "summary.json", LOCATOR_PROOF))
    check(path, "set SRD_LOCATOR_GOLD to the verified locator projection")
    graph, _ = read_gold(verified(Path(path), proof["revision"]), proof["revision"])
    count = proof["stats"]["restored"]
    additions = graph.edges[-count:]
    check(digest(canonical(additions)) == proof["restored_hash"], "locator change")
    before = defaultdict(set)
    for edge in graph.edges[:-count]:
        if edge["predicate"] == "located_by":
            before[edge["subject"]].add(edge["object"])
    check(all(row.get("locator_refs", "") == joined(before[key])
              for key, row in result.items()), "prior locator mismatch")
    for edge in additions:
        k = edge["subject"]
        check(edge["predicate"] == "located_by" and edge["object"] not in before[k],
              "duplicate or active locator")
        before[k].add(edge["object"])
        result[k]["locator_refs"] = joined(before[k])
    check(sum(map(len, before.values())) == proof["stats"]["validated"], "locator count")
    return result


HOST_PROOF = "a1a00f8d3efa3043480d61f4fd217760f81d679a74994b191ee97da566feabe5"


def host_coverage(result):
    """Join observed host paths. Payment presence does not constitute a cast."""
    root = HERE.parent / "foundations/host_coverage"
    proof = json.loads(verified(root / "actual.json", HOST_PROOF))
    spells = {k for k, row in result.items() if row["kind"] == "spell"}
    shared = proof["offers"]
    funded = set(proof["funding"])
    check(len(spells) == 339 and shared.keys() <= spells and funded <= result.keys(),
          "host reference drift")
    check(shared.keys() == proof["commits"].keys() == proof["sources"].keys()
          == proof["proposals"].keys(), "host receipt scope")
    for k, row in result.items():
        row.update(buddy_route="", buddy_evidence="")
        if k not in spells:
            continue
        routes = []
        if k in shared:
            sources = proof["sources"][k]
            check(row["status"] == "constructed" and row["name"] == shared[k]["name"]
                  and sources and proof["commits"][k] and proof["proposals"][k]
                  and set(sources) <= {s for _, s, _ in shared[k]["checks"]},
                  "shared spell proof drift")
            routes.append("shared")
            row["buddy_evidence"] = "isolated save|" + joined(sources)
        if k in funded:
            routes.append("funding")
        row["buddy_route"] = joined(routes) or "outside sampled routes"
    return result


def equipment_host(result):
    """Attach observed drafts without conferring authority or changing offline status."""
    root = HERE.parent / "foundations/equipment_host"
    summary = json.loads(verified(root / "summary.json",
        "7417bc7c95d590f888688cc4088fc2f9cccca9a96999fc932dd143813b00e0ae"))
    proof = json.loads(verified(root / "results.json", summary["results"]))
    weapons = {k for k, r in result.items() if r["kind"] == "weapon"}
    gear = {k for k, r in result.items() if r["kind"] == "gear"}
    check(weapons == proof["weapons"].keys() and len(gear) == summary["stats"]["gear"],
          "equipment scope drift")
    check({k for k in gear if result[k]["status"] == "constructed"} == proof["restore"].keys()
          and {k for k in gear if result[k]["status"] == "partial"} == set(proof["light"]),
          "item eligibility drift")
    for key, attack in proof["weapons"].items():
        row = result[key]
        check(row["status"] in ("constructed", "partial")
              and (not attack["projected"] or row["status"] == "constructed"),
              "unsupported mastery")
        suffix = " projected" if attack["projected"] else " unprojected"
        row["buddy_route"] = joined(attack["modes"])
        row["buddy_evidence"] = "isolated hit, miss and undo|" + attack["property"] + suffix
    for key in gear:
        row = result[key]
        if key in proof["restore"]:
            row.update(buddy_route="administer|drink", buddy_evidence="isolated restore and undo")
        elif key in proof["light"]:
            row.update(buddy_route="light", buddy_evidence="definition only")
        else:
            row.update(buddy_route="outside item port", buddy_evidence="")
    return result


def action_host(result):
    """Index provider observations including transfer-only and negative results."""
    root = HERE.parent / "foundations/action_host"
    proof = json.loads(verified(root / "summary.json",
        "170311f82e9d634d3e01c81790ffd17a3a88c25fd1f246f798c215b739d9a5ff"))
    verified(root / "actual.json", proof["observations"])
    candidates = {k for k, r in result.items() if r["kind"] not in {"weapon", "gear", "spell"}
                  and (r["status"] in {"constructed", "partial"} or r.get("reader") == "funding")}
    check(candidates == proof["reconciliation"].keys(), "action host scope drift")
    labels = {"standard": "isolated forms", "offers": "owner commit",
              "activated": "activation", "interventions": "charge",
              "payment": "funding event", "spent": "pool debit", "selection": "selection event"}
    for key, evidence in proof["reconciliation"].items():
        row = result[key]
        scope = evidence.get("channel", row["reader"])
        check(set(evidence["observed"]) <= set(evidence["members"]), "unknown provider")
        if evidence["members"]:
            row["buddy_route"] = row["reader"] + "|" + joined(evidence["members"])
        else:
            row["buddy_route"] = "outside installed grants"
        if evidence["observed"]:
            row["buddy_evidence"] = labels[scope] + "|" + joined(evidence["observed"])
        else:
            row["buddy_evidence"] = ""
    return result


def rank_growth(result,path):
    """Link the eight basis witnesses and verify all twelve source joins."""
    from semantic_lifting.gold_space import read_gold
    from semantic_lifting.progression import compile_ranks
    from semantic_lifting.reviewed import canonical, digest

    base = HERE.parent / "foundations"
    proof = json.loads(verified(base / "rank_growth/summary.json",
          "ecb4bd8040b8d2287f0ffdfa3ded105f3237335b4fe923479f420715e9fc6651"))
    replay = json.loads(verified(base / "rank_growth_worker/summary.json",
          "14352fd4bd1dda47ddeb4db688cd7b31c373f475aecd5da164dd940d24e01a71"))
    check(path,"set SRD_GROWTH_GOLD to the verified local growth projection")
    graph,_ = read_gold(verified(Path(path),proof["revision"]),proof["revision"])
    program = compile_ranks(graph)
    check(proof["program"]==replay["program"]==digest(canonical(program))
          and proof["trace"]==replay["trace"], "growth mismatch")
    refs=set()
    for edge in graph.edges:
        if edge["predicate"]=="growth_basis":
            row=result[edge["object"]]
            check(not row.get("related_capability") and row["status"]=="unassessed","growth collision")
            row["related_capability"]="growth replay / "+edge["role"]
            refs.add(edge["object"])
        if edge["predicate"]=="growth_terms":
            refs.update(edge[k] for k in ("subject","object","source"))
    check(len(refs)==44 and refs<=result.keys()
          and len(program["ports"]["progression"]["growth"]["sources"])==12,"growth scope")
    return rank_options(result,program)



def rank_option_revisions(result):
    """A valid proposed exchange never establishes an event or grants a cast."""
    root = HERE.parent / "foundations"
    previous = json.loads(verified(root / "rank_option_worker/summary.json",
        "df77cfb46a80ee0c228f775807910d2ebfd8efe33b0ebf518386ee2a85894742"))
    run = json.loads(verified(root / "rank_option_revisions/summary.json",
        "d39ce09eee2f4b241006b240d1da8571369a249d750340cd9edb4b1452494531"))
    check(sha256(encode(result).encode()).hexdigest() ==
          "c95f4d78c7bf3d4aec102dfbcc1536f7cc5a4fc54c58a3b60a2e30774c8e99c5", "retained baseline")
    check(run["legacy"] == previous["trace"] and run["stats"] == dict(
        prior=174, ranks=40, members=360, advances=38, refreshes=40, growth=4,
        mixed=380, allowed=1044, over=1966, refused=1396), "retained comparisons")
    for key in ("cleric_thaumaturge", "druid_magician", "cleric_cantrip_replace", "druid_cantrip_replace"):
        row = result[key]
        row["related_capability"] = " | ".join(filter(None, (
            row["related_capability"], "retained allowance verified across rank and refresh proposals")))
    return rank_casting(result)


def rank_casting(result):
    """Class totals qualify comparisons, never an individual cast."""
    root = HERE.parent / "foundations"
    run = json.loads(verified(root / "rank_casting/summary.json",
        "51c54d661a693f669efb3486e2d5a2bba6e02c3f49b9ee8a20ce7d4d640aa563"))
    check(sha256(encode(result).encode()).hexdigest() ==
          "60b7b8f932d85b4cad8c5f02b0db6b40597875e8f0c174feacb3f010d42aeed4", "casting baseline")
    check(run["stats"] == dict(owners=8, transfer=6, ranks=240, pairs=25080,
          members=875, scores=4800, refused=28, prior=174)
          and run["selection"]["headers"] == 339, "casting comparison")
    keys = set(run["sources"])
    check(len(keys) == len(run["sources"]) == 36 and keys <= result.keys(), "casting sources")
    for key in keys:
        row = result[key]
        row["related_capability"] = " | ".join(filter(None, (
            row["related_capability"], "ordinary class casting values / base attack and save DC compiled")))
    return rank_casting_worker(result)


def rank_casting_worker(result):
    """Record observed worker parity separately from cast permissions."""
    root = HERE.parent / "foundations"
    run = json.loads(verified(root / "rank_casting_worker/summary.json",
        "17e5c125b954b8254a3fbfa58e7c04b85f12fde1639b138cd61804a940c4d8b2"))
    definition = json.loads(verified(root / "rank_casting/summary.json",
        "51c54d661a693f669efb3486e2d5a2bba6e02c3f49b9ee8a20ce7d4d640aa563"))
    previous = json.loads((root / "rank_option_revisions/summary.json").read_bytes())
    check(sha256(encode(result).encode()).hexdigest() ==
          "92a04c5accc963e5308fe9babab6675d67323e4ed5c392ebab63dd0295029c18", "casting worker baseline")
    check(run["legacy"] == previous["trace"] and run["program"] == definition["program"]
          and run["trace"] == definition["trace"] and run["stats"] == dict(
          owners=8, transfer=6, ranks=240, pairs=25080, members=875,
          scores=4800, partial=65, refused=18, prior=174, upgrades=1), "casting worker mismatch")
    for key in definition["sources"]:
        row = result[key]
        row["related_capability"] += " | base casting values verified in the installed rank worker"
    return rank_casting_sources(result)


def rank_casting_sources(result):
    """Show eligible class ranks with and without grants. Never admit a cast."""
    root = HERE.parent / "foundations"
    run = json.loads(verified(root / "rank_casting_sources/summary.json",
        "a3b2af034bf7ecaf3f21bababb953b94d0fa15c8a99435fd8c970b9168bcccbf"))
    previous = json.loads(verified(root / "rank_casting_worker/summary.json",
        "17e5c125b954b8254a3fbfa58e7c04b85f12fde1639b138cd61804a940c4d8b2"))
    definition = json.loads(verified(root / "rank_casting/summary.json",
        "51c54d661a693f669efb3486e2d5a2bba6e02c3f49b9ee8a20ce7d4d640aa563"))
    check(sha256(encode(result).encode()).hexdigest() ==
          "724b43815f2fca36016e6b194f780ea1e875ba38a3e34f6080a48bf737800507", "class source baseline")
    check(run["legacy"] == previous["trace"] and run["menu"] == definition["items"]
          and run["stats"] == dict(actions=45, beyond=276, book=342, existing=1454,
          held=140, higher=428, missing=478, outside=4840, owners=8, pairs=7200,
          qualified=1932, ranks=160, refused=2370, separate=9, transfer=6,
          prior=174, members=875), "class source mismatch")
    check(len(run["by_action"]) == 45, "installed actions")
    for key, profiles in run["by_action"].items():
        row = result[key]
        check(row["kind"] == "spell", "source record")
        facts = []
        for field, label in (("existing", "eligible with grant"), ("missing", "eligible without grant"),
                             ("beyond", "grant outside eligibility")):
            detail = [f"{k} {v[field]}" for k, v in sorted(profiles.items()) if field in v]
            if detail:
                facts.append(label + " (" + ", ".join(detail) + ")")
        if key in run["separate"]:
            facts.append(f"independent grants {run['separate'][key]}")
        row["related_capability"] += " | ordinary class rank counts / " + " / ".join(facts)
    return rank_membership(result)


def rank_membership(result):
    """Membership needs an observation. It never proves payment or execution."""
    root = HERE.parent / "foundations"
    run = json.loads(verified(root / "rank_membership/summary.json",
        "dbe6c2aeb7e65395985de4a290b634c5cd6ba137304985491e7cb71c1b49d45c"))
    previous = json.loads(verified(root / "rank_casting_sources/summary.json",
        "a3b2af034bf7ecaf3f21bababb953b94d0fa15c8a99435fd8c970b9168bcccbf"))
    check(sha256(encode(result).encode()).hexdigest() ==
          "6ba2297197fb967442fe2986ff9264d63151e7ba0a520d4bdca3e581cf876a57", "membership baseline")
    check(run["legacy"] == previous["trace"] and run["stats"] == previous["stats"] | dict(
        full_menu=54240, observed=12508, unobserved=12508, missing_score=12508,
        without_book=2758, mixed=1064, corrected=276, legacy_covered=1454,
        excluded=5268), "membership mismatch")
    spells = {k for k,v in result.items() if v["kind"]=="spell"}
    check(len(spells)==339 and previous["by_action"].keys()<=spells,"membership population")
    for key in spells:
        row = result[key]
        row["related_capability"] += " | observed membership checked across 160 class levels"
        if key in previous["by_action"]:
            counts = Counter()
            for item in previous["by_action"][key].values():
                counts.update(item)
            row["related_capability"] += (
                f" / eligible with evidence {counts['existing']+counts['missing']}"
                f" / prior gaps covered {counts['missing']} / excluded matches refused {counts['beyond']}")
    return rank_account_worker(result)


def rank_account_worker(result):
    """Witness account terms without crediting a live transaction."""
    root = HERE.parent / "foundations"
    definition = json.loads(verified(root / "rank_accounts/summary.json",
        "0378d37fe5b9311b93758d01a2779d9a02b8ec17e64a44320090107bc4802bb8"))
    run = json.loads(verified(root / "rank_account_worker/summary.json",
        "000da0a87f9af78fe7f1e521649dcf0c6a8ced080ed1840662af2ca974b182e7"))
    check(sha256(encode(result).encode()).hexdigest() ==
          "8f9c6ad4b74edba89ffd35c7a7313457fc54d6892b66c30d227e1a75d2d07a46", "account baseline")
    stats = run["stats"]
    check(all(run[k] == definition[k] for k in ("program", "trace", "by_action"))
          and run["capacity"] == definition["legacy"]
          and stats["unrelated"] == stats["independent"] == 19525
          and stats["restores"] == 39050 and stats["prior"] == 174
          and sum(run["by_action"].values()) == stats["eligible"] == 64, "account drift")
    for key in definition["sources"]:
        result[key]["related_capability"] += " | independent account verified / capacity and recovery"
    for key, count in run["by_action"].items():
        check(result[key]["kind"] == "spell", "account action")
        result[key]["related_capability"] += f" | independent account verified / eligible ranks {count}"
    return rank_mixed_casting(result)


def rank_mixed_casting(result):
    """Keep source qualification and potential funding separate from execution."""
    root = HERE.parent / "foundations"
    prior = json.loads(verified(root / "rank_account_worker/summary.json",
        "000da0a87f9af78fe7f1e521649dcf0c6a8ced080ed1840662af2ca974b182e7"))
    run = json.loads(verified(root / "rank_mixed_casting/summary.json",
        "0e202e4c440f97c96ecc5f5a595a7905481e84e00e39fa951647163e59ba6017"))
    check(sha256(encode(result).encode()).hexdigest() ==
          "e34110e7bfec594b32c504c4f23099f90166bd833356a17e85070310381ad15a", "mixed baseline")
    stats = run["stats"]
    check(run["legacy"] == prior["trace"] and prior["stats"].items() <= stats.items()
          and stats["ordered"] == 12 * 11 * 190 and len(run["by_action"]) == 45
          and stats["control"] == 2 and stats["owner_checks"] == stats["qualified"]
          and stats["coordinates"] == 45 * 8 * 11 * 190 * 2, "mixed source drift")
    for key, row in run["by_action"].items():
        check(result[key]["kind"] == "spell" and row["qualified"] + row["blocked"]
              == row.get("legacy_allow", 0) + row["legacy_hold"] + row["no_schedule"]
              == 8 * 11 * 190 * 2 and row.get("same_tier", 0) <= row.get("both", 0)
              <= row["qualified"], "mixed source totals")
        result[key]["related_capability"] += (
            f" | mixed source probes / eligible {row['qualified']}, "
            f"permission held {row['permission_gap']}, "
            f"outside menu allowed {row.get('early', 0)}, "
            f"two payers {row.get('both', 0)}, same tier {row.get('same_tier', 0)}, "
            f"schedule held {row.get('unresolved', 0)}")
    return rank_payments(result)


def rank_payments(result):
    """Record the verified exchange terms separately from actual payments."""
    root = HERE.parent / "foundations"
    prior = json.loads(verified(root / "rank_mixed_casting/summary.json",
        "0e202e4c440f97c96ecc5f5a595a7905481e84e00e39fa951647163e59ba6017"))
    run = json.loads(verified(root / "rank_payments/summary.json",
        "a37567c351b6aa2d54faba7ab1027be6b0012b905b5a5735dca634bb41db431a"))
    check(sha256(encode(result).encode()).hexdigest() ==
          "0075d0fcf8096b921fd4fc781a6e9ebda1c9cf72ea404094f2a3290725e316ec", "payment baseline")
    stats = run["stats"]
    check(run["legacy"] == prior["trace"] and prior["stats"].items() <= stats.items()
          and stats["two_way"] == stats["directions"] == 2
          and sum(run["by_action"].values()) == sum(run["sources"].values()) == 22888
          and len(run["by_action"]) == 30 and sum(run["same"].values()) == 12708, "payment totals")
    for key, count in run["by_action"].items():
        earlier = prior["by_action"][key]
        check(earlier["alternative"] == count and earlier["same_tier"] == run["same"][key],
              "payment observations")
        result[key]["related_capability"] += " | directed payment terms compiled"
    return rank_payment_worker(result)


def rank_payment_worker(result):
    """Alternatives verified by the worker. No live payment was made."""
    root = HERE.parent / "foundations"
    prior = json.loads(verified(root / "rank_payments/summary.json",
        "a37567c351b6aa2d54faba7ab1027be6b0012b905b5a5735dca634bb41db431a"))
    run = json.loads(verified(root / "rank_payment_worker/summary.json",
        "1470d7f97787d11bb5ae6ae45238091f0fa0c9c7f92d91e1f13b779c9d1731bd"))
    check(sha256(encode(result).encode()).hexdigest() ==
          "5f3be22673fe98ef4a1a47c5307d87e0a3b2c6f60126d8566cd298a5ef3d243e", "payment reader baseline")
    stats = run["stats"]
    check(all(run[k] == prior[k] for k in ("by_action", "same", "program", "legacy"))
          and prior["stats"].items() <= stats.items()
          and stats["sources_checked"] == stats["coordinates"]
          and stats["qualified_payments"] + stats["held_payments"] + stats["free_options"] == stats["qualified"]
          and stats["same_tier_pairs"] == stats["ambiguous"]
          and stats["held_payments"] == stats["held_schedule"], "payment reader parity")
    for key in run["by_action"]:
        result[key]["related_capability"] += " | distinct payer options verified offline"
    return rank_attunement(result)


def rank_attunement(result):
    """Header evidence is independent of character eligibility and active use."""
    root = HERE.parent / "foundations/rank_attunement"
    audit = json.loads(verified(root / "summary.json", "9d8821813af70101c022025cd953879f694fc25e9d10cd65b5af6f338903dbb8"))
    verified(root / "reader.py", audit["reader"])
    check(sha256(encode(result).encode()).hexdigest() ==
          "bb822d351b9021ea2bb387f5831b4b53db79e1deb719291185dc4a3becbc71d5", "item baseline")
    restricted = set(audit["restricted"])
    counts = Counter()
    for key, row in result.items():
        if row["source_family"] != "magic item":
            continue
        if key in restricted:
            label = "restricted attunement"
        elif "magic_item_attunement" in row["concept_refs"].split("|"):
            label = "attunement required"
        else:
            label = "no attunement in heading"
        counts[label] += 1
        row["related_capability"] += " | printed item / " + label
    stats = audit["stats"]
    check(counts == {"restricted attunement": stats["restricted"],
                     "attunement required": stats["required"],
                     "no attunement in heading": stats["unrestricted"]}
          and len(restricted) == stats["restricted"] and not stats["held"]
          and sum(counts.values()) == stats["headings"] == 258, "item evidence")
    return rank_qualification(result, restricted)


def rank_qualification(result, restricted):
    """Tag compiled evidence only. Qualification alone cannot grant benefits."""
    root = HERE.parent / "foundations/rank_qualification"
    run = json.loads(verified(root / "summary.json", "426d9c6253f28806844aaf53fa64969e8953420ff45ecb53f2a11a1376f626d4"))
    verified(root / "overlay.py", run["freeze"]["overlay"])
    verified(HERE.parents[4] / "semantic_lifting/rank_qualification.py", run["freeze"]["compiler"])
    check(sha256(encode(result).encode()).hexdigest() ==
          "5b211a6eae318530d5a78af7c018d204aa31dad09b8aa88be3e6296745a8ec58", "recipient baseline")
    stats = run["stats"]
    check(len(restricted) == stats["restricted"] == 21
          and stats["transfer"] + len(run["controls"]) == stats["headers"] == 258
          and stats["class_groups"] + stats["spell_sources"] + stats["alternatives"] == len(restricted),
          "recipient coverage")
    for key in restricted:
        result[key]["related_capability"] += " | recipient alternatives compiled"
    return rank_recipients(result, restricted, run)


def rank_recipients(result, restricted, compiled):
    root = HERE.parent / "foundations/rank_qualification_worker"
    proof = json.loads(verified(root / "summary.json", "64cd518b5c3797ed6dd720489ff9953dcc9254d839168bf57215fea22a627c54"))
    check(sha256(encode(result).encode()).hexdigest() ==
          "db68e661e8d504bd1be18dc2ecc108f12c9d657632832b5d0d97336a9715fc64", "recipient worker baseline")
    stats = proof["stats"]
    check(proof["program"] == compiled["program"]
          and stats["headers"] == compiled["stats"]["headers"]
          and stats["prior"] == 174 and stats["parity"] == 20
          and stats["transfer"] == 253 and stats["invalid"] == 10
          and stats["unknown"] and stats["excluded"] and stats["competing"] and stats["positive"],
          "worker comparison")
    for key in restricted:
        result[key]["related_capability"] += " | recipient evidence verified offline"
    return rank_capacity(result)


def rank_capacity(result):
    """Attach capacity evidence without treating empty space as an active bond."""
    root = HERE.parent / "foundations"
    compiled = json.loads(verified(root / "rank_instance_limits/summary.json",
        "69269650accd2403bb7f4a8444b044ccc5b6b985e724bc4c7037885ef5cd733b"))
    verified(root / "rank_instance_limits/overlay.py", compiled["freeze"]["overlay"])
    verified(HERE.parents[4] / "semantic_lifting/rank_instance_limits.py", compiled["freeze"]["compiler"])
    replay = json.loads(verified(root / "rank_instance_worker/summary.json",
        "beff38b07c103a0983abd2e41f4fd41d55aa7e3c63ac3a3a1c9db60ec9c11ab9"))
    check(sha256(encode(result).encode()).hexdigest() ==
          "74f44f06bb76213cf8eefbc977c2d23d8a99109384d9e7655197c33e09add3f5", "capacity baseline")
    required = {k for k, row in result.items() if row["source_family"] == "magic item"
                and "magic_item_attunement" in row["concept_refs"].split("|")}
    stats = replay["stats"]
    check(replay["program"] == compiled["program"]
          and len(required) == stats["bindings"] == 140
          and all(stats[k] == compiled["stats"][k] for k in ("headers","bindings","prior","transfer","omitted"))
          and replay["single_tracks"] == 240 and replay["duplicate_probes"] == replay["raised"]
          and stats["mixed"] == 25080 and replay["raised"] == 616 and stats["pending"] == 8
          and stats["copies"] == stats["occupied"] == 2 * len(required), "capacity evidence")
    for key in required:
        result[key]["related_capability"] += " | instance capacity verified offline"
    return rank_instance_events(result, required)


def rank_instance_events(result, required):
    """Only the already verified population can carry this offline proof."""
    root = HERE.parent / "foundations"
    compiled = json.loads(verified(root / "rank_instance_lifecycle/summary.json",
        "7a98500645d633af71b275ad8636ace6620efb8efa4c828255149a256ec247e8"))
    verified(root / "rank_instance_lifecycle/overlay.py", compiled["freeze"]["overlay"])
    verified(HERE.parents[4] / "semantic_lifting/rank_instance_lifecycle.py", compiled["freeze"]["compiler"])
    replay = json.loads(verified(root / "rank_instance_events/summary.json",
        "97480dd0ce3d454cbfff14b53810cdac6fdbe3a9860b4eb08a960eadcd3fa8ba"))
    check(sha256(encode(result).encode()).hexdigest() ==
          "7e95559a66f262d90c7e61b6168dc3da23e13cb42df57a0951a1327c011fd075", "instance baseline")
    stats, counts = replay["stats"], replay["counts"]
    check(replay["program"] == compiled["program"] and compiled["stats"]["endings"] == 5
          and required == {k for k,v in result.items() if v["source_family"] == "magic item"
                           and "magic_item_attunement" in v["concept_refs"].split("|")}
          and len(required) == stats["bindings"] == stats["begins"] == stats["releases"] == 140
          and all(stats[k] == compiled["stats"][k] for k in ("headers","bindings","prior","transfer","omitted"))
          and all(counts["exit_"+k] == 140 for k in ("death","replace","release","separation"))
          and counts["exit_prerequisite"] == 21 and stats["exits"] == 581 and stats["unknown"] == 882,
          "instance evidence")
    for key in required:
        result[key]["related_capability"] += " | focused interval and exits verified offline"
    return rank_inventory_identity(result)


def rank_inventory_identity(result):
    """A synthetic start cannot close a live binding gap."""
    root = HERE.parent / "foundations/rank_inventory_identity"
    proof = json.loads(verified(root / "summary.json",
        "b6de732da594b2cd7bfc13415478abc8263fd2da95a0df2183834eedde3064cd"))
    verified(root / "host.py", proof["probe"])
    check(sha256(encode(result).encode()).hexdigest() == proof["catalog"], "inventory baseline")
    rows = {k for k,v in result.items() if v["source_family"] == "magic item"}
    required = {k for k in rows if "magic_item_attunement" in result[k]["concept_refs"].split("|")}
    stats = proof["stats"]
    check(len(rows) == stats["unsupported"] == stats["headers"] == 258
          and stats["installed"] == 43 and proof["installed_overlap"] == []
          and len(required) == stats["bindings"] == stats["assisted"] == 140
          and required == {k for k,v in result.items() if v["related_capability"].endswith(" | focused interval and exits verified offline")}
          and stats["refusals"] == sum(proof["counts"].values()) == 6450,
          "inventory evidence")
    for key in required:
        result[key]["related_capability"] += " | live copy binding absent"
    return rank_reviewed_copies(result)


def rank_reviewed_copies(result):
    """Identify the individual without claiming active use or a complete character."""
    root = HERE.parent / "foundations/rank_reviewed_copies"
    proof = json.loads(verified(root / "summary.json",
        "38cffac7f60966b37aec93d02cccd645a4aa714e42c68872646aaab2ddf5231f"))
    verified(root / "host.py", proof["probe"])
    verified(root / "study.py", proof["runner"])
    check(sha256(encode(result).encode()).hexdigest() == proof["catalog"], "review baseline")
    rows = {k for k,v in result.items() if v["source_family"] == "magic item"}
    witnesses = proof["witnesses"]
    stats = proof["stats"]
    check(len(rows) == stats["headers"] == stats["twins"] == stats["handoffs"] == 258
          and stats["refusals"] == 13 * len(rows)
          and witnesses.keys() == {k for k in rows if "restricted attunement" in result[k]["related_capability"]}
          and sum(witnesses.values()) == stats["matches"] == 40
          and stats["matches"] + stats["unknown"] == len(witnesses) * stats["profiles"] == 252
          and proof["release"] == "5cb6e10bb8faeea37885a32bde86387deb74e075d0cb238cab90bbe4b63805db",
          "review evidence")
    for key in rows:
        row = result[key]
        label = row["related_capability"].removesuffix(" | live copy binding absent")
        label += " | reviewed copy verified"
        if key in witnesses:
            label += f" | printed class matches {witnesses[key]}/12 offline"
        row["related_capability"] = label + " | benefits held"
    return rank_existing_copies(result)


def rank_existing_copies(result):
    """Require exact active-set evidence without promoting any benefit."""
    root = HERE.parent / "foundations/rank_existing_copies"
    before = json.loads(verified(root / "baseline.json",
        "48ad37ecc59e3c661187b254e4297a92fd3d9e19c3ffc2d78710a4e2ae6ade28"))
    after = json.loads(verified(root / "summary.json",
        "955ed67dce27224699e7298f33573c122b363205a8f95ae991dcef20df1b27b1"))
    verified(root / "study.py", after["runner"])
    check(sha256(encode(result).encode()).hexdigest() == before["catalog"] == after["catalog"],
          "existing copy baseline")
    required = {k for k,v in result.items() if v["source_family"] == "magic item"
                and "magic_item_attunement" in v["concept_refs"].split("|")}
    a, b = before["stats"], after["stats"]
    check(before["runner"] == after["runner"] and before["tree"] != after["tree"]
          and before["controls"] == after["controls"] and set(after["controls"]) <= required
          and len(required) == b["requirements"] == b["distinct"] == b["incomplete"] == b["exits"] == 140
          and b["controls"] + b["transfer"] == len(required)
          and a["admitted"] == b["prevented"] == b["conflicts"] == len(required) * (len(required)-1)
          and a | {"prevented": b["prevented"]} == b | {"admitted": a["admitted"]},
          "existing copy comparison")
    for key in required:
        result[key]["related_capability"] += " | conflicting active copies held offline"
    return rank_active_items(result)


def rank_active_items(result):
    """Compare observed copies without assuming that the inventory is complete."""
    root = HERE.parent / "foundations/rank_active_items"
    proof = json.loads(verified(root / "summary.json",
        "1eaeaddf0788accadfeca42819f8dc9d077b610b5cdcc7b939c29bd303efdf42"))
    for name in ("study.py", "host.py"):
        verified(root / name, proof["inputs"][name])
    check(sha256(encode(result).encode()).hexdigest() == proof["catalog"], "active item baseline")
    rows = {k for k,v in result.items() if v["source_family"] == "magic item"}
    required = {k for k in rows if "magic_item_attunement" in result[k]["concept_refs"].split("|")}
    stats = proof["stats"]
    cases = ("absent explicit_empty active repeated full conflict extra pending unknowns "
             "distinct extra_full extra_copy").split()
    check(len(rows) == stats["headers"] == stats["controls"] + stats["transfer"] == 258
          and len(required) == stats["requirements"] == 140
          and all(stats[k] == len(required) for k in cases)
          and stats["stale"] == 16 * len(required)
          and stats["parity"] == len(cases) * len(required), "active item evidence")
    for key in required:
        result[key]["related_capability"] += " | observed capacity compared across readers"
    return rank_observed_intervals(result)


def rank_observed_intervals(result):
    """Distinguish printed qualification from the unsupported sources of a bond."""
    root = HERE.parent / "foundations/rank_observed_intervals"
    proof = json.loads(verified(root / "summary.json",
        "cb2c3cee759410c9d4c9c0f785555aceb490f70a3d41ab7eb50c616200f5017e"))
    for name in ("study.py", "host.py"):
        verified(root / name, proof["inputs"][name])
    check(sha256(encode(result).encode()).hexdigest() == proof["catalog"], "interval baseline")
    rows = {k for k,v in result.items() if v["source_family"] == "magic item"}
    required = {k for k in rows if "magic_item_attunement" in result[k]["concept_refs"].split("|")}
    missing = set(proof["unsupported"])
    stats = proof["stats"]
    check(len(rows) == stats["headers"] == stats["controls"] + stats["transfer"] == 258
          and len(required) == stats["requirements"] == 140
          and missing < required and len(missing) == 8
          and len(required - missing) == stats["begin"] == stats["retained"] == stats["released"]
          and stats["stale"] == 8 * len(required)
          and stats["exits"] == stats["released"] + 3 * len(required)
          and stats["parity"] == 15 * len(required) == sum(
              stats[k] for k in ("begin","retained","blocked","unknown","exits")), "observed interval evidence")
    for key in required:
        result[key]["related_capability"] += (
            " | focused interval needs more than class evidence" if key in missing
            else " | focused interval verified offline with reviewed copy")
    return rank_earned_recipients(result)


def rank_earned_recipients(result):
    """Only annotate the remaining selectors. This proves no benefit or saved state."""
    root = HERE.parent / "foundations/rank_earned_recipients"
    proof = json.loads(verified(root / "summary.json",
        "a56ef8e30e14fe621632822edcc2d8fc70a4049c6da426fe4730592afcefcaee"))
    for name in ("study.py", "host.py"):
        verified(root / name, proof["inputs"][name])
    check(sha256(encode(result).encode()).hexdigest() == proof["catalog"], "earned recipient baseline")
    unresolved = {k for k,v in result.items() if v["source_family"] == "magic item"
                  and v["related_capability"].endswith("focused interval needs more than class evidence")}
    witnesses = proof["witnesses"]
    stats = proof["stats"]
    check(unresolved == witnesses.keys() and len(unresolved) == stats["gained"] == 8
          and stats["links"] == 47 and len(set(proof["sources"])) == stats["sources"] == 10
          and stats["requirements"] + stats["omissions"] == stats["headers"] == 258
          and stats["requirements"] == 140 and stats["prior"] == 174
          and stats["parity"] == 140 + stats["links"] * 7
          and list(witnesses.values()).count("spell_source") == 7
          and list(witnesses.values()).count("active_bond") == 1, "recipient population")
    for key, role in witnesses.items():
        result[key]["related_capability"] += (
            " | earned feature spell qualifies offline" if role == "spell_source"
            else " | independent active item qualifies offline")
    return rank_bond_replay(result)


def rank_bond_replay(result):
    """Reproduced decisions are evidence only, never a persisted benefit."""
    root = HERE.parent / "foundations/rank_bond_replay"
    proof = json.loads(verified(root / "summary.json",
        "ecdbaea2955004bd90c9c5c35f78471ffef8953b473945db5990794083a47d32"))
    for name in ("study.py", "host.py"):
        verified(root / name, proof["inputs"][name])
    check(sha256(encode(result).encode()).hexdigest() == proof["catalog"], "dated replay baseline")
    items = {k for k,v in result.items() if v["source_family"] == "magic item"}
    required = {k for k in items if "magic_item_attunement" in result[k]["concept_refs"].split("|")}
    n = len(required)
    check(n == 140 and len(items) == 258 and proof["stats"] == dict(
        headers=len(items), requirements=n, controls=5, transfer=253, prior=174,
        starts=n, releases=n, reloaded=5*n, omissions=len(items-required),
        holds=3*n, handoffs=n, stale=5*n, corrections=n), "dated replay population")
    for key in required:
        result[key]["related_capability"] += " | dated start and release replayed offline"
    return rank_item_modifiers(result)


def rank_item_modifiers(result):
    """These are compiled terms, not evidence of applied benefits."""
    root = HERE.parent / "foundations/rank_item_modifiers"
    proof = json.loads(verified(root / "summary.json",
        "aa2b4db72389e375ebba930a4a642bc710430ee81b10b3638f6c9bd389aecc05"))
    for name in ("study.py", "overlay.py", "control.json", "transfer.json"):
        verified(root / name, proof["inputs"][name])
    check(sha256(encode(result).encode()).hexdigest() == proof["catalog"], "equipment basis")
    items = {k for k,v in result.items() if v["source_family"] == "magic item"}
    required = {k for k in items if "magic_item_attunement" in result[k]["concept_refs"].split("|")}
    reviewed = {k for name in ("control.json", "transfer.json")
                for k in json.loads((root / name).read_bytes())}
    grants = proof["modifiers"]
    check(grants.keys() == reviewed and reviewed <= required
          and len(items) == 258 and len(required) == 140 and len(grants) == 4
          and proof["stats"] == dict(headers=len(items), requirements=len(required), prior=174,
              controls=1, transfer=len(items)-1, compiled=len(grants), reconstructed=len(grants),
              terms=sum(len(g["add"]) for g in grants.values()),
              missing_evidence=54, withheld=len(items-reviewed)), "modifier population")
    for key, grant in grants.items():
        facts = [k if v else "no " + k for k,v in grant["requirements"].items()]
        terms = [f"{k} {v:+d}" for k,v in grant["add"].items()]
        result[key]["related_capability"] += (" | compiled item terms only · attuned, "
            + ", ".join(facts) + " → " + ", ".join(terms))
    return rank_item_worker(result)


def rank_item_worker(result):
    """A local worker decision is only evidence, not live projection."""
    root = HERE.parent / "foundations/rank_item_worker"
    proof = json.loads(verified(root / "summary.json",
        "8a7d5331a411af2698999e593b444173e374b59b0703713445367c177978e0eb"))
    verified(root / "study.py", proof["study"])
    check(sha256(encode(result).encode()).hexdigest() == proof["catalog"], "modifier replay basis")
    headings = {k for k,v in result.items() if v["source_family"] == "magic item"}
    grants = {k for k in headings if " | compiled item terms only · " in result[k]["related_capability"]}
    check(len(grants) == 4 and len(headings) == 258 and proof["stats"] == dict(
        headers=len(headings), controls=1, transfer=len(headings)-1, compiled=len(grants),
        terms=7, overlap=10, incomplete=6, omissions=len(headings-grants),
        restored=len(grants), prior=174, replayed=294), "equipment worker coverage")
    for key in grants:
        result[key]["related_capability"] += " | observed equipment totals verified offline"
    return rank_item_projection(result)


def rank_item_projection(result):
    """Two dated projections, no inference of continued use or action coverage."""
    root = HERE.parent / "foundations/rank_item_projection"
    proof = json.loads(verified(root / "summary.json",
        "caa7c7568ea7978ba2185b727cceee72d3cd1aaf05f945d17395929523158b56"))
    for name in ("study.py","host.py"):
        verified(root / name, proof["inputs"][name])
    check(sha256(encode(result).encode()).hexdigest() == proof["catalog"], "equipment projection baseline")
    headings = {k for k,v in result.items() if v["source_family"] == "magic item"}
    grants = {k for k in headings if result[k]["related_capability"].endswith(
        " | observed equipment totals verified offline")}
    check(len(grants) == 4 and len(headings) == 258 and proof["stats"] == dict(
        headers=len(headings), controls=1, transfer=len(headings)-1, compiled=len(grants),
        readers=2, overlap=10, stale=28, missing=28, withheld=len(headings-grants),
        included=14, prior=174), "equipment reader coverage")
    for key in grants:
        result[key]["related_capability"] += " | both dated equipment readers checked offline"
    return rank_item_combat(result)


def rank_item_combat(result):
    """Replayed observations in isolated encounters do not establish full item coverage."""
    root = HERE.parent / "foundations/rank_item_combat"
    proof = json.loads(verified(root / "summary.json",
        "9326ddf8df70f73e4478b33563a73215ec0930a7ccfd390dfa9002fde81b828a"))
    for name in ("study.py", "host.py"):
        verified(root / name, proof["inputs"][name])
    check(sha256(encode(result).encode()).hexdigest() == proof["catalog"], "equipment combat baseline")
    headings = {k for k,v in result.items() if v["source_family"] == "magic item"}
    grants = {k for k in headings if result[k]["related_capability"].endswith(
        " | both dated equipment readers checked offline")}
    check(len(grants) == 4 and len(headings) == 258 and proof["stats"] == dict(
        headers=len(headings), controls=1, transfer=len(headings)-1, compiled=len(grants),
        overlap=10, withheld=len(headings-grants), saved=14, retried=14, reopened=14,
        cleared=14, undone=14, stale=14, included=14, armor=13, saves=13, checks=7),
        "equipment combat coverage")
    for key in grants:
        result[key]["related_capability"] += " | placed bonuses replayed in isolated Combat"
    return printed_attacks(result)


def printed_attacks(result):
    """Attach source diagnostics by occurrence without granting an action."""
    root = HERE.parent / "foundations/printed_attacks"
    proof = json.loads(verified(root / "summary.json",
        "27636af1593df55d3b335cd8b3fdedb315fa895a5467d91f2828ccf6d5516ad7"))
    for name in ("study.py", "audit.py", "plan.json"):
        verified(root / name, proof["inputs"][name])
    check(sha256(encode(result).encode()).hexdigest() == proof["catalog"], "printed attacks baseline")
    places = {}
    for row in result.values():
        for mark in filter(None, row["printed_components"].split("|")):
            loc, section, _ = mark.split(" ", 2)
            check(loc not in places, "duplicate printed location")
            places[loc] = row, section
    stats = proof["stats"]
    check(len(places) == stats["labels"] == 1336, "printed attack population")
    selected = set()
    for signature, group in proof["groups"].items():
        mode, form, context, bonus, damage, distance, linked = signature.split()
        for loc in group:
            row, section = places[loc]
            check(section == "Actions" and row["component_owner"] in result
                  and row["status"] == "unassessed" and not row["related_capability"]
                  and not row["joint_program_sha256"], "printed attack collision")
            selected.add(row["component_owner"])
            row["related_capability"] = (
                f"printed attack {loc} / {mode} {form} {context} / notation {linked} / "
                f"bonus {bonus}, first damage {damage}, distance {distance} / evidence only")
    check(len(selected) == stats["attack_owners"] == 333 and
          sum(map(len, proof["groups"].values())) == stats["attack_lines"] == 429,
          "printed attack count")
    return owned_strikes(result)


def owned_strikes(result):
    """Keep construction evidence separate from execution and live credit."""
    root = HERE.parent / "foundations/owned_strikes"
    proof = json.loads(verified(root / "summary.json",
        "0c94a8788826120ba474f587f21f1bd0b6fef1ac478bd406660ea3f719b5a6a9"))
    for name, fingerprint in proof["inputs"].items():
        verified(root / name, fingerprint)
    for name, fingerprint in json.loads((root / "freeze.json").read_bytes()).items():
        if name not in ("owned_strikes.py", "common_program.py"):
            verified(root / name, fingerprint)
    check(sha256(encode(result).encode()).hexdigest() == proof["catalog"], "strike baseline")
    stats = proof["stats"]
    controls = json.loads((root / "control.json").read_bytes())
    transfer = json.loads((root / "transfer.json").read_bytes())
    limits = json.loads((root / "limits.json").read_bytes())
    places = {v["related_capability"].split()[2]: k for k,v in result.items()
              if v["related_capability"].startswith("printed attack ") and
              " simple / " in v["related_capability"]}
    compiled = {places[loc] for loc in controls.keys() | transfer.keys()}
    check(len(places) == stats["simple"] == 175 and limits == proof["holds"] and
          set(places) == controls.keys() | transfer.keys() | limits.keys() and
          len(controls) == stats["controls"] == 2 and
          len(transfer)+len(limits) == stats["attempted"] == 173 and
          compiled == proof["programs"].keys() and len(compiled) == stats["compiled"] == 169 and
          len({result[k]["component_owner"] for k in compiled}) == stats["owners"] == 152,
          "strike scope")
    for loc,key in places.items():
        state = ("needs " + limits[loc] if loc in limits else
                 "compiled only " + proof["programs"][key])
        result[key]["related_capability"] += " | owned strike / " + state
    return strike_worker(result)


def strike_worker(result):
    """Append offline proof to the frozen compiler snapshot. No live promotion."""
    root = HERE.parent / "foundations/strike_worker"
    proof = json.loads(verified(root / "summary.json",
        "14ed632b32f670f8648e128a562dda4648c5439e9539b5a6ca31869ecf6a3af5"))
    for name, fingerprint in proof["inputs"].items():
        verified(root / name, fingerprint)
    check(sha256(encode(result).encode()).hexdigest() == proof["catalog"], "strike worker baseline")
    compiled = {k for k, row in result.items()
                if " | owned strike / compiled only " in row["related_capability"]}
    stats = proof["stats"]
    check(len(compiled) == stats["compiled"] == stats["controls"] + stats["transfer"] == 169 and
          len({result[k]["component_owner"] for k in compiled}) == stats["owners"] == 152 and
          stats["modes"] == stats["zero_cases"] == stats["resisted_cases"] == 181 and
          stats["paid"] == stats["replayed"] == 2011 and stats["refused"] == 2896,
          "strike replay coverage")
    for k in compiled:
        result[k]["related_capability"] += " | isolated strike replay"
    return strike_roster(result)


def strike_roster(result):
    """Associate verified starting values with owned attacks, without live credit."""
    root = HERE.parent / "foundations/strike_roster"
    proof = json.loads(verified(root / "summary.json",
        "8b2523ea9fda6ca04767beb76f22a1debf40cfcd6f4aa2f71d4b42ac8e1558e7"))
    for name, fingerprint in proof["inputs"].items():
        verified(root / name, fingerprint)
    check(sha256(encode(result).encode()).hexdigest() == proof["catalog"], "strike roster baseline")
    rows = [r for r in result.values() if r["related_capability"].endswith(" | isolated strike replay")]
    stats = proof["stats"]
    owners = {r["component_owner"] for r in rows}
    check(len(rows) == stats["compiled"] == stats["refused"] == 169 and
          len(owners) == stats["owners"] == stats["verified"] == 152 and
          all(result[o]["kind"] == "monster" for o in owners) and
          stats["modes"] == 181 and stats["preserved"] == 178, "strike roster coverage")
    for row in rows:
        row["related_capability"] += " | verified starting values"
    return strike_host(result)


def strike_host(result):
    """Record the delivery boundary without promoting component or owner status."""
    check(sha256(encode(result).encode()).hexdigest() ==
          "2e6a316b729e8de3f0eec0df3d507fd067d561676f1977df4f5aea64ad22bc24",
          "strike host baseline")
    rows = [r for r in result.values() if r["related_capability"].endswith(" | verified starting values")]
    check(len(rows) == 169 and len({r["component_owner"] for r in rows}) == 152,
          "strike host scope")
    for row in rows:
        row["related_capability"] += " | Combat service hit, debit and Undo"
    return strike_components(result)


def strike_components(result):
    """Record the verified construction boundary on the original printed rows."""
    root = HERE.parent / "foundations/strike_components"
    proof = json.loads(verified(root / "summary.json",
        "c9068867ea8e7a9f44365765f4bde4bdd2138a4ab21740f92909ac82f6fcb8c4"))
    for name, fingerprint in proof["inputs"].items():
        verified(root / name, fingerprint)
    check(sha256(encode(result).encode()).hexdigest() == proof["catalog"], "component hit baseline")
    controls = json.loads((root / "control.json").read_text())
    transfers = json.loads((root / "transfer.json").read_text())
    rows = {r["printed_components"].split()[0]: r for r in result.values()
            if r["related_capability"].startswith("printed attack ") and
            " two_parts / " in r["related_capability"]}
    stats = proof["stats"]
    check(rows.keys() == controls.keys() | transfers.keys()
          and len(rows) == stats["checked"] == 96 and len(controls) == stats["controls"] == 2
          and len(transfers) == stats["attempted"] == stats["transferred"] == 94
          and len({r["component_owner"] for r in rows.values()}) == stats["owners"] == 92
          and stats["refused"] == 6 * len(rows) and stats["prior"] == 347, "component hit scope")
    for loc, row in rows.items():
        role = "control" if loc in controls else "transfer"
        row["related_capability"] += " | typed hit / compiled " + role
    return component_worker(result)


def component_worker(result):
    """Worker replay alone never changes the eligibility of the owning monster."""
    root = HERE.parent / "foundations/component_worker"
    proof = json.loads(verified(root / "summary.json",
        "d18d41ceec51076c9757ce65aa434d88c861817f45b577810b5a5c8a37de265f"))
    for name, fingerprint in proof["inputs"].items():
        verified(root / name, fingerprint)
    check(sha256(encode(result).encode()).hexdigest() == proof["catalog"], "typed worker baseline")
    rows = [r for r in result.values() if " | typed hit / compiled " in r["related_capability"]]
    stats = proof["stats"]
    check(len(rows) == stats["compiled"] == stats["controls"] + stats["transfer"] == 96 and
          stats["paid"] == stats["replayed"] == stats["refused"] == 768 and
          stats["prior"] == 169 and stats["held"] == 164, "typed worker coverage")
    for row in rows:
        row["related_capability"] += " | isolated typed replay"
    return component_service(result)


def component_service(result):
    """Retain the service boundary on each original printed attack."""
    root = HERE.parent / "foundations/component_roster"
    proof = json.loads(verified(root / "summary.json",
        "9d6f41fb5b14f1179017b173d3132f1bb1e974f204e2a5346a79c74f492c4379"))
    for name, fingerprint in proof["inputs"].items():
        verified(root / name, fingerprint)
    check(sha256(encode(result).encode()).hexdigest() == proof["catalog"], "typed host baseline")
    rows = [r for r in result.values() if r["related_capability"].endswith(" | isolated typed replay")]
    prior = [r for r in result.values() if r["related_capability"].endswith(" | Combat service hit, debit and Undo")]
    owners = {r["component_owner"] for r in prior}
    added = {r["component_owner"] for r in rows}
    stats = proof["stats"]
    check(len(rows) == stats["controls"] + stats["transferred"] == 96 and
          len(prior) == stats["preserved"] == 169 and len(owners | added) == stats["owners"] == 234 and
          len(added - owners) == stats["verified"] == 82 and len(added & owners) == stats["shared"] == 10 and
          stats["profiles"] == stats["refused"] == 265 and stats["modes"] == 277, "typed host coverage")
    for row in rows:
        row["related_capability"] += " | verified starting values | Combat service hit, debit and Undo"
    return attack_dependencies(result)


def attack_dependencies(result):
    """Annotate physical dependencies only. Never promote a child or its parent."""
    root = HERE.parent / "foundations/attack_composition"
    proof = json.loads(verified(root / "summary.json",
        "d8f5e32160fd7d3d2c7a409d919be404de25d4fa6d817770ad48e147c94e7ebc"))
    for name, fingerprint in proof["inputs"].items():
        verified(root / name, fingerprint)
    check(sha256(encode(result).encode()).hexdigest() == proof["catalog"], "attack dependency baseline")
    data = json.loads(verified(root / "comparison.json", proof["decisions"]))
    places = {}
    for row in result.values():
        for mark in filter(None, row["printed_components"].split("|")):
            loc = mark.split()[0]
            check(loc not in places, "ambiguous dependency")
            places[loc] = row
    service = {k for k, r in result.items()
               if r["related_capability"].endswith(" | Combat service hit, debit and Undo")}
    stats = proof["stats"]
    check(len(places) == stats["occurrences"] == 1336 and
          len(data["held"]) == stats["held"] == 164 and
          len(data["sequences"]) == stats["sequences"] == 181 and
          len(service) == stats["profiles"] == 265, "dependency scope")
    for loc, clues in data["held"].items():
        row = places[loc]
        check(row["id"] not in service and row["status"] == "unassessed" and
              row["related_capability"].startswith(f"printed attack {loc} / "), "impact mismatch")
        row["related_capability"] += " | impact clues / " + ", ".join(clues)
    for loc, evidence in data["sequences"].items():
        row = places[loc]
        check(row["id"] == evidence["key"] and row["component_owner"] == evidence["owner"]
              and row["status"] == "unassessed" and not row["joint_program_sha256"], "sequence mismatch")
        children = evidence["children"]
        check(all(result[k]["component_owner"] == evidence["owner"] for k in children),
              "foreign dependency")
        if evidence["state"] == "referenced":
            check(children and set(children) <= service, "unverified child")
        fields = [f"sequence screen {loc}", evidence["shape"], evidence["state"]]
        if evidence["replace"]:
            fields.append("replacement")
        if "evidence" in evidence:
            fields.append("quantity " + evidence["evidence"])
        fields.extend(children)
        fields.append("held")
        row["related_capability"] += (" | " if row["related_capability"] else "") + " / ".join(fields)
    return repeated_service(result, data["sequences"])


def repeated_service(result, sequences):
    """Record component-level evidence, never promote its enclosing monster."""
    base = HERE.parent / "foundations"
    def evidence(folder, pin):
        root = base / folder
        proof = json.loads(verified(root / "summary.json", pin))
        for name, fingerprint in proof["inputs"].items():
            verified(root / name, fingerprint)
        return proof
    graph = evidence("repeated_offers", "ec81558259538e8343a9412024c5bb02a50128b50ae2f588ab8c296e5ed767b5")
    worker = evidence("repeated_worker", "3322d41a1e3a440576e25ead26d67217d49834259012251abbde2aa09bb3c8d5")
    roster = evidence("repeated_roster", "424881a0ca3585eb38b6736d2ef3bfac40409dc70d08c48000cdc151a1516bf8")
    check(sha256(encode(result).encode()).hexdigest() == graph["catalog"] ==
          worker["catalog"] == roster["catalog"] and graph["parents"] == worker["parents"]
          and graph["graph"] == roster["graph"], "repeated action baseline")
    groups = [json.loads((base / "repeated_offers" / f"{name}.json").read_bytes())
              for name in ("control","transfer")]
    keys = set(groups[0]) | set(groups[1])
    stats = roster["stats"]
    check(len(keys) == stats["refused"] == 48 and len(sequences) - len(keys) == graph["stats"]["held"] == 133
          and len(groups[0]) == stats["controls"] == 2 and len(groups[1]) == stats["transfer"] == 46
          and stats["actions"] == stats["preserved"] + len(keys) == 313 and stats["history"] == 2
          and worker["stats"]["paid"] == worker["stats"]["replayed"] == 336, "repeated action scope")
    for loc in sorted(keys):
        link = sequences[loc]
        row = result[link["key"]]
        suffix = " / held"
        check(link["shape"] == "repeat" and link["state"] == "referenced" and not link["replace"]
              and len(link["children"]) == 1 and row["related_capability"].endswith(suffix)
              and f"sequence screen {loc} / " in row["related_capability"], "unverified sequence")
        row["related_capability"] = (row["related_capability"].removesuffix(suffix) +
                                     " / repeated action / installed replay / Combat service debit and Undo")
    graph = evidence("choice_offers", "672e603851cb2b8cc4ed49190f7e9c35e1974830e51492853f6b00288dfb71f6")
    worker = evidence("choice_worker", "b440b9202ec57e7ad54d9c19e060fb27e8bbe0f628a1b5bbeae6fe13843b94ca")
    roster = evidence("choice_roster", "8df8ef7d93896f8eb2415b501eebbdab2f3c1b8fc4fa71acd05ecbc49c342af0")
    check(sha256(encode(result).encode()).hexdigest() == graph["catalog"] ==
          worker["catalog"] == roster["catalog"] and graph["parents"] == worker["parents"]
          and graph["graph"] == roster["graph"], "choice action baseline")
    controls, transfer = [set(json.loads((base / "choice_offers" / f"{group}.json").read_bytes()))
                          for group in ("control", "transfer")]
    choices = controls | transfer
    check(len(controls) == 2 and len(transfer) == 12 and len(choices) == 14
          and len(sequences) - len(keys | choices) == graph["stats"]["held"] == 119
          and graph["stats"]["orders"] == worker["stats"]["orders"] == 72
          and worker["stats"]["paid"] == worker["stats"]["replayed"] == 360
          and worker["stats"]["refused"] == 648 and roster["stats"]["preserved"] == 313
          and roster["stats"]["actions"] == 327 and roster["stats"]["history"] == 3,
          "choice action scope")
    for loc in sorted(choices):
        link = sequences[loc]
        row = result[link["key"]]
        notes = row["related_capability"]
        check(link["shape"] == "choice" and link["state"] == "referenced" and not link["replace"]
              and len(set(link["children"])) == 2 and notes.endswith(" / held")
              and f"sequence screen {loc} / " in notes, "unverified choice")
        row["related_capability"] = (notes.removesuffix(" / held") +
                                     " / free choice / installed replay / Combat service debit and Undo")
    return conditional_service(result,base,evidence,sequences)


def conditional_service(result,base,evidence,sequences):
    """Revisit the isolated subset. Parent permissions and monster status remain separate."""
    scope = evidence("conditional_hit_evidence","5fa34f963b711e0df5a712ec55b75a7483bdc5fbc84bce9a68fe74ad5b3344d0")
    graph = evidence("conditional_hits","6a01ade6301c94dc32923f21001d6681b20bc94df1f53265e7a720c3091746ab")
    replay = evidence("conditional_hit_worker","57d3a72efd126feced0b4398ee937db86cece24c90eeeb7d04ffe6879ed4b495")
    roster = evidence("conditional_hit_roster","f2919c17062d2e783d379cdc318046d84c7649e3d56b078610a74aab7410edc5")
    targets = evidence("roster_target_facts","cd932cbf11ed6ace9203d4b88874b378d629587e7a46f4f5a0ed2a17fbd94178")
    pin=sha256(encode(result).encode()).hexdigest()
    check(all(r["catalog"]==pin for r in (scope,graph,replay,roster,targets))
          and graph["offers"]==replay["offers"],"conditional service baseline")
    rows=json.loads(verified(base/"conditional_hit_evidence/comparison.json",scope["decisions"]))["candidates"]
    check(len(rows)==scope["stats"]["reviewed"]==18 and graph["stats"]["held"]==146
          and replay["stats"]["replayed"]==405 and replay["stats"]["refused"]==108
          and roster["stats"]["actions"]==targets["stats"]["preserved"]==345
          and targets["stats"]["reopened"]==246 and targets["stats"]["history"]==4,
          "conditional service proof")
    for loc,observation in sorted(rows.items()):
        row=result[observation["key"]]
        note=row["related_capability"]
        check(row["component_owner"]==observation["owner"] and row["status"]=="unassessed"
              and note.startswith(f"printed attack {loc} / ")
              and note.endswith(" | impact clues / condition, qualified"),"conditional eligibility")
        row["related_capability"]=(note+f" | conditional hit / Prone through {observation['ceiling']}"
            " / installed replay / Combat service debit and Undo")
    return posture_service(result, base, evidence, sequences)


def posture_service(result, base, evidence, sequences):
    """Keep the original dependency screen visible under the replay result."""
    graph = evidence("posture_sequences", "69d11116e72a4eb7b58b8da31ba190aaa17257c1414e4c9670fa5744da57d5da")
    worker = evidence("posture_sequence_worker", "7d78e9c745e99679a9010c50124f1bb266cd20c09207d800c45c07f5e15f1a28")
    roster = evidence("posture_sequence_roster", "3160c7e5641a2e62ea49f6ad9904fc744c7bb0a18f89c7c1fe8b14e4f0e25e51")
    check(sha256(encode(result).encode()).hexdigest() == roster["catalog"]
          and graph["graph"] == worker["graph"] == roster["graph"]
          and len(graph["programs"]) == 5 and worker["stats"]["orders"] == 18
          and worker["stats"]["replayed"] == 144 and worker["stats"]["refused"] == 108
          and roster["stats"]["installed"] == 350, "conditional sequence replay")
    root = base / "posture_sequences"
    for stage, count in (("control", 2), ("transfer", 3)):
        rows = json.loads((root / (stage + ".json")).read_bytes())
        check(len(rows) == count, "conditional sequence population")
        for loc in rows:
            link = sequences[loc]
            row = result[link["key"]]
            notes = row["related_capability"]
            check(row["status"] == "unassessed" and link["shape"] in {"choice", "repeat"}
                  and notes.startswith(f"sequence screen {loc} / ")
                  and " / held_child / " in notes and notes.endswith(" / held"),
                  "conditional sequence eligibility")
            row["related_capability"] = (notes.removesuffix(" / held")
                + f" / conditional sequence / {stage} / installed replay / Combat service debit and Undo")
    return result


def rank_option_worker(result):
    """Prove local roster and check contributions without promoting execution status."""
    root = HERE.parent / "foundations"
    definition = json.loads(verified(root / "rank_option_contributions/summary.json",
        "e5f5c7ab97baa74faeb39031ef0d04700f9578a88f32951d45f46ad452bc88e3"))
    run = json.loads(verified(root / "rank_option_worker/summary.json",
        "df77cfb46a80ee0c228f775807910d2ebfd8efe33b0ebf518386ee2a85894742"))
    check(sha256(encode(result).encode()).hexdigest() ==
          "a7b1c4d529b01123c69729b42538d8f4535d133f2cb3890c34b38c6300514055", "option baseline")
    keys = set(definition["sources"])
    check(len(keys) == 9 and keys <= result.keys() and
          run["stats"] == dict(prior=174, ranks=40, members=360, checks=1240, pairs=190,
                               refused=244), "qualified grants")
    for key in keys:
        row = result[key]
        row["related_capability"] = " | ".join(filter(None, (
            row["related_capability"], "qualified local allowance and check contributions verified")))
    return result


def rank_mastery_domains(result):
    """Choice eligibility alone cannot apply an item effect."""
    root = HERE.parent / "foundations"
    definition = json.loads(verified(root / "rank_mastery_domains/summary.json",
        "8030f90d4794f1592e6fb0400465da8bee1f21e0fdb9d139be4ddb31eda1ac3a"))
    run = json.loads(verified(root / "rank_mastery_worker/summary.json",
        "890657f29e8c5ec1211d57049e19771eb615f90dde89c265e1f3a8fb68d21b35"))
    check(sha256(encode(result).encode()).hexdigest() ==
          "819076f6ee31079e321d1bd484783c3a430ba7a99b34185e88e794d270197568", "ranked choice baseline")
    check(len(set(definition["sources"])) == 62 and definition["stats"]["coordinates"] == 3800 and
          run["stats"] == dict(prior=174, ranks=100, members=3220, mixed=25080, changes=161,
                               legacy=161, refused=802, overlaps=3), "ranked choices")
    for key in definition["sources"]:
        row = result[key]
        row["related_capability"] = " | ".join(filter(None, (
            row["related_capability"], "ranked item choices and exchange limits verified")))
    return result


def rank_equipment_training(result):
    """Positive training only. Preserve ownership, mastery and execution status."""
    root = HERE.parent / "foundations"
    definition = json.loads(verified(root / "rank_equipment_training/summary.json",
        "dc52c5c303922f2fa70cf60e5c2c74567af4450f85a8521edba01c8b2812a970"))
    run = json.loads(verified(root / "rank_equipment_worker/summary.json",
        "f7104a70a6695a3d28311bb7686359ff4724ab1c16195b9885732a8f002fb4d1"))
    check(sha256(encode(result).encode()).hexdigest() ==
          "81fd770a1ab1cb0288e91f75a16509e71f6b9c487d975957850ae1f637bb0b91", "training baseline")
    check(len(set(definition["sources"])) == 93 and definition["memberships"] == 541 and
          run["stats"] == dict(prior=174, single=240, pairs=25080, options=3420,
                               unresolved=1710, refused=14, overlaps=151277), "equipment training")
    for key in definition["sources"]:
        row = result[key]
        row["related_capability"] = " | ".join(filter(None, (
            row["related_capability"], "equipment training sources verified across class order and choices")))
    return result


def rank_windows(result):
    """Audit eligibility and witnessed exchanges separately from tactical benefits."""
    root = HERE.parent / "foundations"
    definition = json.loads(verified(root / "rank_alternative_changes/summary.json",
        "6e9edeed1728cb299cfebe206f391f0805c20c83d55dd8bd68933241255af147"))
    run = json.loads(verified(root / "rank_alternative_change_worker/summary.json",
        "f369f32a5818e7fe95bff71d5602da4e018ad9fcb38cdc3af0752f37f64f4f09"))
    check(sha256(encode(result).encode()).hexdigest() ==
          "f63b2dc6686acb2382422a12319e4e6e8ad0ec610d09dcdc35c873dcce17bae6", "replacement baseline")
    check(len(set(definition["sources"])) == 6 and
          run["stats"] == dict(prior=174, ranks=20, mixed=4180, single=140, control=184,
                               transfer=168, both=112, refused=1900, events=2), "replacement windows")
    for key in definition["sources"]:
        row = result[key]
        row["related_capability"] = " | ".join(filter(None, (
            row["related_capability"], "branch option with verified replacement window")))
    return result


def rank_alternatives(result):
    """Earned decisions and prerequisites only. Do not promote benefits."""
    root = HERE.parent / "foundations"
    definition = json.loads(verified(root / "rank_alternatives/summary.json",
        "1a43f0c26fa7b285bd31bddfdb243b8ed62b9cc9648af0f3dd46083a17465ddf"))
    run = json.loads(verified(root / "rank_alternative_worker/summary.json",
        "87b9782e3ae140b2b177bf3fd36a3aa9285bf74db2aa1fb7a6e76c53b18c50e9"))
    check(sha256(encode(result).encode()).hexdigest() ==
          "f6ad7596a085de043eabdf1a3e119f844070a71a9214f1b343ba5812e0a2d66a", "alternative baseline")
    check(len(set(definition["sources"])) == 16 and
          run["stats"] == dict(prior=174, ranks=240, pairs=25080, single=288, mixed=11988,
                               qualified=1374, pending=24704, invalid=37), "earned alternatives")
    for key in definition["sources"]:
        row = result[key]
        row["related_capability"] = " | ".join(filter(None, (
            row["related_capability"], "earned option or prerequisite")))
    return result


def rank_observations(result):
    """Read evidence independently of acquired, prepared and castable sets."""
    root = HERE.parent / "foundations"
    run = json.loads(verified(root / "rank_observed_collections/summary.json",
        "84f74bb0edee0f45668541f25a851cf02889e6e74054c76d6c1fab137c9159fb"))
    check(sha256(encode(result).encode()).hexdigest() ==
          "4bf625cf5d57b48935116acdf3533079f42c995aa1e8e2848d141d390b5e62ed", "observation baseline")
    check(run["stats"] == dict(prior=174, ranks=20, eligible=2758, additional=2464,
          changes=20, invalid=296, legacy=160, mixed=38, other=140), "observed membership")
    for key in ("spellbook", "wizard_prepare", "wizard_prepare_progress", "wizard_prepare_replace"):
        row = result[key]
        row["related_capability"] = " | ".join(filter(None, (
            row["related_capability"], "observed collection subset")))
    return result


def rank_collections(result):
    """Earned acquisition options supply no membership or action permission."""
    root = HERE.parent / "foundations"
    gold = json.loads(verified(root / "rank_collections/summary.json",
        "02a77897340fe33fcc881d8ec869813b7f97bb7d3725a94712570b81310b56e3"))
    run = json.loads(verified(root / "rank_collection_worker/summary.json",
        "05d7f960fcc503fa5261c4676fb7f849b38c57b41a0a1a8476c3e2ef23df8f45"))
    check(sha256(encode(result).encode()).hexdigest() ==
          "dcf0bd5929a5972897fa75b44729dde3fce747950647d69463d9467c1b7176ea", "collection baseline")
    check(gold["stats"] == dict(prior=174,controls=2,transfer=2,ranks=20,options=2758,
          bonus=176,refused=36,held=3) and run["stats"] == dict(gold["stats"],
          selected=18,mixed=4180,valid=27,invalid=20), "collection counts")
    check(len(gold["sources"])==4 and len(gold["holds"])==2,"collection scope")
    for key in gold["sources"]:
        row = result[key]
        row["related_capability"] = " | ".join(filter(None, (
            row["related_capability"], "collection acquisition windows")))
    return result


def rank_fixed(result):
    """Fixed grants are evidence of source eligibility, independent of payment."""
    root = HERE.parent / "foundations"
    gold = json.loads(verified(root / "rank_fixed_grants/summary.json",
        "37cb5f2d3c349a63143f8f81c9f441493daa4a595b54e2e923786077765fc3aa"))
    run = json.loads(verified(root / "rank_fixed_worker/summary.json",
        "1da86ecda75f65fa95f520666fd744872b706388f76c93561ed3e9561a02e0a3"))
    check(sha256(encode(result).encode()).hexdigest() ==
          "40ffdf40c00d029d5b32f12f509f7a148e0b1ce6c578171047b811ed60dffbb4", "fixed baseline")
    check(gold["stats"] == dict(prior=174,controls=2,transfer=8,direct=6,tables=4,links=47,
          refused=235,overlap=2) and run["stats"] == dict(gold["stats"],selected=216,pending=240,
          mixed=25080,shared=422,invalid=48), "fixed counts")
    refs = [result[k] for k in gold["sources"]]
    check(len(refs)==62 and sum(r["kind"]=="spell" for r in refs)==45, "fixed scope")
    for row in refs:
        role = "addition" if row["kind"]=="spell" else "source evidence"
        row["related_capability"] = " | ".join(filter(None, (
            row["related_capability"], "earned list / "+role)))
    return result


def rank_free_changes(result):
    """Verify comparisons without changing the execution status of a feature."""
    root = HERE.parent / "foundations"
    gold = json.loads(verified(root / "rank_cantrip_changes/summary.json",
        "96882e0d94bccc6fca3983b87350b8dfe25e67946635007fe700226df9f5be40"))
    run = json.loads(verified(root / "rank_cantrip_worker/summary.json",
        "fedac5ed137d1554730e72ee40ef841afb306b8de6f377a781175fa6fecffbfd"))
    check(sha256(encode(result).encode()).hexdigest() ==
          "fd7a31ac24f1a180ba89dbe9165b1126286c2c98748195bc44df41342f0401bc", "choice baseline")
    check(run["stats"] == dict(prior=174,allowed=676,over=1280,refused=1440,controls=2,
          transfer=4,limits=120,initial=6,refresh=120,advance=114,growth=12,mixed=228,
          outside=2,cantrips=1320), "choice counts")
    refs = [result[k] for k in gold["sources"]]
    labels = {"class":"local window","ability evidence":"replacement clause","supporting record":"eligible pool"}
    check(all(sum(row["kind"]==kind for row in refs)==6 for kind in labels)
          and len(refs)==18, "choice scope")
    for row in refs:
        row["related_capability"] = " | ".join(filter(None, (
            row["related_capability"], "cantrip change / "+labels[row["kind"]])))
    return result


def rank_roster(result):
    """Mark comparisons only. A tested source choice may be ineligible."""
    run = json.loads(verified(HERE.parent / "foundations/rank_roster/summary.json",
        "9a3949d8d262b2a2a8e0c58524ae16b0d5ed83cf290d7c22d66f1b848cb872f2"))
    check(run["stats"] == dict(cantrips=1320,collection=2758,complete_sets=10223,
          controls=2,excluded=43052,higher_mixed=131,limits=160,mixed=152,
          prepared=11188,refused=44423,transfer=6,prior=174), "roster replay counts")
    check(sha256(encode(result).encode()).hexdigest() ==
          "1e425b2b4d23e40d7de456304a0d617a0f1b10c4fc5b922caf2280eee76edd0e", "roster baseline")
    spells = [r for r in result.values() if r["kind"]=="spell"]
    limits = [r for r in result.values() if r["related_capability"].startswith("selection replay / limits / ")]
    check(len(spells)==339 and len(limits)==8, "roster scope")
    for rows, label in [(spells, "membership tested"), (limits, "complete sets tested")]:
        for row in rows:
            row["related_capability"] = " | ".join(filter(None, (
                row["related_capability"], "ordinary roster / "+label)))
    return result


def rank_joining(result):
    """Link earned training evidence without qualifying a full feature."""
    root = HERE.parent / "foundations"
    gold = json.loads(verified(root / "rank_joining_training/summary.json",
        "6d5b6dab37f772c0e6ffc9b08df5ad34ddbae56eb2384f0adb7a8dfc3e55a53b"))
    run = json.loads(verified(root / "rank_joining_worker/summary.json",
        "885487a1c53f044b5a5352dcde25ef8f2e5a6377b2ae76606caed183a68ce89f"))
    check(run["stats"] == dict(prior=26235,singles=240,pairs=25080,returns=132,
                               triples=1320,electives=1,controls=2,transfer=10,refused=17)
          and run["events"] == dict(fixed=2322,insufficient=481,resolved=26294),
          "joining replay counts")
    check(sha256(encode(result).encode()).hexdigest() ==
          "a48f2274bc3b27f72c5d4f43a3bb8f2894490e1a6444a656e180249a1a0f86bc", "joining baseline")
    sources = set(gold["sources"])
    later = {"barb_primal_skill", "lore_bonus_proficiencies", "rogue_expertise",
             "bard_expertise", "ranger_deft_expertise", "ranger_expertise", "wizard_scholar"}
    check(len(sources | later) == 36 and (sources | later) <= result.keys(),
          "joining witnesses")
    for k in sorted(sources | later):
        label = "local award timing" if k in later else "entry scope"
        result[k]["related_capability"] += " | earned training / " + label
    return result


def rank_mixed_history(result):
    """Keep individual entry findings separate from whole character legality."""
    path = HERE.parent / "foundations/rank_mixed_history/summary.json"
    run = json.loads(verified(path,
        "c7e6ab6fa0cff63adc8760e3048267ac79115426079b3f25bf41306332ba9cdf"))
    check(run["stats"] == dict(prior=240,pairs=25080,returns=132,triples=1320,
                               controls=2,transfer=10,refused=10)
          and run["events"] == dict(changes=76100,credits=41494,gains=339116,
                                   met=6703,short=21151), "ordered history counts")
    check(sha256(encode(result).encode()).hexdigest() ==
          "00be10ffe9c5c18568851b1df743f7f59711935eb86007f746f90c7190740717",
          "mixed history baseline")
    attached = 0
    for k,row in result.items():
        fields = row["related_capability"].split(" | ")
        if "acquisition replay / pre-entry check" in fields:
            label = "earned entry comparison"
        elif "earned growth / attained ranks" in fields:
            label = "gain attribution"
        elif k in {"feat_ability_score_improvement", "boon_fate"}:
            check("score advancement / capped increase replay" in fields, "missing allocation")
            label = "prior increase"
        else:
            continue
        row["related_capability"] += " | mixed history / " + label
        attached += 1
    check(attached == 48, "earned history witnesses")
    return result


def rank_mixed_awards(result):
    """Extend only the prior qualification witnesses. Do not promote a benefit."""
    path = HERE.parent / "foundations/rank_mixed_awards/summary.json"
    run = json.loads(verified(path,
        "ee45bef6a71fca637fda6c39ac29f282836042aac0409d891f99e7112e8f049c"))
    check(run["stats"] == dict(prior=240,pairs=25080,roots=17,occurrences=72,
                               controls=2,transfer=10,refused=10)
          and run["events"]["windows"] == 86592 + 35, "mixed award counts")
    check(sha256(encode(result).encode()).hexdigest() ==
          "c2607b2a8b8a64abb0c1554e60624845d49ac069630a0fb0cbb01da4db1d9bdf",
          "mixed award baseline")
    added = 0
    for row in result.values():
        previous = row["related_capability"]
        if "elective replay / qualification evidence" in previous.split(" | "):
            row["related_capability"] = previous + " | mixed awards / historical qualification"
            added += 1
    check(added == 60, "mixed award evidence")
    return result


def rank_acquisition(result):
    """Attach verified chronology only to entry and rank witnesses used by this comparison."""
    path = HERE.parent / "foundations/rank_acquisition/summary.json"
    run = json.loads(verified(path,
        "993888be3c6977cf1cccf11ee8292958991c5e04d46ef5aa8dc8234cf64c76d0"))
    check(run["stats"] == dict(single=240, pairs=25080, interleaved=25080,
          thresholds=4224, triples=1320, unknown=132, refused=14, prior=240,
          transfer=10), "acquisition counts")
    witnesses = {
        "entry score replay / group": 12, "entry score replay / traits": 12,
        "entry score replay / source": 12, "entry score replay / overview": 1,
        "entry score replay / threshold": 1, "rank coordinates / local lookup": 12,
        "rank coordinates / total lookup": 1, "rank coordinates / basis local": 1,
        "rank coordinates / basis acquisition": 1, "rank coordinates / basis aggregate": 1,
        "rank coordinates / basis bonus": 1, "rank coordinates / basis update": 1,
    }
    for row in result.values():
        fields = row["related_capability"].split(" | ")
        used = witnesses.keys() & set(fields)
        if used:
            check(len(used) == 1 and "acquisition replay / " not in row["related_capability"],
                  "overlapping acquisition")
            role, = used
            witnesses[role] -= 1
            row["related_capability"] += " | acquisition replay / " + (
                "pre-entry check" if role.startswith("entry ") else "coordinates")
    check(not any(witnesses.values()), "acquisition evidence")
    return result


def rank_gain_history(result):
    """The existing growth witnesses support an earned sequence, not all HP sources."""
    path = HERE.parent/"foundations/rank_gain_history/summary.json"
    run = json.loads(verified(path,
        "9f32abc2ba590bfe0b4359beb56c5036bbb8bab05c351ce11e7db6c5841bb18a"))
    stats = run["stats"]
    check(stats == dict(ranks=240, prior=240, mixed=240, rolled=240, minimum=12,
                       transfer=10, automatic=2, held=2, refused=12), "growth history counts")
    keys = set(run["sources"])
    check(len(keys)==8 and keys=={k for k,v in result.items()
          if v["related_capability"].startswith("growth replay / ")}, "growth history roles")
    for k in keys:
        previous = result[k]["related_capability"]
        check("earned growth / " not in previous, "duplicate growth history")
        result[k]["related_capability"]=previous+" | earned growth / attained ranks"
    return result


def rank_advances(result):
    """Keep the advancement evidence separate from whole-feature execution."""
    base = HERE.parent / "foundations"
    profile = json.loads(verified(base/"rank_advances/summary.json",
        "9d45714862d20c8c275813a9ac33fc0f8422397d487503617af473460e754728"))
    run = json.loads(verified(base/"rank_advance_worker/summary.json",
        "bea3782169a779d520775580c59b14d8be705386421522eb6f9994556c4d18d0"))["stats"]
    expected = profile["stats"]
    check(run["ranks"]==240 and run["transfer"]==expected["transfers"]==9
          and run["fixed"]==expected["fixed"]==2 and run["selectable"]==expected["selectable"]==9
          and run["splits"]==21 and run["ordering"]==2 and run["boon_axes"]==35
          and run["refused"]==22 and run["prior"]==5,"score advancement replay")
    sources=set(profile["sources"])
    check(len(sources)==16 and sources<=result.keys(),"score advancement evidence")
    for k in sources:
        previous=result[k]["related_capability"]
        link="score advancement / capped increase replay"
        check(link not in previous,"repeated advancement reference")
        result[k]["related_capability"]=f"{previous} | {link}" if previous else link
    return result


def rank_feat_choices(result):
    """Attach evidence about eligibility without counting a benefit as executed."""
    base = HERE.parent / "foundations"
    profile = json.loads(verified(base/"rank_feat_choices/summary.json",
        "ac89ff37cd9d208faa561de7e98fd0552cab6d8d0bd46d267b30f5ec62871365"))
    run = json.loads(verified(base/"rank_feat_worker/summary.json",
        "ba0fc0f1cff58c41255577f76d3d3910e0041d8cf93633082632dd13ff5d5113"))["stats"]
    expected = profile["stats"]
    check(run["ranks"]==240 and run["transfer"]==11 and run["awards"]==expected["occurrences"]==72
          and run["candidates"]==expected["definitions"]==17 and run["refused"]==33
          and run["variants"]==3 and run["accepted"]==5032 and run["unknown"]==2,"elective replay")
    sources=set(profile["sources"])
    pending=set(json.loads(verified(base/"rank_feat_choices/roles.json",
        "95e4a9f1f7350a4ee351fdfc48364a9d8944123a436d98d994933eb988fbb568"))["conditional"])
    check(len(sources)==64 and sources<=result.keys() and len(pending)==4 and pending<sources,"elective evidence")
    for k in sources:
        previous=result[k]["related_capability"]
        link="elective replay / "+("exceptional source held" if k in pending else "qualification evidence")
        check("elective replay / " not in previous,"repeated elective evidence")
        result[k]["related_capability"]=f"{previous} | {link}" if previous else link
    return result


def rank_grant_choices(result):
    """Link observed choices without promoting whole abilities or tools."""
    base = HERE.parent / "foundations"
    profile = json.loads(verified(base/"rank_grant_choices/summary.json",
        "d3d9a703192570f5b853dd98c1917fb7b23ccbe7fdf8aa22af31f7644517570d"))
    run = json.loads(verified(base/"rank_grant_worker/summary.json",
        "de0de68bf564aadbb1e4fac5d51a921e756fe3b6ca846d2b98b72096bb3c5b4c"))["stats"]
    expected = profile["stats"]
    check(run["choices"]==26235 and run["mixed"]==17649 and run["ranks"]==240
          and run["transfer"]==expected["transfers"]==8 and run["awards"]==expected["occurrences"]==12
          and run["refused"]==24 and run["overlaps"]==5410, "grant replay")
    check(len(set(profile["sources"]))==44 and set(profile["sources"])<=result.keys(),"grant evidence")
    for k in profile["sources"]:
        previous=result[k]["related_capability"]
        link="training grant replay / observed awards"
        check(link not in previous,"repeated award evidence")
        result[k]["related_capability"]=f"{previous} | {link}" if previous else link
    return result


def rank_skills(result):
    """Preserve construction status and link the verified core contributions."""
    base = HERE.parent / "foundations"
    profile = json.loads(verified(base/"rank_skills/summary.json",
        "7c39799de76c9ac0bec7896d916fc1b21922344bfa28d959a32611ea73947e26"))
    replay = json.loads(verified(base/"rank_skill_worker/summary.json",
        "dca05c1efe106704ad48cfb17d9e9e4465299a6d3bfe2fb991d18ab8b5cd02dd"))["stats"]
    expected = profile["stats"]
    check(replay["choices"]==expected["choices"]==5032 and replay["overlaps"]==expected["overlaps"]==1628
          and replay["values"]==expected["axes"]*replay["choices"] and replay["refused"]==120
          and replay["transfer"]==expected["transfers"]==10, "skill replay")
    check(len(set(profile["sources"]))==51 and set(profile["sources"])<=result.keys(),"training evidence")
    for k in profile["sources"]:
        previous=result[k]["related_capability"]
        link="starting skill replay / core contributions"
        check(link not in previous,"repeated skill evidence")
        result[k]["related_capability"]=f"{previous} | {link}" if previous else link
    return result


def rank_scores(result):
    """Link the assignment proofs separately from whole character coverage."""
    base = HERE.parent / "foundations"
    roles = json.loads(verified(base/"rank_scores/roles.json",
        "916af184c99de1feb9ff7c41ea1a4e865a45764490322da38c75bb757663dab2"))
    profile = json.loads(verified(base/"rank_scores/summary.json",
        "3e7609abc8ff7a59d3c624b20f0df910c0cc4aa28cf45000a726bf1318d658c3"))
    stats = json.loads(verified(base/"rank_score_worker/summary.json",
        "369678f039812b2dc9da7baa8d3f890faad5093cf05339a1d1c28b97f5ca61dc"))["stats"]
    check(stats["array"] == profile["stats"]["array"]*stats["adjustments"]
          and stats["affordable"]==191587 and stats["points"]==262144
          and stats["rolls"]==1296 and stats["refused"]==185,"starting value replay")
    check(set(profile["owners"])=={k for k,r in result.items() if r["kind"]==roles["family"]},
          "incomplete allocation owners")
    for k,role in [(v,k) for k,v in roles.items() if k!="family"]+[(k,"domain") for k in profile["owners"]]:
        previous=result[k]["related_capability"]
        check("starting score replay / " not in previous,"repeated allocation evidence")
        link="starting score replay / "+role
        result[k]["related_capability"]=f"{previous} | {link}" if previous else link
    return result


def rank_funding(result):
    """A verified cost and benefit operand never upgrades a whole action."""
    base = HERE.parent / "foundations"
    spec = json.loads(verified(base/"rank_funding/summary.json",
        "ae08ab59a58e3869de89fd61d6954fb885b5fcc52b7e8725acb0b0281e25f7eb"))
    replay = json.loads(verified(base/"rank_funding_worker/summary.json",
        "18a4d0307903a353c66b58665ee9987f4b23988f244d2035dae3e03fb6b09e13"))
    check(spec["trace"]==replay["trace"] and replay["stats"]["depleted"]==100
          and len(spec["bindings"])==5, "payment replay drift")
    for pool,b in spec["bindings"].items():
        row=result[b["source"]]
        previous=row["related_capability"]
        check("funding replay / " not in previous and pool in result, "funding link")
        if b["basis"]=="limit":
            check("limit replay / " in result[pool]["related_capability"],"unlinked capacity")
        details=[pool,b["basis"]]
        if b["benefit"]:
            details.append(b["benefit"])
        entry="funding replay / "+" / ".join(details)
        row["related_capability"]=f"{previous} | {entry}" if previous else entry
    return result


def rank_allowances(result,path):
    """Keep each earlier funded-action link alongside the source-owned limit."""
    from semantic_lifting.gold_space import read_gold
    from semantic_lifting.progression import compile_ranks
    from semantic_lifting.reviewed import canonical, digest

    base = HERE.parent / "foundations"
    proof=json.loads(verified(base/"rank_allowances/summary.json",
        "0b71cd452041243d0c7ee9f49e6fbfdc651aff78fcc9941e5ee893e5faecfd6d"))
    replay=json.loads(verified(base/"rank_allowance_worker/summary.json",
        "3dc7f7c330136d30af47c45e7f5efafbe4cbc6795a2768db6f3f80ca3444401c"))
    check(path,"set SRD_ALLOWANCE_GOLD to the verified allowance graph")
    graph,_=read_gold(verified(Path(path),proof["revision"]),proof["revision"])
    program=compile_ranks(graph)
    check(proof["program"]==replay["program"]==digest(canonical(program))
          and proof["trace"]==replay["trace"],"limit mismatch")
    limits=program["ports"]["progression"]["allowances"]
    check(len(limits)==8,"limit population")
    for key,term in limits.items():
        row=result[key]
        old=row.get("related_capability")
        check(old in ("","level one funded actions") and row["feature_owner"]==term["owner"]
              and row["feature_ranks"]==str(term["rank"]),"limit owner")
        link=f"limit replay / {term['column']}"
        row["related_capability"]=f"{old} | {link}" if old else link
    return result


def rank_training(result,path):
    """Verify every dependency without replacing earlier entry and growth links."""
    from semantic_lifting.gold_space import read_gold
    from semantic_lifting.progression import compile_ranks
    from semantic_lifting.reviewed import canonical, digest

    base = HERE.parent / "foundations"
    proof=json.loads(verified(base/"rank_training/summary.json",
        "bce0f2735dad8d468af02e688cc3cd5a06ecc97521441fb75693827439d6bebd"))
    replay=json.loads(verified(base/"rank_training_worker/summary.json",
        "d597c417c42acb13f26bb0825d61ada401f3c1507ca50e09b5588457a887ebee"))
    check(path,"set SRD_TRAINING_GOLD to the local verified training graph")
    graph,_=read_gold(verified(Path(path),proof["revision"]),proof["revision"])
    program=compile_ranks(graph)
    check(proof["program"]==replay["program"]==digest(canonical(program))
          and proof["trace"]==replay["trace"],"training mismatch")
    refs=set()
    changed=set()
    for e in graph.edges:
        p=e["predicate"]
        if not p.startswith("training_"):
            continue
        key=e["object"]
        refs.add(key)
        if p=="training_initial":
            refs.update([e["subject"],e["entry"]])
            continue
        if p=="training_basis" and e["role"] in ("total","modifier"):
            continue
        label={"training_basis":e.get("role"),"training_axis":"axis","training_gain":"passive"}[p]
        row=result[key]
        check(not row.get("related_capability") and row["status"]=="unassessed","training collision")
        row["related_capability"]="class save replay / "+label
        changed.add(key)
    check(len(changed)==14 and len(refs)==52 and refs<=result.keys()
          and len(program["ports"]["progression"]["training"]["initial"])==12,"training population")
    return result


def rank_options(result,program):
    """Each reviewed option has a class-local rank. It is never an automatic grant."""
    from semantic_lifting.reviewed import canonical, digest

    report=json.loads(verified(HERE.parent / "foundations/rank_observations/summary.json",
             "e13134cc75f089057f4d3af10fc50afffc32093ab230928c18b6c55e6e076bed"))
    check(digest(canonical(program))==report["program"],"choice program")
    options=set()
    for owner,schedule in program["ports"]["progression"]["branches"].items():
        for key,title in schedule["branches"].items():
            row=result[key]
            check(row["kind"]=="subclass" and row["name"]==title
                  and not row.get("related_capability") and row["status"]=="unassessed","option scope")
            row["related_capability"]=f"option replay / {owner} / due at {schedule['at']}"
            options.add(key)
    check(len(options)==12 and options=={key for key,row in result.items() if row["kind"]=="subclass"},
          "option population")
    return result


def rank_branches(result,path):
    """Index the twelve choice rules. Existing per-record heading links remain authoritative."""
    from semantic_lifting.gold_space import read_gold
    from semantic_lifting.progression import compile_ranks
    from semantic_lifting.reviewed import canonical, digest

    base = HERE.parent / "foundations"
    proof = json.loads(verified(base / "rank_branches/summary.json",
          "46c6760df25b23e389fba1ea1fd2ff2cd4ebff10311bf1cf57e686c83a4883df"))
    replay = json.loads(verified(base / "rank_branch_worker/summary.json",
          "0d564649f7e847932f955b0e012ef82c92b010ac63de93999a2673f359197ecb"))
    check(path,"set SRD_BRANCH_GOLD to the verified local schedule projection")
    graph,_ = read_gold(verified(Path(path),proof["revision"]),proof["revision"])
    program = compile_ranks(graph)
    check(proof["program"]==replay["program"]==digest(canonical(program))
          and proof["trace"]==replay["trace"], "schedule mismatch")
    schedules=program["ports"]["progression"]["branches"]
    records={}
    for key,schedule in schedules.items():
        row=result[schedule["choice"]]
        check(not row.get("related_capability") and row["status"]=="unassessed"
              and row["feature_owner"]==key, "choice collision")
        row["related_capability"]=f"milestone replay / {key} / choice at {schedule['at']}"
        for anchor,definition in schedule["definitions"].items():
            for ref in definition["refs"]:
                check(ref not in records,"duplicate feature binding")
                records[ref]=anchor
    check(len(schedules)==12 and len(records)==413
          and records=={k:r["feature_anchor"] for k,r in result.items() if r.get("feature_anchor")},
          "schedule coverage")
    return result


def rank_changes(result,path):
    """Trace both witnesses without promoting ordinary choices to grants."""
    from semantic_lifting.gold_space import read_gold
    from semantic_lifting.progression import compile_ranks
    from semantic_lifting.reviewed import canonical, digest

    base = HERE.parent / "foundations"
    proof = json.loads(verified(base / "rank_changes/summary.json",
          "0d52a4a436681f5af196cebf10039b5044c48384d37cec67f544d76d189b768a"))
    replay = json.loads(verified(base / "rank_change_worker/summary.json",
          "b6ea11d3780fcb17ed532bad8cae6133e76370b19a6eb4ec60fd323386e1c2cd"))
    check(path,"set SRD_CHANGE_GOLD to the verified local change projection")
    graph,_ = read_gold(verified(Path(path),proof["revision"]),proof["revision"])
    program = compile_ranks(graph)
    check(proof["program"]==replay["program"]==digest(canonical(program)),
          "change mismatch")
    rules = program["ports"]["progression"]["selection"]["changes"]
    seen=set()
    for e in graph.edges:
        if e["predicate"]!="selection_change":
            continue
        owner=e["subject"]
        rule=rules[owner]
        for field in ("object","summary"):
            key=e[field]
            row=result[key]
            check(not row.get("related_capability") and row["status"]=="unassessed",
                  "replacement claim collision")
            seen.add(key)
            row["related_capability"]=("change replay / "+field+" / "+owner+" / "+
                                      rule["event"]+" / "+rule["limit"])
    check(len(seen)==2*len(rules)==16, "change witnesses")
    return result


def rank_selection(result,path):
    """Attach comparison evidence to source relationships without changing credits."""
    from semantic_lifting.gold_space import read_gold
    from semantic_lifting.progression import compile_ranks
    from semantic_lifting.reviewed import canonical, digest

    base = HERE.parent / "foundations"
    proof = json.loads(verified(base / "rank_selections/summary.json",
          "2ae63cb278e281aa39f2203cac069b318eb7de5e96442b716019bb47c615682b"))
    replay = json.loads(verified(base / "rank_selection_worker/summary.json",
          "85cd500084971dc0f03476c148c1cc4a745aae01b4d425b47c7e4efe1a2adbe4"))
    check(path,"set SRD_SELECTION_GOLD to the verified local selection projection")
    graph,_ = read_gold(verified(Path(path),proof["revision"]),proof["revision"])
    program = compile_ranks(graph)
    check(proof["trace"] == replay["trace"] and
          proof["program"] == replay["program"] == digest(canonical(program)),
          "selection mismatch")
    choices = program["ports"]["progression"]["selection"]
    check(set(choices["labels"]) == {k for k,v in result.items() if v["kind"] == "spell"},
          "choice definition drift")
    roles = {}
    for key,node in graph.nodes.items():
        if "selection_witness" in node:
            owner, = graph.links(key,"class_list_for")
            roles[key] = f"list / {owner} / tier {node['list_tier']}"
        spec = node.get("rank_policy",{}).get("selection")
        if spec:
            roles[spec["scope"]] = "scope"
            roles[spec["higher"]] = "higher"
    for e in graph.edges:
        if e["predicate"] == "selection_limits":
            group = choices["sources"][e["subject"]]
            roles[e["object"]] = (f"limits / {len(group['options'])} aligned / "
                                  f"{len(group['holds'])} unresolved")
    check(len(roles)==84, "selection ownership")
    for key,role in roles.items():
        row = result[key]
        check(not row.get("related_capability") and row["status"]=="unassessed",
              "selection claim collision")
        row["related_capability"]="selection replay / "+role
    return result


def rank_pools(result, path):
    """Require both coverage receipts. A verified maximum does not admit a payment."""
    from semantic_lifting.gold_space import read_gold
    from semantic_lifting.progression import compile_ranks
    from semantic_lifting.reviewed import canonical, digest
    base = HERE.parent / "foundations"
    proof = json.loads(verified(base / "rank_pools/summary.json",
          "556a75f1e15407fabcafb221dd2ebaf108f37b065257f811a0a13697e4f1cbfa"))
    replay = json.loads(verified(base / "rank_pool_worker/summary.json",
          "5983d7ec412abaa1626a679421245edb7a33012f6209efac06f12bf9bf7aeb1b"))
    check(path,"set SRD_POOL_GOLD to the verified capacity projection")
    graph,_ = read_gold(verified(Path(path),proof["revision"]),proof["revision"])
    check(proof["trace"] == replay["trace"] and
          proof["program"] == replay["program"] == digest(canonical(compile_ranks(graph))),
          "capacity mismatch")
    roles = {e["object"]:e["predicate"][5:] for e in graph.edges
             if e["predicate"] in {"pool_policy","pool_scope","pool_schedule",
                                   "pool_contributes","pool_independent"}}
    check(len(roles) == 3 + proof["stats"]["sources"], "capacity ownership")
    for key, role in roles.items():
        row = result[key]
        check(not row.get("related_capability") and row["status"]=="unassessed",
              "capacity claim collision")
        row["related_capability"]="slot capacity replay / "+role
    return result


def rank_entry(result, path):
    """Join only reviewed dependencies. Source columns retain original provenance."""
    from semantic_lifting.gold_space import read_gold
    from semantic_lifting.progression import compile_ranks
    from semantic_lifting.reviewed import canonical, digest

    proof = json.loads(verified(HERE.parent / "foundations/rank_entry/summary.json",
                                "001cd8175049e7cda8d2afc27e629938d89c276267da2b0c52a4129c81194376"))
    worker = json.loads(verified(HERE.parent / "foundations/rank_entry_worker/summary.json",
                                 "30477cffbb56fd8869a962978738f50e2a083c2ae78de81528569b34841ff016"))
    check(all(worker[k] == proof[k] for k in ("trace", "program"))
          and worker["stats"]["decisions"] == proof["stats"]["decisions"], "entry replay mismatch")
    check(path, "set SRD_ENTRY_GOLD to the verified entry projection")
    graph, _ = read_gold(verified(Path(path), proof["revision"]), proof["revision"])
    program = compile_ranks(graph)
    check(digest(canonical(program)) == proof["program"], "entry program drift")
    tracks = program["ports"]["progression"]["entry"]["clauses"]
    check(set(tracks) == {k for k,r in result.items() if r.get("source_family") == "class"},
          "entry ownership drift")
    roles = {k:"group" for k in tracks}
    for track in tracks:
        for edge, role in (("entry_source", "source"), ("entry_traits", "traits")):
            (key,) = graph.links(track, edge)
            check(key not in roles, "overlapping entry owner")
            roles[key] = role
    (policy,) = [k for k,n in graph.nodes.items() if "entry_binding" in n]
    roles[policy] = "threshold"
    roles[graph.nodes[policy]["entry_binding"]["table"]] = "overview"
    check(len(roles) == 3*proof["stats"]["tracks"]+2, "entry dependency count")
    for key, role in roles.items():
        row = result[key]
        check(not row.get("related_capability") and row["status"]=="unassessed",
              "entry claim collision")
        row["related_capability"]="entry score replay / "+role
    return result


def rank_axes(result):
    """Attach coordinate evidence without admitting any character or capability."""
    base = HERE.parent / "foundations/rank_axes"
    receipt = json.loads(verified(base / "summary.json",
        "af61b481dd4f0fb6d5edce2e22f435eebf5092ce7fdb643a4f9deefd8423047d"))
    spec = json.loads((base / "roles.json").read_bytes())
    check(sha256(json.dumps(spec, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
          == receipt["policy"], "rank policy drift")
    tracks = {r["progression_table"] for r in result.values() if r.get("source_family") == "class"}
    check(len(tracks) + 1 == receipt["stats"]["tables"] and
          tracks == {k for k, r in result.items() if r.get("roles") == "progression|class"},
          "rank track drift")
    roles = {k: "local lookup" for k in tracks}
    roles[spec["root"]] = "total lookup"
    roles.update({key: "basis " + role for role, key in spec["rules"].items()})
    check(len(roles) == 20 and roles.keys() <= result.keys(), "rank ownership drift")
    for key, role in roles.items():
        row = result[key]
        check(not row.get("related_capability") and row["status"] == "unassessed",
              "rank claim collision")
        row["related_capability"] = "rank coordinates / " + role
    return result


def graph_composition(result):
    """Preserve prior proof identities alongside the frozen joint compilation."""
    proof = json.loads(verified(HERE.parent / "foundations/graph_composition/summary.json",
                                "6bc86b4ba15be148a65b990da69212b61f78e88b82c9ca241a9535b5d2138438"))
    programs = proof["programs"]
    check(programs.keys() <= result.keys(), "joint program scope")
    check({k for k in programs if result[k]["status"] == "partial"} == set(proof["partial"]),
          "joint partial scope")
    check({k for k in programs if result[k]["program_sha256"] != programs[k]}
          == set(proof["distinct_receipts"]), "joint receipt drift")
    equipment = json.loads(verified(HERE.parent / "equipment/transfer-receipt.json",
                                    EQUIPMENT_TRANSFER))
    check(all(equipment["programs"][k] == programs[k] for k in proof["distinct_receipts"]),
          "equipment receipt drift")
    check({k for k, row in result.items() if row["kind"] == "spell"
           and row["status"] == "constructed"} ==
          {k for k in programs if result[k]["kind"] == "spell" and k not in proof["partial"]},
          "joint spell population drift")
    for k, row in result.items():
        row["joint_program_sha256"] = programs.get(k, "")
    return result


def encode(result, *, fields=FIELDS):
    out = io.StringIO()
    w = csv.DictWriter(out, fieldnames=fields, lineterminator="\n")
    w.writeheader()
    for v in sorted(
        result.values(),
        key=lambda r: (r["kind"] != "spell", r["kind"], r["name"], r["id"]),
    ):
        w.writerow(v)
    return out.getvalue()


def interaction_stage(stage):
    return family_folder(stage) != "linked"


def family_folder(stage):
    if stage.split("-")[0] in {"predicates", "entities", "enclosures", "integration"}:
        return "context"
    family = stage.split("-")[0]
    if family in {"communication", "movement", "control", "synthesis"}:
        return "agency"
    if family in {"wards", "detection", "illusions", "convergence"}:
        return "interaction"
    return "linked"


def paired(first, second, pin):
    raw = verified(first, pin)
    check(raw == verified(second, pin), "trial mismatch")
    return json.loads(raw)


def observed_modes(directory, final, proofs):
    raw = (directory / (final + "17.compiled")).read_bytes()
    check(
        raw == (directory / (final + "71.compiled")).read_bytes(), "different programs"
    )
    rows = json.loads(raw)["rows"]
    modes = {}
    for k, proof in proofs.items():
        spec = rows[k]["program"]
        encoded = json.dumps(
            spec, ensure_ascii=False, sort_keys=True, separators=(",", ":")
        ).encode()
        check(
            not spec["held"] and sha256(encoded).hexdigest() == proof["program"],
            "program proof mismatch",
        )
        modes[k] = joined(spec["activation"])
    return modes


def refresh(
    gold,
    first,
    second,
    transfer_a,
    transfer_b,
    trial_a,
    trial_b,
    alias_a,
    alias_b,
    control_a,
    control_b,
    area_a,
    area_b,
    area_gold,
    held_a,
    held_b,
    motion_a,
    motion_b,
    cloud_a,
    cloud_b,
    final_a,
    final_b,
    final_gold,
    directory,
):
    report = verified(first, REPORT)
    check(report == verified(second, REPORT), "replay mismatch")
    replay = verified(transfer_a, OCCURRENCES)
    check(replay == verified(transfer_b, OCCURRENCES), "transfer mismatch")
    latest = json.loads(replay)
    verified(gold, latest["graph"])
    control = paired(control_a, control_b, AREA_CONTROL)
    areas = paired(area_a, area_b, AREA_TRANSFER)
    check(
        control["new"] == areas["new"] and len(areas["transferred"]) == 12,
        "area transfer",
    )
    verified(area_gold, areas["graph"])
    initial = paired(cloud_a, cloud_b, CLOUD_CONTROL)
    clouds = paired(final_a, final_b, CLOUD_TRANSFER)
    check(
        len(initial["new"]) == 1
        and len(clouds["new"]) == 2
        and initial["new"].items() <= clouds["new"].items()
        and clouds["roots"] == 339
        and clouds["records"] == 81,
        "moving area transfer",
    )
    verified(final_gold, clouds["graph"])

    def root(stage):
        return (
            directory.parent / family_folder(stage)
            if interaction_stage(stage)
            else directory
        )

    linked = {
        stage: paired(root(stage) / (stage + "17"), root(stage) / (stage + "71"), pin)
        for stage, pin in LINKED.items()
    }
    final = list(linked)[-1]
    return render(
        json.loads(verified(root(final) / (final + "17.gold"), linked[final]["graph"]))[
            "graph"
        ],
        json.loads(report),
        annotations(),
        latest,
        paired(trial_a, trial_b, HELD260),
        paired(alias_a, alias_b, ALIASES),
        areas,
        paired(held_a, held_b, HELD259),
        paired(motion_a, motion_b, MOTION),
        clouds,
        linked,
        observed_modes(root(final), final, linked[final]["qualified"]),
        offered(directory.parent / "direction"),
        equipped(directory.parent / "equipment"),
    )


if __name__ == "__main__":
    sys.stdout.write(refresh(*map(Path, sys.argv[1:])))
