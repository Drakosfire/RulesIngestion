"""Pass verified synthetic choices to the existing Buddy services, without storage."""

from collections import Counter
from itertools import combinations
from semantic_lifting.first_level import norm
from semantic_lifting.reviewed import require
from apps.live_control_server.services import (
    action_economy,
    attack_worker,
    combat_cast,
    save_cast,
    standard_actions,
    standard_program,
)
from host_replay import pair, f, fixture


def packet(a, space):
    job = a["job"]
    species = a["kind"]
    if species == "Gnome":
        species = a["choices"]["ancestry"][0] + " " + species
    stats = dict(
        classes=job + " 1",
        level=1,
        species=species,
        speed=str(a["speed"]),
        proficiency=a["proficiency"],
        abilities={k.lower(): v for k, v in a["scores"].items()},
    )
    fields = dict(BACKGROUND=a["background"], ProfBonus=str(a["proficiency"]))
    for pool in ("slot:1", "pact_magic:1"):
        if pool in a["accounts"]:
            fields["spellSlotHeader1"] = str(a["accounts"][pool]["capacity"])
    index = 0
    for role in ("origin", "feat"):
        p = a["choices"]
        if role + "_ability" not in p:
            continue
        origin = space.n[space.origins[a["background"]]]
        school = (
            p["list"][0]
            if role == "feat"
            else (
                origin["mechanics"].get("feat_list")
                or origin["entitlement"]["list"].title()
            )
        )
        label = "Magic Initiate (" + school + ")"
        stat = p[role + "_ability"][0]
        i = 1 if role == "origin" else 2
        fields["spellCastingAbility" + str(i)] = stat
        fields["spellCastingClass" + str(i)] = label
        fields[stat] = str(a["scores"][stat])
        for title in p[role + "_cantrips"] + p[role + "_spell"]:
            fields["spellSource" + str(index)] = label
            fields["spellName" + str(index)] = title
            index += 1
    return stats, fields


def screen(rows, job, g):
    """The same limited permission screen used by the party study."""
    candidates = [v for v in rows if norm(v["name"]) == norm(g["label"])]
    if len(candidates) != 1:
        return "reference needed" if candidates else "outside attack/save lists"
    row = candidates[0]
    caster = job.lower()
    ability = g["ability"].lower()
    direct = [v for v in row["grants"] if v["source"] == job and v["caster"] == caster]
    if direct:
        require(len(direct) == 1 and direct[0]["ability"][:3].lower() == ability, job)
        return "class row"
    reply = attack_worker.ask(
        dict(
            permission=dict(
                action=row["action"],
                source=job,
                caster=caster,
                ability=ability,
                level=1,
                classes={caster: 1},
            )
        )
    )
    require(reply.get("status") in ("qualified", "hold"), str(reply))
    return "worker " + reply["status"]


class Combat:
    def __init__(self, pr):
        self.pr = pr
        self.released = f.release()
        self.catalog = combat_cast._attack_catalog()["rows"] + save_cast.catalog()
        self.cast = {}
        self.count = 0
        self.menu = Counter()
        self.funded = Counter()
        self.selections = Counter()
        self.actions = set()
        self.paths = set()
        self.gaps = Counter()
        self.prices = Counter()
        self.list_sources = {key for v in pr.s.spells.values() for key, _ in v.values()}
        self.saved = fixture()[0]

    def project(self, a):
        stats, fields = packet(a, self.pr.s)
        job = a["job"]
        for g in a["grants"]:
            if g["via"] in self.list_sources:
                key = job + "/" + g["action"]
                if key not in self.cast:
                    self.cast[key] = screen(self.catalog, job, g)
        row = self.saved.draft.entities[0]
        row.name = job
        row.hp = row.max_hp = a["hp"]
        row.ac = a["inventory"]["ac_options"]["unarmored"]
        turn = action_economy.Turn(self.saved, row.id, stats, [], "party")
        menu = standard_actions.inspect(turn, row, stats, [])
        speed = menu["movement"]["speed"]
        dash, price = standard_program.project("extend", dict(speed=speed))
        require(
            len(menu["roots"]) == 12
            and len(menu["forms"]) == 24
            and not menu["grants"]
            and not turn.reason(price)
            and turn.summary()["attacks"] == 1
            and dash["value"] == a["speed"],
            job,
        )
        self.menu[speed] += 1
        self.count += 1
        eligible = f.sources(stats, pair(fields))
        require(set(eligible) <= set(a["sources"]), str(eligible))
        stock = {}
        for v in eligible.values():
            for key in v["accounts"]:
                capacity = self.released[1]["accounts"][key]["capacity"]
                require(a["accounts"][key]["capacity"] == capacity, key)
                stock[key] = (0, capacity)
        routes = f.project(eligible, "a" * 64, stock)["routes"] if eligible else []
        paths = []
        for c in routes:
            for owner in c["sources"]:
                path = (
                    owner,
                    c["action"],
                    c["pool"] or ("ritual" if c["turns"] else "no slot"),
                )
                if c["action"].startswith("spell_"):
                    require(
                        any(
                            x["via"] == owner
                            and x["action"] == c["action"]
                            and path[2] in x["routes"]
                            for x in a["grants"]
                        ),
                        str(path),
                    )
                else:
                    require(c["action"] in a["sources"], str(path))
                self.prices[c["key"]] += 1
                self.actions.add(c["action"])
                self.paths.add(path)
                paths.append(path)
        self.funded.update(eligible.keys())
        for g in a["grants"]:
            if g["via"] in self.list_sources:
                continue
            for mode in g["routes"]:
                if (g["via"], g["action"], mode) not in paths:
                    self.gaps[g["via"] + "/" + mode] += 1
        return dict(dash=dash["value"], sources=sorted(eligible), paths=sorted(paths))

    def selections_test(self):
        # Match every permitted selection and stat in the installed profile.
        for owner, rule in self.released[2].items():
            low, high = (
                [k for k, v in rule["members"].items() if v["level"] == tier]
                for tier in (0, 1)
            )
            for job in rule["slots"]:
                for ability in self.pr.n["initiate_cantrips"]["ability_choices"]:
                    for pair_ in combinations(sorted(low), rule["count"]):
                        for title in high:
                            bg = rule["background"]
                            p = dict(
                                origin_ability=[ability],
                                origin_cantrips=list(pair_),
                                origin_spell=[title],
                            )
                            s = self.pr.s
                            x = s.build(
                                job,
                                "Halfling",
                                bg,
                                "array",
                                s.scores.array,
                                s.boosts[bg][0],
                                p,
                                {},
                                witness=True,
                            )[0]
                            a = self.pr.actor(x)
                            view = self.project(a)
                            require(
                                view["sources"] == [owner] and len(view["paths"]) == 4,
                                view,
                            )
                            self.selections[owner + "/" + job] += 1
                            # Keep all installed choices composable with other providers.
                            for species in s.kinds:
                                changes = dict(p)
                                if species == "Gnome":
                                    changes["ancestry"] = ["Forest"]
                                if species == "Human":
                                    changes.update(
                                        feat=["Magic Initiate"],
                                        list=["Druid"],
                                        feat_ability=[ability],
                                    )
                                spec = s.build(
                                    job,
                                    species,
                                    bg,
                                    "array",
                                    s.scores.array,
                                    s.boosts[bg][0],
                                    changes,
                                    {},
                                    witness=True,
                                )[0]
                                observed = self.project(self.pr.actor(spec))
                                require(
                                    [
                                        path
                                        for path in observed["paths"]
                                        if path[0] == owner
                                    ]
                                    == view["paths"],
                                    str((owner, species, observed)),
                                )

    def report(self):
        require(
            len(self.cast) == sum(map(len, self.pr.s.spells.values())),
            "incomplete cast screen",
        )
        require(set(self.funded) == set(self.released[0]), str(self.funded))
        require(
            set(self.prices) == set(self.released[1]["choices"]),
            "unseen funding alternative",
        )
        return dict(
            prices=len(self.prices),
            projected=self.count,
            speeds=dict(self.menu),
            installed=dict(self.selections),
            screened=dict(Counter(self.cast.values())),
            permissions=self.cast,
            grants=dict(self.funded),
            actions=sorted(self.actions),
            funded_paths=sorted(self.paths),
            outside_funding=dict(self.gaps),
        )
