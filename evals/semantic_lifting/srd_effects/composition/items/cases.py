"""Synthetic observations only. Control outcomes are repeated after freeze."""

from semantic_lifting.reviewed import require, canonical, digest


def verify(send, bundle, transfer):
    results = {}
    ids = {v["name"]: k for k, v in bundle["bindings"].items()}

    def check(name, x, answers=(), held=False):
        x["answers"] = []
        for faces in answers:
            reply = send(x)
            require(reply["status"] == "ask", str((name, reply)))
            x["answers"].append(dict(request=reply["request"], value=faces))
        y = send(x)
        require(
            y["status"] in (("invalid",) if held else ("settled", "source")),
            str((name, y)),
        )
        results[name] = "invalid" if held else digest(canonical(y))
        return y

    def make(name="Light Crossbow", hp=40):
        def actor(k, h):
            return dict(
                actor=dict(scope="character"),
                state=dict(
                    target=k, hp=h, maximum=40, temporary=0, defenses=[], adjustments=[]
                ),
                ac=15,
            )

        a = actor("user", 30)
        info = {"class": "test", "class_level": 4}
        sheet = dict(
            revision=1,
            version="review",
            scores=dict(Strength=14, Dexterity=18),
            proficiency=2,
            choices=dict(
                s=dict(item=name, trained=True, mastered=False, ability="Dexterity")
            ),
            **info,
        )
        a.update(
            equipment=sheet,
            reading="review",
            sheet_revision=1,
            own_melee_bonus=0,
            can_act=True,
            mounted=False,
            **info,
        )
        stock = dict(
            hands=2, quantity=dict(s=1), ready=dict(s=True), ammo=dict(Bolt=2, Arrow=2)
        )
        ledger = dict(
            owner="user",
            revision=1,
            cursor=1,
            turn=1,
            resolved=[],
            effects=[],
            available={"Action": True, "Bonus Action": True},
            stock=dict(user=stock),
        )
        q = dict(
            actors=dict(user=a, other=actor("other", hp)),
            owner="user",
            recipient="user",
            revision=1,
            expected=1,
            cursor=1,
            turn=1,
            event="one",
            parent="activation",
            sources=[],
            index=0,
            ledger=ledger,
            targets=dict(
                other=dict(eligible=True, feet=5, advantage=False, disadvantage=False),
                user=dict(eligible=True, feet=0),
            ),
        )
        return dict(
            snapshot=q,
            intent="attack",
            target="other",
            mode="ranged",
            slot="s",
            definition=ids[name],
            hands=2,
        )

    def drink(hp=0, grade="Common"):
        return make("Potion of Healing", hp) | dict(intent="restore", grade=grade)

    for grade, n, flat in [("Common", 2, 2)] + (
        [("Uncommon", 4, 4), ("Rare", 8, 8), ("Very Rare", 10, 20)] if transfer else []
    ):
        x = drink(0, grade)
        x["snapshot"]["actors"]["other"]["actor"].update(failures=2, successes=1)
        y = check(grade, x, [[1] * n])
        require(
            y["restored"] == n + flat
            and y["after"]["actor"]["failures"] == 0
            and y["ledger"]["stock"]["user"]["quantity"]["s"] == 0
            and not y["ledger"]["available"]["Bonus Action"],
            grade,
        )
    require(check("cap", drink(39), [[4, 4]])["restored"] == 1, "cap")
    require(
        check("self", drink() | dict(target="user"), [[4, 4]])["restored"] == 10,
        "drink",
    )
    for reason in [
        "dead",
        "far",
        "spent",
        "empty",
        "stale",
        "down",
        "duplicate",
        "invalid dice",
    ]:
        x = drink()
        q = x["snapshot"]
        l = q["ledger"]
        if reason == "dead":
            q["actors"]["other"]["actor"]["dead"] = True
        if reason == "far":
            q["targets"]["other"]["feet"] = 6
        if reason == "spent":
            l["available"]["Bonus Action"] = False
        if reason == "empty":
            l["stock"]["user"]["quantity"]["s"] = 0
        if reason == "stale":
            q["revision"] = 2
        if reason == "down":
            q["actors"]["user"]["state"]["hp"] = 0
        if reason == "duplicate":
            l["resolved"] = ["one"]
        check(reason, x, [[5, 1]] if reason == "invalid dice" else [], True)
    for name, ammo in [("Light Crossbow", "Bolt")] + (
        [
            ("Shortbow", "Arrow"),
            ("Longbow", "Arrow"),
            ("Hand Crossbow", "Bolt"),
            ("Dagger", None),
        ]
        if transfer
        else []
    ):
        x = make(name)
        if not ammo:
            x.update(mode="thrown", hands=1)
        y = check(name, x, [[16], [3]])
        require(y["strike"]["after"]["state"]["hp"] == 33, "hit")
        y = check(name + " miss", x, [[1]])
        s = y["ledger"]["stock"]["user"]
        require(
            "after" not in y["strike"]
            and (s["ammo"][ammo] == 1 if ammo else s["quantity"]["s"] == 0),
            "miss",
        )
    for name in ("grip", "loading", "unready", "range", "ammunition"):
        x = make()
        s = x["snapshot"]["ledger"]["stock"]["user"]
        if name == "grip":
            s["hands"] = 1
        if name == "loading":
            s["loaded"] = {"s": "activation"}
        if name == "unready":
            s["ready"]["s"] = False
        if name == "range":
            x["snapshot"]["targets"]["other"]["feet"] = 321
        if name == "ammunition":
            s["ammo"]["Bolt"] = 0
        check(name, x, held=True)
    if transfer:
        x = make() | dict(extra=dict(kind="Piercing", dice=1, sides=4))
        y = check("rider", x, [[20], [1, 2, 3, 4]])
        require(
            y["strike"]["after"]["state"]["hp"] == 26
            and y["strike"]["damage"]["contributed"] == 7,
            "critical",
        )
        for name, r, fringe in [
            ("Torch", 20, 20),
            ("Lantern, Hooded", 30, 30),
            ("Lantern, Bullseye", 60, 60),
            ("Lamp", 15, 30),
        ]:
            x = dict(
                intent="observe",
                definition=ids[name],
                lit=True,
                inside=True,
                lowered=False,
            )
            light = check(name, x)["light"]
            require((light["feet"], light["additional_dim"]) == (r, fringe), "light")
            check(name + " off", x | dict(lit=False), held=True)
            if light["shape"] == "cone":
                check("outside", x | dict(inside=False), held=True)
            if "lowered" in light:
                require(
                    check("lowered", x | dict(lowered=True))["light"]["feet"] == 5,
                    "hood",
                )
    return results
