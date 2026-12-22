"""Lower typed graph dependencies to the existing initial-request ABI.

Only the projection, decision key and compiler revision enter this module.
No file access, fixture, reference program or executable source text.
"""

from semantic_lifting.reviewed import canonical, digest, require
from semantic_lifting.srd_program import Review, one


class Route:
    def __init__(self, graph, reads):
        self.g = graph
        self.reads = reads
        self.values = {}
        self.edges = set()
        self.proof = {}

        self.outputs = {}
        self.providers = {}
        self.origins = {}

    def node(self, key):
        if key in self.proof:
            return self.g.nodes[key]
        ids = self.g.links(key, "supported_by")
        require(
            key in self.g.nodes and ids and ids <= self.g.evidence.keys(),
            "unsupported " + key,
        )
        self.proof[key] = sorted(ids)
        return self.g.nodes[key]

    def field(self, key, path):
        value = self.node(key)
        for part in path.split("."):
            require(isinstance(value, dict) and part in value, key + "." + path)
            value = value[part]
        self.values[key + "." + path] = value
        return value

    def ref(self, key, path):
        self.field(key, path)
        return "$" + key + "." + path

    def links(self, key, pred, role=None):
        objects = self.g.links(key, pred, role)
        for obj in objects:
            self.edges.add((key, pred, obj, role or ""))
        return objects

    def single(self, key, pred, role=None):
        return one(self.links(key, pred, role), key + " " + pred + " " + str(role))

    def concept(self, key, role):
        return self.single(key, "uses_concept", role)

    def read(self, name, kind):
        require(self.reads.setdefault(name, kind) == kind, "input type " + name)
        return "@" + name

    def input(self, key, field, kind):
        token = self.read(self.field(key, field), kind)
        self.origins.setdefault(token, set()).add(key)
        return token

    def pool(self, key, scope, seen=()):
        """Derive nested subset constraints until the source is a list."""
        require(key not in seen, "cyclic selection pool")
        item = self.node(key)
        if "membership_roles" in item:
            ids = set()
            for role in self.field(key, "membership_roles"):
                ids.update(self.links(key, "uses_concept", role))
            names = [self.g.nodes[i]["name"] for i in ids]
            rows = self.field(key, "rows")
            col = self.field(key, "columns").index(self.field(key, "identity_column"))
            require(
                sorted(names) == sorted(r[col] for r in rows)
                and len(set(names)) == len(names),
                "pool coverage",
            )
            self.values[key + ".members"] = sorted(ids)
            return "$" + key + ".members", [], key
        parent = self.single(key, "selection_pool")
        if scope:
            require(
                any(
                    e.get("scope") == scope
                    for e in self.g.edges
                    if e["subject"] == key
                    and e["predicate"] == "selection_pool"
                    and e["object"] == parent
                ),
                "list scope",
            )
        allowed, guards, table = self.pool(parent, scope, seen + (key,))
        if self.field(key, "op") == "distinct_subset":
            chosen = self.input(key, "selection_input", "ids")
            count = self.ref(key, item.get("count_field", "count"))
            guards.append(("subset", chosen, allowed, count))
        else:
            require(
                self.field(key, "op") == "one_of"
                and self.field(key, "count") == 1
                and self.field(key, "always_prepared") is True,
                "unsupported choice",
            )
            chosen = self.input(key, "selection_input", "id")
            guards.append(("in", chosen, allowed))
        return chosen, guards, table

    def resources(self, grant, level, consistent):
        alternatives = []
        if "free_casts_per_long_rest" in self.node(grant):
            remaining = self.input(grant, "use_input", "integer")
            consistent.append(
                ("between", remaining, 0, self.ref(grant, "free_casts_per_long_rest"))
            )
            alternatives.append(("le", 1, remaining))
            require(
                self.field(grant, "slot_cast_allowed") is True,
                "unsupported slot policy",
            )
        cost = self.single(grant, "payment")
        cap = self.single(cost, "capacity")
        limit = self.single(cost, "turn_limit")
        require(
            self.field(cost, "mechanics.requires_slot_at_least_spell_level") is True
            and self.field(limit, "mechanics.applies_to_slotless_casts") is False,
            "payment policy",
        )
        stock = self.input(cost, "stock_input", "integer")
        used = self.input(limit, "usage_input", "integer")
        max_use = self.ref(limit, "mechanics.slot_spends_for_casting_per_turn")
        price = self.ref(cost, "mechanics.slots_spent_on_cast")
        amount = one(
            [
                e["scope"]
                for e in self.g.edges
                if e["subject"] == cost and e["predicate"] == "capacity"
            ],
            "capacity tier",
        )
        consistent.extend(
            [
                ("between", stock, 0, self.ref(cap, amount)),
                ("between", used, 0, max_use),
            ]
        )
        alternatives.append(
            (
                "all",
                ("le", level, self.ref(cap, "slot_tier")),
                ("le", price, stock),
                ("le", ("add", used, price), max_use),
            )
        )
        return ("any", *alternatives)

    def threshold(self, rule, source):
        formula = self.single(rule, "default_threshold")
        require(formula in self.links(rule, "uses_concept"), "threshold context")
        policy = self.single(formula, "ability_policy")
        require(
            policy == self.concept(formula, "ability_source_context")
            and self.field(policy, "subject") == "grant_instance",
            "provider context",
        )
        self.providers.update(formula=formula, policy=policy, ability=source)
        args = [self.ref(formula, "mechanics.base")]
        terms = self.field(formula, "mechanics.adds")
        require(len(set(terms)) == len(terms), "duplicate terms")
        for term in terms:
            provider = self.single(formula, term)
            self.providers[term] = provider
            if self.node(provider).get("argument") == "casting_score":
                score = ("lookup", self.read("scores", "integers"), "%casting")
                args.append(("range", self.ref(provider, "rows"), score))
            else:
                args.append(self.ref(provider, term))
        return ("add", *args)

    def prepare(self, action, grant, access):
        require(
            self.field(access, "mechanics.features_can_grant_access") is True,
            "feature access",
        )
        require(grant in self.links(access, "preparation_source"), "grant")
        source = self.single(grant, "ability_provider")
        provider = self.node(source)
        guards = []
        consistent = [("eq", self.read("instances", "integer"), 1)]
        scope = None
        if self.links(grant, "entitled_by"):
            origin = self.single(grant, "entitled_by")
            owner = self.concept(origin, "source")
            feature = self.concept(origin, "granted_feature")
            require(
                feature
                == self.field(origin, "entitlement.feature")
                == self.concept(grant, "source")
                == self.concept(source, "source"),
                "feature identity",
            )
            require(
                self.field(source, "choice_scope") == self.field(grant, "choice_scope")
                and self.field(source, "list") == self.field(grant, "list"),
                "instance",
            )
            require(
                self.field(
                    self.single(grant, "allowance"),
                    "consumes_changeable_preparation_allowance",
                )
                is False,
                "allowance",
            )
            scope = self.field(origin, "entitlement.list")
            guards.append(("eq", self.input(origin, "source_input", "id"), owner))
            require(
                scope.title() in self.field(source, "available_lists"), "allowed list"
            )
            require(
                self.single(grant, "payment")
                == self.concept(grant, "separate_owned_slot_route")
                and self.concept(grant, "p105_limit_only_for_slot_route")
                == self.single(self.single(grant, "payment"), "turn_limit"),
                "slot scope",
            )
        if self.field(source, "ability_kind") == "choice":
            casting = self.input(source, "ability_input", "id")
            guards.append(("in", casting, self.ref(source, "ability_choices")))
            _, minor, _ = self.pool(source, scope)
            guards.extend(minor)
        else:
            require(provider["ability_kind"] == "fixed", "ability type")
            casting = self.ref(source, "ability")
            owner = self.single(grant, "governed_by")
            require(
                self.concept(source, "source") == self.concept(owner, "source")
                and self.field(source, "feature_scope")
                == self.field(grant, "scope.feature"),
                "class provider",
            )
            require(
                self.field(grant, "count") == self.field(owner, "prepared_count"),
                "capacity",
            )
        choices, checks, table = self.pool(grant, scope)
        guards.extend(checks)
        level = self.ref(action, "level")
        if self.node(grant).get("op") == "distinct_subset":
            guards.extend(
                [
                    ("in", self.read("action", "id"), choices),
                    ("le", level, self.ref(grant, "slot_level_limit")),
                ]
            )
        else:
            guards.extend(
                [
                    ("eq", self.read("action", "id"), choices),
                    ("eq", level, self.ref(grant, "level")),
                ]
            )
        capacity = self.single(self.single(grant, "payment"), "capacity")
        profile = [
            ("eq", "@action", self.ref(action, "id")),
            ("eq", level, self.ref(table, "level")),
            (
                "eq",
                self.input(capacity, "class_input", "id"),
                self.concept(capacity, "source"),
            ),
            (
                "eq",
                self.input(capacity, "level_input", "integer"),
                self.ref(capacity, "scope.character_level"),
            ),
            (
                "eq",
                self.input(capacity, "rank_input", "integer"),
                self.ref(capacity, "level"),
            ),
        ]
        available = self.resources(grant, level, consistent)
        self.outputs.update(
            within_profile=("all", *profile),
            consistent=("all", *consistent),
            access=("all", *guards),
            available=available,
            casting=("copy", casting),
        )
        kind = self.field(action, "kind")
        policy = one(
            [
                k
                for k, v in self.g.nodes.items()
                if v.get("applies_to_kind") == kind and v.get("event")
            ],
            "save policy",
        )
        trigger = self.field(policy, "event")
        event = one(
            [
                k
                for k in self.links(action, "has_rule")
                if self.g.nodes[k].get("trigger") == trigger
            ],
            "initial event",
        )
        require(
            self.field(event, "actor") == "target"
            and self.concept(event, "resolution") in self.links(policy, "uses_concept"),
            "recipient",
        )
        target = self.concept(event, "save_ability")
        require(target in self.g.nodes, "target ability")
        conditions = [
            self.read("casting_gates", "boolean"),
            self.read("eligible", "boolean"),
        ]
        for key in sorted(
            {
                e["subject"]
                for e in self.g.edges
                if e["object"] == event
                and e["predicate"] == "exception_to"
                and e.get("scope") == "save_outcome"
            }
        ):
            require(self.field(key, "outcome") == "automatic_success", "exception")
            self.edges.add((key, "exception_to", event, "save_outcome"))
            conditions.append(
                (
                    "eq",
                    (
                        "any_flag",
                        self.read("target_traits", "flags"),
                        self.ref(key, "any_of"),
                    ),
                    False,
                )
            )
        self.providers.update(recipient=event, grant=grant)
        self.origins.update(
            {
                "@action": {action},
                "@casting_gates": {action},
                "@eligible": {event},
                "@instances": {grant},
                "@scores": {source},
                target: {event},
            }
        )
        self.outputs.update(
            dc=self.threshold(policy, source),
            save_ability=("copy", target),
            encounter=("all", *conditions),
        )

    def sources(self, steps):
        """Transitive operation provenance. Each ID indexes the physical proof."""
        seen = {}
        for name, op, *args in steps:
            nodes = set()
            for arg in args:
                if not isinstance(arg, str):
                    continue
                if arg.startswith("$"):
                    nodes.add(arg[1:].split(".")[0])
                elif arg.startswith("%"):
                    nodes.update(seen[arg[1:]])
                else:
                    nodes.update(self.origins.get(arg, ()))
            if name == "dc":
                nodes.update(self.providers.values())
            if name == "access":
                nodes.add(self.providers["grant"])
            require(nodes and nodes <= self.proof.keys(), "unsourced operation " + name)
            seen[name] = sorted(nodes)
        return seen

    def emit(self):
        """Topological walk. Named outputs are the v2 ABI. Share repeated expressions."""
        steps = []
        memo = {}
        visiting = set()

        def visit(expr, label=None):
            if isinstance(expr, str) and expr.startswith("%"):
                name = expr[1:]
                return visit(self.outputs[name], name)
            if not isinstance(expr, tuple):
                return expr
            key = (expr, label)
            if key in memo:
                return memo[key]
            require(key not in visiting, "cycle")
            visiting.add(key)
            op, *args = expr
            resolved = [visit(arg) for arg in args]
            name = label or "v" + str(len(steps))
            steps.append([name, op, *resolved])
            visiting.remove(key)
            memo[key] = "%" + name
            return memo[key]

        for name, expr in self.outputs.items():
            visit(expr, name)
        require(len(steps) <= 128, "program size")
        return steps


def derive(graph, meta, action, compiler):
    """Resolve each independent preparation source. A hold cannot become an option."""
    reads = {"actor": "id", "target": "id", "action": "id", "selected": "optional_id"}
    routes = []
    bindings = {}
    grants = sorted(
        {
            (e["object"], e["subject"])
            for e in graph.edges
            if e["predicate"] == "preparation_source"
        }
    )
    require(0 < len(grants) <= 32, "grant inventory")
    for grant, access in grants:
        r = Route(graph, reads)
        hold = None
        steps = []
        sources = {}
        try:
            r.prepare(action, grant, access)
            steps = r.emit()
            sources = r.sources(steps)
        except (Review, KeyError, ValueError) as exc:
            hold = str(exc)
            steps = []
        bindings[grant] = r.providers
        routes.append(
            {
                "id": grant,
                "hold": hold,
                "steps": steps,
                "proof": r.proof,
                "edges": sorted(r.edges),
                "checks": {"providers": r.providers, "sources": sources},
                "values": r.values,
            }
        )
    require(len(bindings) == len(routes), "ambiguous grants")
    used = {i for route in routes for ids in route["proof"].values() for i in ids}
    body = {
        "schema_version": "rules_formal_artifact_v2",
        "rule_id": action,
        "rule_version": str(meta["revision"]),
        "ruleset_id": meta["ruleset"],
        "inputs": reads,
        "decision": {"routes": routes, "binds": bindings},
        "evidence": {
            "graph": meta,
            "units": {i: graph.evidence[i] for i in sorted(used)},
        },
        "compiler": {"id": "rulesingestion.derived", "revision": compiler},
        "review": meta["review"],
    }
    return dict(body, canonical_sha256=digest(canonical(body)))
