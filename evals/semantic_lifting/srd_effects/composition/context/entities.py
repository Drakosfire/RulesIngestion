"""Independent creation, action and authority fixtures."""

from ..agency.cases import run, cases
from ..linked.hit import roll


def dragon(**patch):
    return dict(
        create=[
            dict(
                id="pet",
                feet=60,
                visible=True,
                unoccupied=True,
                form="spirit",
                share="Fire",
                breath="Cold",
            )
            | patch
        ],
        focus_item=dict(id="relic", revision=1, eligible=True, owner="c", gp=500),
    )


def summoner():
    return dict(
        c=dict(initiative=15, pb=3, spell_attack=7, languages=["Common"]), a=dict(ac=15)
    )


def make(events, want=None, **kw):
    return run(
        events,
        want,
        data=kw.pop("data", dragon()),
        actors=kw.pop("actors", summoner()),
        **kw,
    )


def issue(**kw):
    return (
        dict(
            kind="command",
            actor="c",
            can_speak=True,
            group=[dict(id="pet", hears=True)],
            intent="defend",
        )
        | kw
    )


def act(who="pet", turn=1, **kw):
    return (
        dict(
            kind="entity_turn",
            actor=who,
            owner=who,
            entity=who,
            previous="c",
            available=True,
            can_act=True,
            turn=turn,
        )
        | kw
    )


def wound(target="pet", amount=12, **kw):
    return (
        dict(
            kind="wound",
            target=target,
            amount=amount,
            damage_type="Fire",
            critical=False,
        )
        | kw
    )


def remains(who="pet", body="bones", **kw):
    return (
        dict(
            id=who,
            remains="body" + who,
            type="Humanoid",
            size="Medium",
            unused=True,
            language="Elvish",
            feet=10,
            kind=body,
        )
        | kw
    )


def raise_group(events, want=None, **kw):
    return run(
        events,
        want,
        data=kw.pop("data", dict(renew=False, create=kw.pop("rows", [remains()]))),
        mode="extended",
        progress=10,
        **kw,
    )


def group(*ids, **kw):
    return (
        issue(
            action="Bonus Action",
            can_act=True,
            available=True,
            group=[dict(id=i, link=True, feet=60) for i in ids],
        )
        | kw
    )


def multi():
    hit = dict(
        weapon="Rend",
        target="a",
        feet=10,
        roll=roll("Strength", 20) | dict(modifier=7),
        dice=[4, 4],
    )
    miss = hit | dict(roll=roll("Strength", 1) | dict(modifier=7))
    miss.pop("dice")
    return act(
        activity="multi",
        strikes=[hit, miss],
        burst=dict(
            cone=30,
            dice=[6, 4],
            complete=True,
            members=[
                dict(actor=who, inside=True, save=roll("Dexterity", score))
                for who, score in [("a", 9), ("b", 16)]
            ],
        ),
    )


def controls():
    pair = [remains(), remains("second", "corpse")]
    dc = roll("Constitution", 18) | dict(modifier=3)
    strike = dict(
        weapon="Shortsword",
        target="a",
        feet=5,
        roll=roll("Dexterity", 13) | dict(modifier=5),
        dice=[3],
    )
    return {
        "spell_summon_dragon": cases(
            make(
                [act()],
                {
                    "actors.pet.ac": 19,
                    "actors.pet.state.hp": 50,
                    "actors.pet.after": "c",
                    "actors.pet.pb": 3,
                    "trace.0.default": "Dodge",
                    "trace.0.movement": "avoid_danger",
                },
            ),
            make(
                [issue(), multi()],
                {
                    "trace.1.action.strikes.0.critical": True,
                    "trace.1.action.strikes.1.roll.success": False,
                    "actors.a.state.hp": 33,
                    "actors.b.state.hp": 55,
                },
            ),
            make(
                [wound(), wound("c")],
                {
                    "actors.pet.state.hp": 64,
                    "actors.c.state.hp": 54,
                    "actors.pet.multi_count": 3,
                    "actors.pet.ac": 21,
                },
                slot=7,
            ),
            make(
                [wound(amount=60, damage_type="Force")],
                {"actors.pet.origin.present": False, "actors.pet.actor.dead": True},
            ),
            make(
                [dict(kind="focus_lost", actor="c"), wound("c")],
                {
                    "actors.pet.origin.present": False,
                    "actors.c.state.hp": 48,
                    "active": False,
                },
            ),
            make(
                [
                    dict(
                        kind="entity_condition",
                        entity="pet",
                        condition="Charmed",
                        effect="one",
                    ),
                    dict(
                        kind="entity_condition",
                        entity="pet",
                        condition="Prone",
                        effect="two",
                    ),
                ],
                {"trace.0.immune": True, "actors.pet.conditions.two": "Prone"},
            ),
            make(
                [dict(kind="dismiss", actor="c", entity="pet")],
                {"active": False, "actors.pet.origin.present": False},
            ),
            make([issue(can_speak=False)]),
            make([dict(kind="dismiss", actor="c")]),
            make([act(previous="b")]),
            make([], data=dragon(share="Radiant")),
            make([], data=dragon(unoccupied=False)),
            make([], data=dragon(id="a")),
            make([], data=dragon() | dict(focus_item={})),
            make([issue(), multi() | dict(strikes=[])]),
        ),
        "spell_animate_dead": cases(
            raise_group(
                [act()],
                {
                    "actors.pet.state.hp": 13,
                    "actors.pet.form": "Skeleton",
                    "trace.0.default": "Dodge",
                    "expiry": 14410,
                },
            ),
            raise_group(
                [group("pet", "second"), act(), act("second", 2)],
                {
                    "trace.1.order": "defend",
                    "trace.2.order": "defend",
                    "actors.second.form": "Zombie",
                },
                slot=4,
                rows=pair,
            ),
            raise_group(
                [group("pet"), act(), act(turn=2, tick=14410)],
                {
                    "trace.1.order": "defend",
                    "trace.2.free": True,
                    "actors.pet.origin.present": True,
                    "actors.pet.origin.controller": None,
                },
            ),
            raise_group(
                [group("pet"), act(activity="Shortsword", strikes=[strike])],
                {"actors.a.state.hp": 54},
                actors=dict(a=dict(ac=13)),
            ),
            raise_group(
                [group("pet"), wound(amount=2), act()],
                {"actors.pet.state.hp": 11, "trace.2.order": "defend"},
            ),
            raise_group(
                [wound(amount=15, survival=dc)],
                {"actors.pet.state.hp": 1, "trace.0.survived": True},
                rows=[remains(body="corpse")],
            ),
            raise_group(
                [wound(amount=15, damage_type="Radiant")],
                {"actors.pet.actor.dead": True},
                rows=[remains(body="corpse")],
            ),
            raise_group(
                [wound(amount=7, damage_type="Bludgeoning")],
                {"actors.pet.actor.dead": True},
            ),
            raise_group([group("pet"), group("pet")]),
            raise_group(
                [group("pet") | dict(group=[dict(id="pet", feet=61, link=True)])]
            ),
            raise_group([], rows=pair),
            raise_group(
                [], rows=[remains(), remains("second", remains="bodypet")], slot=4
            ),
            raise_group([], rows=[remains(size="Huge")]),
            raise_group([], rows=[remains(unused=False)]),
        ),
    }


def candidates():
    def force(*events, want=None, create=None, **kw):
        return run(
            list(events),
            want,
            data=dict(create=[dict(id="x", feet=10) | (create or {})]),
            **kw,
        )

    carry = dict(
        kind="follow", entity="x", actor="c", feet=22, clear=True, elevation=9, load=500
    )
    disk = dict(visible=True, unoccupied=True)
    task = dict(
        kind="task",
        entity="x",
        actor="c",
        feet=20,
        move=0,
        initial=True,
        task="pour_vial",
        pounds=1,
    )
    later = task | dict(
        turn=1,
        initial=False,
        action="Action",
        method="Magic",
        available=True,
        can_act=True,
        move=30,
    )
    serve = later | dict(
        task="fetch", action="Bonus Action", move=15, link=True, simple=True
    )
    base = dict(ground=True, unoccupied=True)
    return {
        "spell_floating_disk": cases(
            force(
                carry,
                create=disk,
                want={"trace.0.follow": True, "actors.x.carrier.height": 3},
            ),
            force(
                carry | dict(elevation=10),
                create=disk,
                want={"trace.0.follow": False},
                mode="ritual",
                progress=100,
            ),
            force(
                carry | dict(load=501),
                create=disk,
                want={"trace.0.dropped": True, "active": False},
            ),
            force(
                carry | dict(feet=101),
                create=disk,
                want={"actors.x.origin.present": False},
            ),
            force(carry),
        ),
        "spell_mage_hand": cases(
            force(task, later, want={"trace.0.task": "pour_vial", "trace.1.moved": 30}),
            force(later | dict(feet=31), want={"active": False}),
            force(
                dict(kind="entity_recast", actor="c", entity="x"),
                want={"actors.x.origin.present": False},
            ),
            force(task | dict(pounds=11)),
            force(later | dict(task="attack")),
            force(later | dict(task="open_door_or_container", locked=True)),
            force(later, later),
        ),
        "spell_unseen_servant": cases(
            force(
                serve,
                create=base,
                want={"actors.x.origin.order": "fetch", "actors.x.ac": 10},
            ),
            force(serve | dict(feet=61), create=base, want={"active": False}),
            force(
                wound("x", 1),
                create=base,
                want={"active": False, "actors.x.origin.present": False},
                mode="ritual",
                progress=100,
            ),
            force(serve | dict(task="attack"), create=base),
            force(serve | dict(move=16), create=base),
            force(serve, serve, create=base),
        ),
    }


def renewal(p, rows, other, ids):
    from scripts.common_replay import batch
    from ..linked.study import request
    from semantic_lifting.reviewed import digest, canonical, require
    from copy import deepcopy

    def probe(k, row):
        def send(qs):
            return batch(p, {k: row["program"]}, cases=qs)

        initial = request(k, raise_group([group("pet"), wound(amount=2)]), 3)
        actor = send([initial])[0]["result"]["actors"]["pet"]
        again = request(
            k,
            raise_group(
                [act()], data=dict(renew=True, create=[dict(id="pet", feet=10)])
            ),
            3,
        )
        again["actors"]["pet"] = actor
        again["cast"] = "renewal"
        again["start"] = 20
        again["casting"]["began"] = 10
        for step in again["casting"]["progress"]:
            step["tick"] += 10
            step["source"] = "renewal"
        again["events"][0].update(tick=20, source="renewal")
        variants = [again]
        for key, value in [("until", 20), ("creator", "b"), ("profile", "different")]:
            q = deepcopy(again)
            q["actors"]["pet"]["origin"][key] = value
            variants.append(q)
        out = send(variants)
        require(
            out[0]["status"] == "settled"
            and all(x == dict(status="hold") for x in out[1:]),
            "renewal acceptance",
        )
        v = out[0]["result"]
        require(
            v["actors"]["pet"]["state"]["hp"] == 11
            and v["expiry"] == 14420
            and v["trace"][0]["order"] == "defend"
            and out[0]["payment"]["spent"] == 1,
            "renewal continuity",
        )
        return digest(canonical(out))

    name = "spell_animate_dead"
    a = probe(name, rows[name])
    require(a == probe(ids[name], other[ids[name]]), "opaque renewal")
    return a
