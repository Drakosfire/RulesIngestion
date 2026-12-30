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
            certified=False,
        )

    def observe(self, a):
        for key in a["sources"]:
            self.add("source", key, "feature", [key], "selected", "bind")
        for key in a["choices"].get("mastery", []):
            self.add(
                "mastery",
                key,
                "mastery",
                [key, *[i for i in a["sources"] if i.endswith("_weapon_mastery")]],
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
                self.add(
                    "grant",
                    key,
                    "casting",
                    [key, g["via"]],
                    g["via"],
                    str(
                        (method, g["ability"], g["condition"], g["book"], g["prepared"])
                    ),
                )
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

    def report(self):
        return dict(
            counts=dict(Counter(k[0] for k in self.entries)),
            missing=sorted({k for v in self.entries.values() for k in v["missing"]}),
            spell_status=dict(Counter(self.catalog[k]["status"] for k in self.spells)),
            spells_with_program=len(self.spells & self.rows.keys()),
            certified=0,
        )
