"""Keep attack eligibility, mastery, damage and timing in the native worker."""

import json
import os
from copy import deepcopy
from pathlib import Path
from shutil import which
from evals.semantic_lifting.srd_effects.composition.direction.cases import request
from semantic_lifting.reviewed import require, canonical, digest
from scripts.common_replay import batch
from fixtures import scenario, step
from notation import define


def extend(bank, data, nodes):
    refs = "weapon_light glossary_attack_action_base mastery_nick"
    define(
        bank,
        "opening",
        refs,
        "owner:id turn:n slot:id token:id amount:n hp:n grant:b nick:b action:0..1",
        """? grant and action==1
remaining hp-amount
actions action-1
left '#weapon_light.mechanics.extra_attacks'""",
        "remaining actions owner turn slot token left nick",
    )
    define(
        bank,
        "extra",
        refs,
        "issuer:id owner:id turn:n current:n slot:id other:id prefix:id token:id left:n amount:n hp:n bonus:0..1 after:0..1 accepted:b witness:id entry:0..1",
        """? bonus==entry and accepted and issuer==owner and turn==current and prefix==token and other!=slot
? left>0 and bonus>=after
remaining hp-amount
available left-1""",
        "remaining available after witness",
    )


def opening(a, name, nick, miss, weak):
    job = {"class": a["job"], "class_level": 1}
    q = request(
        "action_attack",
        dict(
            bonus=5,
            modifier=3,
            dice=1,
            die=4,
            rogue=1,
            count=1,
            size=6,
            unarmed=5,
            flat=4,
        ),
        True,
    )
    q.update(
        owner="ally", index=0, parent="swing", clock=dict(ally=dict(start=3, end=2))
    )
    q["ledger"].update(
        owner="ally",
        effects=[],
        stock=dict(
            ally=dict(
                hands=2,
                quantity=dict(main=1, other=1),
                ready=dict(main=True, other=True),
                ammo={"Bolt": 3},
            )
        ),
    )
    q["grant"]["actor"] = "ally"
    q["targets"]["foe"].update(feet=5, size="Medium", clear_feet=10)
    q["actors"]["foe"]["state"].update(hp=12, maximum=22)
    who = q["actors"]["ally"]
    who.pop("weapons")
    who.pop("unarmed")

    def choice(item):
        return dict(
            item=item["name"],
            trained=True,
            ability="Dexterity" if item["delivery"] == "Ranged" else "Strength",
            mastered=item["name"] in a["master"],
        )

    gear = dict(
        choices={
            "main": choice(dict(name="Dagger", delivery="Melee")),
            "other": choice(name),
        },
        revision=1,
        version="synthetic",
        scores=dict(
            Strength=8 if weak else a["scores"]["S"], Dexterity=a["scores"]["D"]
        ),
        proficiency=a["pb"],
        **job,
    )
    who.update(
        rider=False,
        equipment=gear,
        reading="synthetic",
        sheet_revision=1,
        own_melee_bonus=0,
        can_act=True,
        mounted=False,
        attack_program="action_attack",
        **job,
    )
    q["strike"] = dict(
        kind="weapon",
        weapon="main",
        target="foe",
        mode="melee",
        hands=1,
        faces=[1 if miss else 14],
        damage={} if miss else dict(base=[2]),
        mastery=nick,
    )
    if miss:
        del q["strike"]["damage"]
    return q


def cases(cases, data):
    a = next(a for a in data["party"] if a["job"] == "Fighter")
    require(
        all(a["gear"].get(k) == 1 and k in a["master"] for k in ("Dagger", "Handaxe")),
        "owned pair",
    )
    bundle = Path(os.environ["U"]) / "apps/live_control_server/services/attack_bundle"
    raw = (bundle / "items.json").read_bytes()
    require(
        digest(raw)
        == "52f99c9b684a6582f3d8fa8a8c8590ea71869bdea6cac0c5cb3320cc4bf4e3ff",
        "attack artifact",
    )
    p = {"action_attack": json.loads(raw)["programs"]["action_attack"]}
    inventory = p["action_attack"]["ports"]["offer"]["weapons"]

    def resolve(q, held=False):
        out = batch(
            dict(probe=which("composition-probe"), bundle=bundle), p, cases=[q]
        )[0]
        require(
            (out == {"status": "hold"}) == held,
            str((q["strike"], out.get("status"), held)),
        )
        return out

    def trial(w, *, nick=False, miss=False, weak=False, second=False):
        k = w["name"]
        item = inventory[k]
        require(
            ("Light" in item["traits"]) == w["light"]
            and item["mastery"] == w["mastery"],
            k,
        )
        q = opening(a, dict(item, name=k), nick, miss, weak)
        if item.get("ammo"):
            q["ledger"]["stock"]["ally"]["ammo"][item["ammo"]] = 3
        one = resolve(q)
        state = one["ledger"]
        amt = 0 if miss else one["strike"]["impact"]["amount"]
        require(
            amt == (0 if miss else (1 if weak else 5))
            and not state["available"]["Action"],
            "first",
        )
        h = state["light"]["ally"]
        require(h == dict(turn=12, slot="main", free=nick), "origin")
        token = digest(canonical([state, q["actors"]["ally"]["equipment"]]))
        begin = step(
            "opening",
            dict(
                owner=state["owner"],
                turn=h["turn"],
                slot=h["slot"],
                token=token,
                amount=amt,
                hp=12,
                grant=True,
                nick=h["free"],
            ),
            dict(actions=0, remaining=12 - amt, left=1, nick=nick),
            read=dict(action="action"),
            write=dict(action="actions"),
            patch=dict(hp="remaining"),
        )
        n = deepcopy(q)
        n.update(ledger=state, index=1, event="next", expected=5, revision=5, cursor=16)
        n["grant"]["revision"] = 5
        n["actors"]["foe"]["state"]["hp"] -= amt
        strike = n["strike"]
        strike.update(
            extra="light",
            weapon="other",
            faces=[14],
            mastery=second,
            damage=dict(base=[2] * item.get("dice", 1)),
            hands=2 if "Two-Handed" in item["traits"] else 1,
        )
        if item["delivery"] == "Ranged":
            n["targets"]["foe"]["feet"] = item["range"]
            strike["mode"] = "ranged" if item.get("ammo") else "thrown"

        # The attack worker decides legality and spend. Project its answer only
        # against the original occurrence and reloaded payment and target state.
        def apply(r, held=False, again=False):
            two = resolve(r, held)
            fields = dict(
                entry=int(r["ledger"]["available"]["Bonus Action"]),
                witness=digest(canonical([r, two])),
                issuer=r["owner"],
                current=r["turn"],
                other=r["strike"]["weapon"],
                prefix=digest(
                    canonical([r["ledger"], r["actors"]["ally"]["equipment"]])
                ),
                accepted=not held,
                after=0,
                amount=0,
            )
            expected = None
            if not held:
                free = nick or second
                amount = 1 if weak else 2
                require(
                    two["strike"]["damage"]["modifier"] == (-1 if weak else 0)
                    and two["strike"]["impact"]["amount"] == amount,
                    "damage",
                )
                paid = two["ledger"]
                require(
                    paid["light_used"]["ally"] == 12
                    and paid["available"]["Bonus Action"] == free,
                    "timing",
                )
                if item.get("ammo"):
                    require(paid["stock"]["ally"]["ammo"][item["ammo"]] == 2, "debit")
                fields.update(
                    amount=two["strike"]["impact"]["amount"],
                    after=int(paid["available"]["Bonus Action"]),
                )
                expected = dict(
                    remaining=12 - amt - amount, available=0, after=int(free)
                )
            cmd = step(
                "extra",
                fields,
                expected,
                resume=dict(
                    owner="owner",
                    turn="turn",
                    slot="slot",
                    token="token",
                    left="available" if again else "left",
                    hp="remaining",
                ),
                read=dict(bonus="bonus"),
                write=dict(bonus="after"),
                patch=dict(hp="remaining"),
            )
            return cmd, two

        follow, out = apply(n, not w["light"])
        moves = [begin, follow]
        if k == "Handaxe" and not (weak or miss or nick or second):
            for key in (
                "slot",
                "turn",
                "owner",
                "ready",
                "stock",
                "bonus",
                "spoof",
                "missing",
            ):
                r = deepcopy(n)
                ledger = r["ledger"]
                if key == "slot":
                    r["strike"]["weapon"] = "main"
                if key == "turn":
                    ledger["light"]["ally"]["turn"] -= 1
                if key == "owner":
                    ledger["owner"] = "leader"
                if key == "ready":
                    ledger["stock"]["ally"]["ready"]["other"] = False
                if key == "stock":
                    ledger["stock"]["ally"]["quantity"]["other"] = 0
                if key == "bonus":
                    ledger["available"]["Bonus Action"] = False
                if key == "spoof":
                    r["strike"]["free_light"] = True
                if key == "missing":
                    del ledger["light"]
                moves.insert(1, apply(r, True)[0])
            stale = deepcopy(follow)
            stale["facts"]["prefix"] = "wrong"
            stale["expect"] = None
            moves.insert(1, stale)
        if nick or second:
            r = deepcopy(n)
            r.update(
                ledger=out["ledger"],
                index=2,
                event="again",
                expected=6,
                revision=6,
                cursor=17,
            )
            r["grant"]["revision"] = 6
            moves.append(apply(r, True, True)[0])
        scenario(cases, [99], *moves, action=1, bonus=1)

    by_name = {v["name"]: v for v in data["weapons"].values()}
    for k, w in sorted(by_name.items()):
        trial(w)
    for flag in ("nick", "miss", "weak"):
        trial(by_name["Handaxe"], **{flag: True})
    trial(by_name["Dagger"], second=True)
