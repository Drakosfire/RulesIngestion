"""One trace per distinct requirement, joined by source, never by character name."""

import csv
from collections import Counter
from semantic_lifting.reviewed import require
from semantic_lifting.first_level import norm
from review import ROUTES, FORMS, lines


def inventory(path):
    with path.open(newline="") as f:
        rows = list(csv.DictReader(f))
    by_id = {r["id"]: r for r in rows}
    require(
        len(by_id) == len(rows) and sum(r["kind"] == "spell" for r in rows) == 339,
        "catalog",
    )
    return by_id


class Trace:
    def __init__(self, graph, programs, pr, catalog, engine, services):
        self.graph, self.rows, self.pr, self.catalog = graph, programs, pr, catalog
        self.entries = {}
        self.outcomes = {}
        self.unproved = set()
        self.events = Counter()
        self.grant_cost = {}
        for rust, fn, host, defn, _ in ROUTES.values():
            require(fn in (engine / "src" / rust).read_text(), fn)
            require(defn in (services / host).read_text(), defn)
        for i, (when, _, ids, ops, route, rule) in lines("clauses.txt"):
            # Older prose may describe one chosen score assignment or one loadout.
            # Only reuse operations and evidence, not a sample as the legality rule.
            if when in ("all", "cast", "initiate", "light"):
                self.add("clause", str(i), route, ids.split(), when, ops)
        for key, rule in FORMS.items():
            self.add("standard", key, "menu", [key], "all", rule)
        for k, r in catalog.items():
            if r["kind"] in ("gear", "weapon"):
                self.add(
                    "equipment",
                    k,
                    "weapon" if r["kind"] == "weapon" else "inventory",
                    [k],
                    "if available",
                    "bind use",
                )
        for k in pr.s.prices:
            self.add(
                "market", k, "inventory", [k.split("/")[0]], "purchase", "choose pay"
            )
        for key in graph.nodes:
            if key.startswith(
                ("mastery_", "armor_", "glossary_long_rest_", "glossary_short_rest_")
            ) or key in {
                "weapon_ammunition",
                "weapon_heavy",
                "weapon_loading",
                "weapon_finesse",
                "weapon_reach",
                "weapon_thrown",
                "weapon_two_handed",
                "weapon_versatile",
                "pact_blade_attack",
                "pact_blade_end",
                "warlock_invocation_unique",
            }:
                route = (
                    "rest"
                    if "rest_" in key
                    else "mastery"
                    if key.startswith("mastery_")
                    else "weapon"
                    if key.startswith("weapon_")
                    else "feature"
                )
                self.add(
                    "dependency", key, route, [key], "when applicable", "guard resolve"
                )
        for job, tier in pr.s.spells:
            suffixes = (
                ("cantrip_initial", "cantrips")
                if not tier
                else ("always_prepared", "prepare_initial", "prepare_replace")
            )
            for suffix in suffixes:
                key = job.lower() + "_" + suffix
                if key in graph.nodes and (
                    suffix != "prepare_replace"
                    or "Long Rest" in graph.nodes[key].get("claim", "")
                ):
                    self.add(
                        "dependency", key, "casting", [key], job, "select maintain"
                    )
        self.spells = set()
        for (job, tier), pool in pr.s.spells.items():
            for title, (source, _) in pool.items():
                key = pr.spells[title]
                self.spells.add(key)
                require(
                    catalog[key]["kind"] == "spell"
                    and graph.nodes[key]["level"] == tier,
                    key,
                )
                self.add("list", key, "casting", [key, source], job, "choose")

    def add(self, family, key, route, ids, when, ops):
        require(ids, "no evidence keys for " + key)
        token = (family, key, when, ops)
        self.events[token] += 1
        if token in self.entries:
            return
        rust, _, host, _, limit = ROUTES[route]
        refs = {
            k: sorted(self.graph.links(k, "supported_by"))
            if k in self.graph.nodes
            else []
            for k in ids
        }
        missing = [
            k
            for k, links in refs.items()
            if not links
            or not all(r in self.graph.evidence or r.startswith("pdf:") for r in links)
        ]
        r = self.catalog.get(key, {})
        self.entries[token] = dict(
            family=family,
            key=key,
            applies=when,
            operations=ops,
            gold=refs,
            missing=missing,
            status=r.get("status", "no catalog verdict"),
            gap=r.get("remaining", ""),
            program=self.rows.get(key, {}).get("sha256"),
            engine=rust,
            buddy=host,
            limit=limit,
        )

    def observe(self, a):
        for key in a["sources"]:
            self.add("source", key, "feature", [key], "selected", "bind")
        for key in a["choices"].get("mastery", []):
            self.add(
                "mastery",
                key,
                "mastery",
                [
                    key,
                    "mastery_" + self.pr.s.weapons[key]["mastery"].lower(),
                    *[i for i in a["sources"] if i.endswith("_weapon_mastery")],
                ],
                a["job"],
                "guard apply",
            )
        for key, info in a["accounts"].items():
            self.add(
                "account",
                key,
                "rest",
                [
                    k
                    for k in a["sources"]
                    if k == key
                    or (":" in key and k.endswith(("_spell_slots", "_pact_slots")))
                ],
                a["job"] if ":" in key else "granted",
                str((info["capacity"], sorted(info["refresh"].items()))),
            )
        for g in a["grants"]:
            key = g["action"]
            require(self.pr.spells[norm(g["label"])] == key and key in self.spells, key)
            for method in g["routes"] or ["book only"]:
                if method not in ("book only", "no slot", "ritual", "read book ritual"):
                    require(method in a["accounts"], method)
                variant = str(
                    (method, g["ability"], g["condition"], g["book"], g["prepared"])
                )
                self.grant_cost[("grant", key, g["via"], variant)] = method
                self.add("grant", key, "casting", [key, g["via"]], g["via"], variant)
        for name in ("skills", "saves", "tools", "languages"):
            for choice in a[name]:
                self.add(
                    "training",
                    choice,
                    "checks" if name in ("skills", "saves") else "sheet",
                    [
                        "proficiency_no_double"
                        if name != "languages"
                        else "origin_languages"
                    ],
                    name,
                    "derive",
                )

    def link(self, host):
        # Cross-reference projected routes without treating a menu as a mutation.
        for token, entry in self.entries.items():
            family, key, when, _ = token
            verdict = None
            if family == "list":
                verdict = host.cast[when + "/" + key]
            if family == "standard":
                verdict = "menu and worker speed" if key == "action_dash" else "menu"
            if family == "source" and key in host.funded:
                verdict = "funding predicate"
            if family == "grant":
                verdict = "outside measured funding paths"
                for owner, action, cost in host.paths:
                    if (
                        owner == when
                        and action == key
                        and self.grant_cost[token] == cost
                    ):
                        verdict = "funding path observed for source and cost"
                        break
            entry["observed"] = verdict or "port only"
            entry["occurrences"] = self.events[token]
            # No extrapolation from a related port or display route to all consequences.
            if family == "clause" and when == "all" and not verdict:
                self.unproved.add(key)
        self.outcomes = Counter(v["observed"] for v in self.entries.values())
        require(
            self.spells & self.rows.keys()
            == {
                key
                for key in self.spells
                if self.catalog[key]["status"] == "constructed"
            },
            "spell identity mismatch",
        )
        require(
            not (self.spells - {k[1] for k in self.entries if k[0] == "grant"}),
            "unwitnessed list member",
        )

    def report(self):
        return dict(
            counts=dict(Counter(k[0] for k in self.entries)),
            missing=sorted({k for v in self.entries.values() for k in v["missing"]}),
            spell_status=dict(Counter(self.catalog[k]["status"] for k in self.spells)),
            spells_with_program=len(self.spells & self.rows.keys()),
            observations=dict(self.outcomes),
            unverified_shared_clauses=len(self.unproved),
        )
