"""Independent observations for the two actors and synthetic proficient wielders."""

from copy import deepcopy
from semantic_lifting.equipment import bind
from semantic_lifting.reviewed import require, canonical, digest, Review
from scripts.common_replay import batch
from ..direction.cases import request


def verify(paths, programs, ids, sheets, f, transfer):
    attack, *owners = ids
    t = programs[attack]["ports"]["offer"]
    inventory = t["weapons"]
    actors = {}
    # Bind the same observed stock to the original scenarios even as
    # additional occurrences become constructible in the second arm.
    import json
    from pathlib import Path

    controls = set(
        json.loads(Path(__file__).with_name("relations.json").read_bytes())["controls"]
    )

    slots = {}
    rejected = 0
    for i, sheet in enumerate(sheets):
        selected = [
            r
            for r in sheet["rows"]
            if " ".join(reversed(r["label"].split(", "))) in inventory
            or r["label"] == "Unarmed Strike"
        ]
        require(
            len(sheet["rows"]) == [5, 6][i]
            and len(selected) == [5, 6 if transfer else 3][i],
            "occurrence count",
        )
        scoped = sheet | dict(rows=selected)
        bound = bind(t, scoped)
        for bad in ("bonus", "damage", "kind", "label"):
            altered = deepcopy(scoped)
            altered["rows"][0][bad] = None if bad == "bonus" else "unknown"
            try:
                bind(t, altered)
            except Review:
                rejected += 1
            else:
                require(False, "accepted bad evidence")
        actor = dict(
            equipment=bound,
            sheet_revision=bound["revision"],
            reading=bound["version"],
            own_melee_bonus=sheet["own_melee_bonus"],
            attack_program=attack,
            can_act=True,
            mounted=False,
            **{"class": bound["class"], "class_level": bound["class_level"]},
        )
        for slot, row in bound["choices"].items():
            name = row.get("item", "bare" + str(i))
            actors[name] = actor
            slots[name] = slot
    require(
        sum(
            c.get("mastered", False)
            for a in [actors["bare0"], actors["bare1"]]
            for c in a["equipment"]["choices"].values()
        )
        == 6,
        "mastery selections",
    )
    require(
        actors["bare1"]["own_melee_bonus"] == 5
        and actors["bare0"]["own_melee_bonus"] == 0,
        "reach",
    )
    observations = []

    def execute(q, held=False):
        result = batch(paths, programs, cases=[q])[0]
        require(
            (result == {"status": "hold"}) == held,
            "unexpected result "
            + str((q["event"], q.get("strike"), held, result.get("status"))),
        )
        if result["status"] != "ask":
            observations.append(result)
        return result

    def make(name, alt=None):
        q = request(attack if alt is None else owners[int(alt)], f, alt is not False)
        w = inventory.get(name)
        if name in actors:
            a = actors[name]
            slot = slots[name]
        else:
            slot = "s"
            ability = "Strength" if w["delivery"] == "Melee" else "Dexterity"
            choice = dict(item=name, trained=True, mastered=False, ability=ability)
            gear = dict(
                choices={slot: choice},
                revision=1,
                version="synthetic",
                scores=dict(Strength=18, Dexterity=18),
                proficiency=3,
                **{"class": "test", "class_level": 5},
            )
            a = dict(
                equipment=gear,
                reading="synthetic",
                sheet_revision=1,
                own_melee_bonus=0,
                can_act=True,
                mounted=False,
                attack_program=attack,
                **{"class": "test", "class_level": 5},
            )
        who = q["actors"]["ally"]
        who.update(deepcopy(a))
        who.pop("weapons")
        who.pop("unarmed")
        who["rider"] = who["class"] == actors["bare1"]["class"]
        stock = dict(hands=2, ready={}, quantity={}, ammo={})
        for k, choice in a["equipment"]["choices"].items():
            if (
                (name in controls or not w)
                and choice.get("item")
                and choice["item"] not in controls
            ):
                continue
            stock["ready"][k] = True
            stock["quantity"][k] = 1
        ledger = q["ledger"]
        ledger.update(stock=dict(ally=stock), effects=[])
        q["clock"] = dict(ally=dict(start=3, end=2))
        q["targets"]["foe"].update(feet=5, size="Medium", clear_feet=10)
        if alt is None:
            q.update(owner="ally", index=0, parent="swing")
            ledger.update(owner="ally")
            q["grant"]["actor"] = "ally"
        h = dict(
            target="foe", mode="melee", faces=[12] if not alt else [4, 12], damage={}
        )
        if w:
            h.update(
                kind="weapon",
                weapon=slot,
                hands=2 if "Two-Handed" in w["traits"] else 1,
            )
            if w["delivery"] == "Ranged":
                q["targets"]["foe"]["feet"] = w["range"]
                h["mode"] = "ranged" if w.get("ammo") else "thrown"
            if w.get("ammo"):
                stock["ammo"][w["ammo"]] = 3
            if "dice" in w:
                h["damage"]["base"] = [2] * w["dice"]
        else:
            h.update(kind="unarmed")
        if alt is False:
            h["damage"]["paid"] = [6]
        if alt is None:
            q["strike"] = h
        return q, h

    def granted(name, alt, feet, held=False):
        q, h = make(name, alt)
        q["targets"]["foe"]["feet"] = feet
        ask = execute(q)
        require(ask["available"] and "ledger" not in ask, "quote")
        q["response"] = dict(
            context=ask["context"],
            actor="ally",
            event=q["event"],
            accept=True,
            strike=h,
        )
        result = execute(q, held)
        if not held:
            require(
                result["ledger"]["reactions"]["ally"]["last"] == 16
                and result["resume"]["owner"] == "leader",
                "reaction",
            )
            return result["strike"]

    def after(q, out, name):
        nextq, h = make(name)
        nextq["ledger"] = deepcopy(out["ledger"])
        nextq.update(index=1, event="next", expected=5, revision=5, cursor=16)
        nextq["grant"]["revision"] = 5
        return nextq, h

    trials = {}
    for name, w in sorted(inventory.items()):
        q, h = make(name)
        result = execute(q)
        s = result["strike"]
        expected = (
            2 * w["dice"] + (2 if name == "Light Crossbow" else 4)
            if "dice" in w
            else w["fixed"]
        )
        require(
            s["impact"]["amount"] == expected
            and s["after"]["state"]["hp"] == 40 - expected
            and s["roll"]["total"] == (17 if name == "Light Crossbow" else 19),
            "base attack " + name,
        )
        require(result["ledger"]["attack"]["used"] == 1, "budget")
        bad = deepcopy(q)
        bad["ledger"]["stock"]["ally"]["ready"][h["weapon"]] = False
        execute(bad, True)
        if "alternate" in w:
            h["hands"] = 2
            h["damage"]["base"] = [w["alternate"]["sides"]]
            require(execute(q)["strike"]["damage"]["base"] > w["sides"], "grip")
            q["ledger"]["stock"]["ally"]["hands"] = 1
            execute(q, True)
        if "long" in w:
            q, h = make(name)
            if "Thrown" in w["traits"]:
                h["mode"] = "thrown"
            h["faces"] = [12, 14]
            q["targets"]["foe"]["feet"] = w["long"]
            out = execute(q)
            require(out["strike"]["roll"]["mode"] == "disadvantage", "long range")
            if h["mode"] == "thrown":
                require(
                    out["ledger"]["stock"]["ally"]["quantity"][h["weapon"]] == 0,
                    "thrown",
                )
            q["targets"]["foe"]["feet"] += 1
            execute(q, True)
        # A separate hypothetical unlock never changes the reviewed actor.
        q, h = make(name)
        slot = h["weapon"]
        q["actors"]["ally"]["equipment"]["choices"][slot]["mastered"] = True
        h["mastery"] = True
        tag = w["mastery"]
        if tag == "Push":
            h["push"] = 5
        if tag == "Graze":
            h["faces"] = [1]
            del h["damage"]
        unsupported = tag in ("Topple", "Graze")
        check = execute(q, unsupported)
        if not unsupported:
            state = check["ledger"]
            if tag == "Push":
                require(check["strike"]["move"]["feet"] == 5, "push outcome")
            elif tag == "Cleave":
                require(state["split"]["ally"]["slot"] == slot, "extra attack grant")
            elif tag == "Nick":
                require(state["light"]["ally"]["free"], "light timing")
            else:
                require(
                    state["effects"][0]["mode"]
                    == {"Vex": "advantage", "Sap": "disadvantage", "Slow": "slow"}[tag],
                    "mastery outcome",
                )
        trials[name] = dict(
            selected="held" if unsupported else "verified",
            rider_trace=digest(canonical(check)),
            program=digest(canonical(w)),
            trace=digest(canonical(result)),
            mastery=w["mastery"],
        )
    for i, damage in enumerate([5, 1]):
        q, h = make("bare" + str(i))
        require(execute(q)["strike"]["impact"]["amount"] == damage, "unarmed")
    q, h = make("Dagger")
    h.update(faces=[20], damage=dict(base=[2, 3], optional=[1] * 6))
    critical = execute(q)["strike"]
    require(
        critical["critical"] and critical["impact"]["amount"] == 15,
        "critical with turn rider",
    )
    q["ledger"]["turn_use"]["ally"] = q["turn"]
    execute(q, True)
    q, h = make("Greataxe")
    q["ledger"]["stock"]["ally"]["hands"] = 1
    execute(q, True)
    q, h = make("Light Crossbow")
    q["ledger"]["stock"]["ally"]["ammo"]["Bolt"] = 0
    execute(q, True)
    q, h = make("Light Crossbow")
    h["faces"] = [1]
    del h["damage"]
    out = execute(q)
    require(out["ledger"]["stock"]["ally"]["ammo"]["Bolt"] == 2, "miss payment")
    execute(after(q, out, "Light Crossbow")[0], True)
    require(
        execute(after(q, out, "Longsword")[0])["ledger"]["attack"]["used"] == 2,
        "second attack",
    )
    q, h = make("Dagger")
    out = execute(q)
    execute(after(q, out, "Shortsword")[0], True)
    q["actors"]["ally"]["sheet_revision"] = 2
    execute(q, True)
    for name, mode in [
        ("Shortsword", "advantage"),
        ("Longsword", "disadvantage"),
        ("Light Crossbow", "slow"),
    ]:
        q, h = make(name)
        h["mastery"] = True
        out = execute(q)
        require(out["ledger"]["effects"][0]["mode"] == mode, "roll or speed " + name)
        if mode == "slow":
            require(out["ledger"]["speed_reduction"]["foe"] == 10, "speed")
    q, h = make("Warhammer")
    h.update(mastery=True, push=10)
    require(execute(q)["strike"]["move"]["feet"] == 10, "push")
    h["push"] = 11
    execute(q, True)
    q, h = make("Greataxe")
    h["mastery"] = True
    out = execute(q)
    r, h = after(q, out, "Greataxe")
    h.update(extra="split", target="other", **{"from": q["event"]})
    r["actors"]["other"] = deepcopy(q["actors"]["foe"])
    r["actors"]["other"]["state"]["target"] = "other"
    r["targets"]["other"] = q["targets"]["foe"]
    r["between"] = dict(foe=dict(other=5))
    require(execute(r)["strike"]["impact"]["amount"] == 2, "split")
    r["between"]["foe"]["other"] = 6
    execute(r, True)
    q, h = make("Dagger")
    h["mastery"] = True
    out = execute(q)
    q, h = after(q, out, "Shortsword")
    h["extra"] = "light"
    out = execute(q)
    require(
        out["ledger"]["available"]["Bonus Action"]
        and out["strike"]["damage"]["modifier"] == 0,
        "free follow-up",
    )
    require(granted("Dagger", False, 5)["damage"]["contributed"] == 6, "paid")
    require(
        granted("Shortsword", True, 5)["roll"]["mode"] == "advantage",
        "independent owner",
    )
    granted("bare1", True, 5, True)
    if transfer:
        q, h = make("Whip")
        q["targets"]["foe"]["feet"] = 15
        execute(q)
        h["mastery"] = True
        execute(q, True)
        granted("Whip", False, 15, True)
        granted("Whip", False, 10)
        granted("Whip", True, 10)
    return dict(
        trials=trials,
        trace=digest(canonical(observations)),
        cases=len(observations),
        refused=observations.count({"status": "hold"}),
        rejected=rejected,
    )
