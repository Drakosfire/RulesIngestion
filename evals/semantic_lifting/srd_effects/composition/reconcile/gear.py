"""Generate catalog columns from verified evidence. These holds never drive runtime."""

import json
from pathlib import Path
from hashlib import sha256


def audit(nodes, source):
    path = Path(__file__).resolve().parent.parent / "items"
    raw = (path / "transfer-receipt.json").read_bytes()
    pin = sha256(raw).hexdigest()
    if pin != "6072f7f44baa3f3e85600bf0b44784bdc4bd72ce4607911fec73b0a109be5c68":
        raise ValueError("item transfer drift")
    measured = json.loads(raw)["programs"]
    result = {}

    def review(gap, names, status="held", ability=""):
        for name in names.split():
            k = "equipment_gear_" + name
            if k in result or (k in measured) != (status != "held"):
                raise ValueError(k)
            item = nodes[k]
            result[k] = dict(
                id=k,
                name=item["name"],
                kind="gear",
                status=status,
                reader="inventory",
                basis="paired item worker"
                if k in measured
                else "no complete executable item grant",
                remaining=gap,
                gap_family=gap.split(" / ")[0],
                related_capability=ability,
                program_sha256=measured.get(k, ""),
                trace_sha256=pin if k in measured else "",
                **source(k),
            )

    review(
        "",
        "potion_of_healing",
        "constructed",
        "drink or administer / range, payment, cap and zero HP",
    )
    review(
        "burn clock / ignition, expiry and fixed fire melee hit",
        "torch",
        "partial",
        "lit radius",
    )
    review("fuel ledger / ignite, burn and extinguish", "lamp", "partial", "lit radius")
    review(
        "fuel ledger / burn, ignition and paid hood transitions",
        "lantern_hooded",
        "partial",
        "observed open or lowered radius",
    )
    review(
        "fuel ledger / burn, ignition and explicit cone observation",
        "lantern_bullseye",
        "partial",
        "lit cone at an observed point",
    )
    review("light / typed bands, ignition and expiry", "candle")
    review(
        "ammunition / purchasing units, matching and recovery",
        "ammunition",
        ability="matching reviewed units pay for weapon attacks",
    )
    review("attack replacement / throw, save and typed damage", "acid holy_water")
    review("attack replacement / burning and extinguishing", "alchemist_s_fire")
    review("attack replacement / size, save, restraint, escape and destruction", "net")
    review(
        "area / scatter, traversal save and movement consequence",
        "ball_bearings caltrops",
    )
    review("application / timed poison resistance or save modifiers", "antitoxin")
    review("application / coat weapon or ammunition and expire on hit", "poison_basic")
    review("application / perfume social modifier and expiry", "perfume")
    review("fuel and area / douse, ignition, burn clock and fire damage", "oil")
    review("trap / setup, trigger, tether and release", "hunting_trap")
    review("clock / ignition time by flammability", "tinderbox")
    review("charges / expend a use to stabilize an eligible creature", "healer_s_kit")
    review(
        "focus / spell permission, handling and component substitution",
        "arcane_focus druidic_focus holy_symbol component_pouch",
    )
    review(
        "scroll / contained spell, eligibility and expenditure",
        "spell_scroll_cantrip spell_scroll_level_1",
    )
    review(
        "container / capacity, accepted objects and transfers",
        "backpack barrel basket bottle_glass bucket case_crossbow_bolt case_map_or_scroll chest flask jug pot_iron pouch quiver sack vial waterskin",
    )
    review(
        "bundle / instantiate cited contents once and reconcile quantities",
        "burglar_s_pack diplomat_s_pack dungeoneer_s_pack entertainer_s_pack explorer_s_pack priest_s_pack scholar_s_pack",
    )
    review(
        "rest / shelter, occupancy and environmental benefits", "bedroll blanket tent"
    )
    review("sustenance / daily consumption and sufficiency", "rations")
    review(
        "restraint / application, object durability and escape", "chain manacles rope"
    )
    review("access / key, lock and tool check", "lock")
    review(
        "movement / anchor, reach and fall limits",
        "climber_s_kit grappling_hook ladder spikes_iron",
    )
    review(
        "force / leverage, load or assistance and checks",
        "block_and_tackle crowbar ram_portable",
    )
    review(
        "observation / magnification, line of sight or reflection",
        "magnifying_glass mirror spyglass",
    )
    review("information / consultation and applicable check", "book map")
    review("sound / activation, range and listeners", "bell signal_whistle")
    review(
        "appearance / disguise or social context",
        "costume clothes_fine clothes_traveler_s robe",
    )
    review(
        "writing / medium, ink supply and written contents",
        "ink ink_pen paper parchment",
    )
    review("object manipulation / reach and material interaction", "pole string")
    review("work / excavation rate and material", "shovel")
    if (
        set(result) != {k for k in nodes if k.startswith("equipment_gear_")}
        or len(result) != 82
    ):
        raise ValueError("gear population")
    return result
