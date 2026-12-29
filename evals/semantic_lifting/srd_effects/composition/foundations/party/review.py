"""Join reviewed obligations with the frozen graph, catalog and host observations."""

import csv
import json
from collections import Counter
from dataclasses import asdict
from pathlib import Path

from builds import CLASS, WEAPON
from sheets import LIST, check, label
from vocabulary import OPS, Obligation, contrast

HERE = Path(__file__).resolve().parent
# Port, real component witness and limit. Presence alone never certifies coverage.
C = "lifecycle/subscriptions/life/composition/"
ROUTES = {
    "sheet": (
        "lifecycle/subscriptions/life/applicability.rs",
        "fn need(",
        "combat_mechanics.py",
        "prepare_accepted_snapshot",
        "Snapshot inputs only. Generation and automatic refresh unproved.",
    ),
    "checks": (
        C + "economy/standard/checks.rs",
        "fn test(",
        "standard_actions.py",
        "def check_facts",
        "Standard checks only. Each additional source needs its own applicability proof.",
    ),
    "feature": (
        C + "economy/activated.rs",
        "fn project(",
        "activations.py",
        "def eligibility",
        "Related activation plumbing. No verified grant and full outcome for this feature.",
    ),
    "life": (
        "lifecycle/subscriptions/life.rs",
        "fn resolve(",
        "cast_commit.py",
        "def change",
        "Life provider on supported paths. Trait binding and cross-provider propagation unproved.",
    ),
    "turn": (
        C + "economy.rs",
        "fn project(",
        "action_economy.py",
        "def summary",
        "Opening budget checked. No party spend or undo replay.",
    ),
    "rest": (
        "lifecycle/subscriptions/life.rs",
        "fn restored_hp(",
        "cast_commit.py",
        "def change",
        "HP change is adjacent. No complete rest event or recovery fan-out verified.",
    ),
    "casting": (
        C + "activation.rs",
        "fn authorize(",
        "combat_cast.py",
        "def bind",
        "Source screen only. Needs accepted field evidence, resource and provider-specific checks.",
    ),
    "attack": (
        "lifecycle/subscriptions/life/applicability/interactions/attacks.rs",
        "fn hit_effect(",
        "combat_cast.py",
        "def applicability",
        "Related attack provider. No proof across all weapon or spell branches.",
    ),
    "inventory": (
        C + "items.rs",
        "fn resolve(",
        "player_inventory/recognition.py",
        "def recognize",
        "Reviewed items only. No claim of general inventory simulation.",
    ),
    "weapon": (
        C + "linked/interaction/offer/equipment.rs",
        "fn resolve(",
        "combat_items.py",
        "def resolve",
        "Base provider. Accepted equipment and stock still required.",
    ),
    "mastery": (
        C + "linked/interaction/offer/equipment/mastery.rs",
        "fn apply(",
        "combat_items.py",
        "mastered=False",
        "Host disables mastery on this path.",
    ),
    "menu": (
        C + "economy/standard.rs",
        "fn evaluate(",
        "standard_actions.py",
        "def inspect",
        "Menu and form only. See catalog scope.",
    ),
    "movement": (
        C + "economy/standard/movement.rs",
        "fn resolve(",
        "standard_actions.py",
        "def movement",
        "Movement component. Path and special exceptions need evidence.",
    ),
    "sight": (
        "illumination.rs",
        "fn observe",
        "combat_illumination.py",
        "def observe",
        "Observed illumination only. Innate sense binding unproved.",
    ),
    "dash": (
        C + "economy/standard.rs",
        "fn evaluate(",
        "standard_program.py",
        "def project",
        "Actor speed projected through worker. No commit.",
    ),
}
FORMS = {
    "action_attack": "Equip or unequip with attack. Use equipped provider or strike, grapple or shove.",
    "action_dash": "Gain additional movement equal to current speed.",
    "action_dodge": "Disadvantage on visible incoming attacks and advantage on Dexterity saves until next start unless incapacitated or speed zero.",
    "action_disengage": "Protect own movement from opportunity attacks this turn.",
    "action_help": "Assist proficient check or distract adjacent enemy for ally’s next attack before own next start. First aid Medicine DC 10 to stabilize.",
    "action_hide": "Require concealment and no hostile sight. Stealth DC 15. Keep total for discovery. End on discovery, loud sound, attack roll or verbal casting.",
    "action_influence": "Willing complies, unwilling declines. Hesitant check with attitude, default DC higher of 15 or Intelligence score. After failure wait 24 hours or GM interval.",
    "magic_action": "Delegate to granted spell, item or magical feature with its own price and targets.",
    "action_ready": "Choose perceptible trigger and response before next turn. React just after trigger or ignore. Prepay action spell and hold concentration.",
    "action_search": "Use Wisdom skill to discover obscured information including hidden creatures.",
    "action_study": "Intelligence skill by topic and evidence.",
    "action_utilize": "Use eligible object or obtain GM outcome.",
}
EXTRA = {
    "action_ready": "listen grant expire",
    "action_attack": "sample compare",
    "action_dodge": "modify expire",
    "action_help": "modify expire",
    "action_hide": "sample compare expire",
    "action_influence": "sample compare",
    "action_search": "sample compare",
    "action_study": "sample compare",
    "action_disengage": "expire",
    "action_dash": "derive",
    "magic_action": "grant",
    "action_utilize": "choose",
}


def lines(file):
    for n, line in enumerate((HERE / file).read_text().splitlines(), 1):
        if line and not line.startswith("#"):
            yield n, line.split("|")


def select(s):
    keys = {
        "all",
        s["job"],
        s["origin"],
        s["species"],
        s["background"],
        s["feat"],
        *s["gear"],
    }
    if s["slots"]:
        keys.add("cast")
    if s["feat"].startswith("Magic Initiate"):
        keys.add("initiate")
    if s["species"] == "Human":
        keys.add("Alert")
    if set(s["gear"]) & {"Handaxe", "Dagger"}:
        keys.add("light")
    keys.update(WEAPON[x][-1] for x in s["master"])
    return keys


def obligations(s, rows, spells, observed, seen):
    job = s["job"]
    code = job.lower()
    page = CLASS[job][0]

    def add(authority, pp, ids, ops, route, rule, screen=""):
        return (
            Obligation(s["name"], authority, rule, tuple(ops.split()), str(pp)),
            ids.split(),
            route,
            screen,
        )

    for n, (owner, pp, ids, ops, route, rule) in lines("clauses.txt"):
        if owner in select(s):
            seen.add(n)
            yield add(owner, pp, ids, ops, route, rule)
    core = "wizard_traits" if job == "Wizard" else code + "_core"
    yield add(
        job,
        page,
        core + " " + code + "_progression",
        "choose grant",
        "sheet",
        "Class training, hit die, saves, selected skills, tools and cash. See sheet for values.",
    )
    bg = s["background"]
    yield add(
        bg,
        83,
        "sage_origin" if bg == "Sage" else "background_" + bg.lower(),
        "choose grant",
        "sheet",
        "Origin skill, tool and feat grants. " + s["feat"] + ".",
    )
    if s["sight"]:
        yield add(
            s["species"],
            "84-86,180",
            s["species"].lower() + "_darkvision glossary_darkvision",
            "observe guard modify",
            "sight",
            f"Darkvision {s['sight']} ft. Dim counts as bright, darkness as gray dim.",
        )
    if s["master"]:
        key = ("barb" if job == "Barbarian" else code) + "_weapon_mastery"
        swap = "one" if job in ("Barbarian", "Fighter") else "the choices"
        yield add(
            job,
            f"{page}-{page + 2},90",
            key + " weapon_mastery_permission",
            "choose grant recover",
            "mastery",
            f"Master {', '.join(s['master'])}. Can change {swap} after long rest.",
        )
    if s["slots"]:
        terms = {
            "Warlock": "Short or long rest.",
            "Paladin": "Long rest. Replace one prepared spell then.",
            "Ranger": "Long rest. Replace one prepared spell then.",
            "Cleric": "Long rest. Reprepare from list then.",
            "Druid": "Long rest. Reprepare from list then.",
            "Wizard": "Long rest. Reprepare from book and may exchange one Wizard cantrip then.",
        }
        focus = {
            "Cleric": "Holy Symbol",
            "Druid": "Druidic",
            "Paladin": "Holy Symbol",
            "Ranger": "Druidic",
            "Bard": "musical instrument",
            "Wizard": "Arcane or spellbook",
        }.get(job, "Arcane")
        keys = (
            "warlock_pact_magic warlock_pact_slots"
            if job == "Warlock"
            else code + "_spellcasting " + code + "_spell_slots"
        )
        if job == "Druid":
            keys = "druid_spellcasting_scope druid_spell_slots"
        recovery, _, replacement = terms.get(job, "Long rest.").partition(". ")
        yield add(
            job,
            f"{page}-{page + 2},{LIST[job]}",
            keys + " " + code + "_spell_focus",
            "choose grant pay recover",
            "casting",
            f"Regain spent slots on a {recovery.lower().rstrip('.')}. "
            + (replacement + " " if replacement else "")
            + f"Eligible class focus · {focus}. Additional grants stay outside preparation count.",
        )
    magic = {name: (ops, rule) for _, (name, ops, rule) in lines("magic.txt")}
    for g in s["grants"]:
        for mode in ["cantrips", "prepared", "book_only"]:
            for key in g[mode]:
                row = spells[key]
                ops, rule = magic[row["name"]]
                source = g["source"]
                state = observed["magic"][source + "/" + key]
                text = f"{row['name']} ({label(mode)}) · {row['time']} · {row['range']} · {row['components']} · {row['duration']}. {rule}"
                yield add(
                    source,
                    row["pdf_pages"].replace("|", ","),
                    row["id"],
                    "grant observe guard pay apply " + ops,
                    "casting",
                    text,
                    state,
                )
    seen_rules = json.loads((HERE.parent / "relationships.json").read_text())["rules"]
    for key, rule in FORMS.items():
        links = sorted({term for links in seen_rules[key].values() for term in links})
        row = rows[key]
        yield add(
            row["name"],
            row["pdf_pages"].replace("|", ","),
            " ".join([key] + links),
            "observe guard pay apply " + EXTRA[key],
            "dash" if key == "action_dash" else "menu",
            rule,
        )


def audit(out, sheets, rows, spells, graph, counts, observations, book):
    from compare import ENGINE, SVC
    from verify import verify

    verify(graph, sheets)
    from sheets import routes
    from vocabulary import shared_example

    for sheet in sheets:
        sheet["leveled_routes"] = routes(sheet)
    shared_example()
    import unittest

    from controls import Checks

    Checks.sheets = sheets
    Checks.spells = spells
    Checks.book = book
    if (
        not unittest.TextTestRunner()
        .run(unittest.defaultTestLoader.loadTestsFromTestCase(Checks))
        .wasSuccessful()
    ):
        raise ValueError("negative controls failed")
    for rust, fn, buddy, defn, _ in ROUTES.values():
        check(fn in (ENGINE / "src" / rust).read_text(), fn)
        check(defn in (SVC / buddy).read_text(), defn)
    records = []
    seen = set()
    used = set()
    for s in sheets:
        for ob, ids, route, screen in obligations(
            s, rows, spells, observations[s["name"]], seen
        ):
            missing = []
            cited = {}
            fields = []
            for key in ids:
                refs = sorted(graph.links(key, "supported_by"))
                if (
                    key not in graph.nodes
                    or not refs
                    or not all(
                        ref in graph.evidence or ref.startswith("pdf:") for ref in refs
                    )
                ):
                    missing.append(key)
                else:
                    cited[key] = refs
                    if graph.nodes[key].get("mechanics"):
                        fields.append(key)
            related = [rows[k] for k in ids if k in rows]
            used.update(k["id"] for k in related if k["kind"] == "spell")
            # A catalog match records its own scope only, never grants a sheet action.
            records.append(
                dict(
                    **asdict(ob),
                    gold=cited,
                    unverified=missing,
                    structured=fields,
                    route=route,
                    catalog={r["id"]: [r["status"], r["remaining"]] for r in related},
                    screen=screen,
                    live="unverified",
                )
            )
    check(seen == {i for i, _ in lines("clauses.txt")}, "unused reviewed clause")
    check(
        {rows[k]["name"] for k in used} == {a for _, (a, _, _) in lines("magic.txt")},
        "unused spell review",
    )
    check(set(ROUTES) == {r["route"] for r in records}, "unused route")
    check(
        len({(r["owner"], r["authority"], r["rule"]) for r in records}) == len(records),
        "duplicate",
    )
    actors = {
        op: sorted({r["owner"] for r in records if op in r["operations"]}) for op in OPS
    }
    alt = contrast()
    check(
        all(actors.values()) and {x for ob in alt for x in ob.operations} == set(OPS),
        "contrast",
    )
    result = dict(
        **counts,
        characters=len(sheets),
        classes=len({s["job"] for s in sheets}),
        species=len({s["species"] for s in sheets}),
        obligations=len(records),
        operations=len(actors),
        contrast=len(alt),
        gold_nodes=len(graph.nodes),
        catalog_rows=len(rows),
    )
    summary = dict(
        result,
        actors_per_operation={k: len(v) for k, v in actors.items()},
        routes=Counter(r["route"] for r in records),
        distinct_spells=Counter(rows[k]["status"] for k in sorted(used)),
        source_screen=Counter(r["screen"] for r in records if r["screen"]),
        unverified=sorted({k for r in records for k in r["unverified"]}),
        cited_nodes=len({k for r in records for k in r["gold"]}),
        mechanics_field=len({k for r in records for k in r["structured"]}),
        missing_rows=sum(bool(r["unverified"]) for r in records),
        owners=Counter(r["owner"] for r in records),
    )
    out.mkdir(parents=True, exist_ok=True)
    for name, data in [
        ("summary", summary),
        ("characters", sheets),
        ("audit", records),
        ("host", observations),
        ("routes", ROUTES),
        ("contrast", [asdict(a) for a in alt]),
    ]:
        (out / (name + ".json")).write_text(
            json.dumps(data, indent=2, ensure_ascii=False, sort_keys=True) + "\n"
        )
    with (out / "trace.csv").open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(
            "Character|Grant|SRD pages|Requirement|Operations|Gold cited|Gold mechanics key|Unverified nodes|Catalog scope|Port|Engine component|Buddy component|Source screen|Limit|Live".split(
                "|"
            )
        )
        for r in records:
            rust, fn, host, defn, limit = ROUTES[r["route"]]
            writer.writerow(
                [
                    r["owner"],
                    r["authority"],
                    r["evidence"],
                    r["rule"],
                    " ".join(r["operations"]),
                    " ".join(r["gold"]),
                    " ".join(r["structured"]),
                    " ".join(r["unverified"]),
                    json.dumps(r["catalog"], ensure_ascii=False),
                    r["route"],
                    rust + " " + fn,
                    host + " " + defn,
                    r["screen"],
                    limit,
                    r["live"],
                ]
            )
    from render import write

    write(out, sheets, records)
    print(json.dumps(summary, ensure_ascii=False))
    return result
