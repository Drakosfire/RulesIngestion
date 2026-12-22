"""Compile a bounded stage graph onto a verified initial-request artifact."""

from semantic_lifting.derive import Route, derive
from semantic_lifting.reviewed import canonical, digest, require
from semantic_lifting.srd_program import one


class Effects(Route):
    def maintenance(self, action):
        mode = self.concept(action, "duration_mode")
        life = one(
            (
                e["subject"]
                for e in self.g.edges
                if e["predicate"] == "defines"
                and e["object"] == mode
                and "on_termination" in self.g.nodes[e["subject"]]
            ),
            "maintenance",
        )
        require(
            self.field(life, "on_termination") == "release_dependents"
            and self.field(life, "interrupt_subject") == "holder",
            "release semantics",
        )
        cause = self.concept(life, "termination_condition")
        corroboration = self.single(life, "interruption_evidence")
        require(
            corroboration in self.links(mode, "has_rule")
            and cause in self.links(corroboration, "uses_concept")
            and cause in self.field(corroboration, "mechanics.end_events"),
            "termination drift",
        )
        return {
            "mode": mode,
            "rule": life,
            "breaks": [cause],
            "evidence": corroboration,
        }

    def implications(self):
        # Include the reviewed condition vocabulary even for external grants.
        consequences = {}
        for rule in sorted(
            {
                e["subject"]
                for e in self.g.edges
                if e["predicate"] == "lifetime_evidence"
            }
        ):
            glossary = self.single(rule, "lifetime_evidence")
            parent = self.concept(rule, "condition")
            implied = self.links(rule, "uses_concept", "entailed_condition")
            require(
                parent not in consequences
                and glossary in self.links(parent, "has_rule")
                and rule in self.links(glossary, "uses_concept"),
                "condition identity",
            )
            lifetimes = self.field(glossary, "inherited_lifetimes")
            require(
                implied
                == set(lifetimes)
                == {
                    c.casefold()
                    for c in self.field(glossary, "mechanics.applies_conditions")
                },
                "entailment drift",
            )
            for c, life in lifetimes.items():
                require(
                    life in ("source", "independent")
                    and (life == "independent")
                    == bool(self.node(glossary)["mechanics"].get(c + "_persists")),
                    "retention drift",
                )
            self.node(rule)
            consequences[parent] = {
                "rule": rule,
                "grants": lifetimes,
                "evidence": glossary,
            }

        def visit(name, path):
            require(name not in path and len(path) < 16, "condition cycle")
            for child in consequences.get(name, {}).get("grants", {}):
                visit(child, path + (name,))

        for parent in consequences:
            visit(parent, ())
        return consequences

    def stage(self, key, owned, first):
        n = self.node(key)
        require(self.field(key, "actor") == "target", "save recipient")
        ability = self.concept(key, "save_ability")
        resolution = self.concept(key, "resolution")
        require(ability in self.g.nodes and resolution in self.g.nodes, "save identity")
        voluntary = one(
            (
                v
                for v in self.links(key, "uses_concept")
                if self.g.nodes[v].get("mechanics", {}).get("roll_required") is False
                and resolution in self.g.links(v, "uses_concept")
            ),
            "voluntary policy",
        )
        require(self.field(voluntary, "mechanics.result") == "failure", "choice result")
        exceptions = []
        for r in sorted(owned):
            if self.g.nodes[r].get("outcome") != "automatic_success":
                continue
            require(
                any(
                    e["subject"] == r
                    and e["predicate"] == "exception_to"
                    and e["object"] == key
                    and e.get("scope") == "save_outcome"
                    for e in self.g.edges
                ),
                "exception scope",
            )
            require(
                voluntary in self.links(r, "exception_to")
                and self.field(r, "priority_over") == "voluntary_failure",
                "exception priority",
            )
            flags = self.field(r, "any_of")
            require(flags and self.field(r, "actor") == "target", "exception actor")
            exceptions.append({"rule": r, "any": flags})
        follow = self.links(key, "followup_on_failure")
        require(len(follow) <= 1 and follow <= owned, "stage destination")
        lifetime = self.field(key, "failure_lifetime")
        success = self.field(key, "success_scope")
        grants = sorted(self.links(key, "uses_concept", "failure_condition"))
        require(
            all(c in self.g.nodes for c in grants)
            and self.field(key, "dependent_on_maintenance") is True,
            "grant ownership",
        )
        require(
            lifetime in ("until_followup", "effect", "retain")
            and success in ("no_grant", "unspecified", "target", "cast"),
            "unsupported lifetime",
        )
        require(
            bool(grants) == (lifetime != "retain")
            and (lifetime != "until_followup" or follow),
            "incomplete grant",
        )
        require(
            first == (success == "no_grant") and (not first or grants), "entry scope"
        )
        if "conditions" in n.get("mechanics", {}):
            require(
                set(grants) == {c.casefold() for c in n["mechanics"]["conditions"]},
                "grant coverage",
            )
        boundaries = [] if first else self.field(key, "boundaries")
        require(first or boundaries, "follow-up timing")
        require(
            len({b["event"] for b in boundaries}) == len(boundaries),
            "duplicate subscription",
        )
        for b in boundaries:
            require(
                b["owner"] == "recipient"
                and b["occurrence"] in ("each", "next")
                and (b["occurrence"] == "each") == (lifetime == "retain"),
                "boundary",
            )
        mechanics = n.get("mechanics", {})
        if "triggers" in mechanics:
            require(
                set(mechanics["triggers"]) == {b["event"] for b in boundaries},
                "trigger coverage",
            )
        if "advantage_trigger" in mechanics:
            require(
                mechanics["advantage_trigger"] in {b["event"] for b in boundaries},
                "advantage scope",
            )
        return {
            "ability": ability,
            "voluntary": voluntary,
            "exceptions": exceptions,
            "grants": grants,
            "lifetime": lifetime,
            "success": success,
            "next": next(iter(follow), None),
            "boundaries": boundaries,
            "advantage": mechanics.get("advantage_trigger"),
            "self_release_blocks": sorted(
                self.links(key, "uses_concept", "blocks_self_release")
            ),
        }

    def compile(self, action, initial):
        owned = self.links(action, "has_rule")
        stages = {}
        key = initial
        while key:
            require(
                key in owned and key not in stages and len(stages) < 16, "stage cycle"
            )
            stages[key] = self.stage(key, owned, key == initial)
            key = stages[key]["next"]
        require(
            set(stages) == {r for r in owned if "failure_lifetime" in self.g.nodes[r]},
            "unreachable outcome",
        )
        stops = {}
        for r in sorted(owned):
            if self.g.nodes[r].get("scope") == "cast_target":
                require(
                    self.field(r, "revocation_scope") == "target_source",
                    "release scope",
                )
                for event in self.field(r, "any_of"):
                    require(event not in stops, "ambiguous stop")
                    stops[event] = r
        require(
            not set(stops)
            & {b["event"] for s in stages.values() for b in s["boundaries"]},
            "ambiguous trigger",
        )
        implies = self.implications()
        for s in stages.values():
            for c in s["grants"]:
                for r in self.links(c, "has_rule"):
                    if "applies_conditions" in self.g.nodes[r].get("mechanics", {}):
                        require(c in implies, "missing implication")
        return {
            "entry": initial,
            "stages": stages,
            "stops": stops,
            "maintenance": self.maintenance(action),
            "implies": implies,
            "proof": self.proof,
            "edges": sorted(self.edges),
            "fields": self.values,
        }


def compile_effect(graph, meta, action, revision):
    base = derive(graph, meta, action, revision)
    routes = base["decision"]["routes"]
    require(all(r["hold"] is None for r in routes), str([r["hold"] for r in routes]))
    initial = one((r["recipient"] for r in base["decision"]["binds"].values()), "entry")
    effect = Effects(graph, {}).compile(action, initial)
    base["decision"]["lifecycle"] = effect
    for refs in effect["proof"].values():
        for ref in refs:
            base["evidence"]["units"][ref] = graph.evidence[ref]
    del base["canonical_sha256"]
    return dict(base, canonical_sha256=digest(canonical(base)))
