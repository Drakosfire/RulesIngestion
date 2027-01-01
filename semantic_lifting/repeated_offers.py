"""Bind a paid sequence to independently lowered same-owner offers."""

from collections import Counter, defaultdict

from .owned_strikes import positive
from .reviewed import Review, canonical, digest, require


def independent_choices(terms, owner):
    """Require all orders. A quota, restricted combination or shortened list is not free choice."""
    if set(terms) == {"choices", "count"}:
        keys = terms["choices"]
        count = positive(terms["count"])
        require(
            isinstance(keys, list) and len(keys) == len(set(keys)), "duplicate choice"
        )
        children = set(keys)
    else:
        require(
            set(terms) == {"owner", "options"} and terms["owner"] == owner,
            "choice owner",
        )
        options = terms["options"]
        require(
            isinstance(options, list)
            and options
            and all(isinstance(order, list) for order in options),
            "order list",
        )
        count = positive(len(options[0]))
        orders = set(map(tuple, options))
        children = {child for order in orders for child in order}
        # Cardinality suffices once every order is distinct and the width is fixed.
        require(
            all(len(order) == count for order in orders)
            and len(options) == len(orders) == len(children) ** count,
            "incomplete orders",
        )
    require(
        count > 1
        and len(children) > 1
        and all(isinstance(k, str) and k.strip() for k in children),
        "choice domain",
    )
    return sorted(children), count


def selection(terms, owner):
    """A single listed combination only becomes reorderable by explicit review."""
    if set(terms) != {"owner", "options", "order"}:
        keys, count = independent_choices(terms, owner)
        return keys, count, None
    require(terms["order"] == "any" and terms["owner"] == owner, "fixed mix owner or order")
    options = terms["options"]
    require(isinstance(options, list) and len(options) == 1, "fixed mix alternatives")
    uses = options[0]
    require(isinstance(uses, list) and all(isinstance(k, str) and k.strip() for k in uses),
            "fixed mix references")
    quotas = Counter(uses)
    require(len(quotas) > 1, "fixed mix domain")
    return sorted(quotas), positive(len(uses)), dict(quotas)


class Reader:
    def __init__(self, graph, units):
        self.nodes = graph.nodes
        self.units = units
        self.evidence = graph.evidence
        self.edges = defaultdict(list)
        for edge in graph.edges:
            self.edges[edge["subject"]].append(edge)

    def source_owner(self, key, owner):
        """Only reconcile a documented continuation inside an already owned action."""
        source = self.nodes[key]["mechanics"].get("owner", owner)
        if owner == source:
            return owner, []
        require("definition_witness" not in self.nodes[source], "different definition")
        refs = [e for e in self.edges[source] if e["predicate"] == "evidence_for"]
        require(
            len(refs) == 1
            and refs[0]["basis"] == "context"
            and refs[0]["object"] == owner,
            "ambiguous continuation",
        )
        children, _, _ = selection(self.nodes[key]["mechanics"], source)
        links = []
        for origin, subjects in [
            (owner, [source, key, *children]),
            (source, [key, *children]),
        ]:
            for target in subjects:
                (edge,) = [
                    e
                    for e in self.edges[origin]
                    if e["predicate"] == "uses_concept" and e["object"] == target
                ]
                links.append(edge)
        for k in [key, *children]:
            (edge,) = [e for e in self.edges[k] if e["predicate"] == "component_of"]
            require(
                edge["object"] == owner and edge.get("basis") == "printed_statblock",
                "foreign section",
            )
            links.append(edge)
        return source, sorted([*refs, *links], key=canonical)

    def proof(self, key):
        node = self.nodes[key]
        source = node["sequence_source"]
        links = sorted(self.edges[key], key=canonical)
        roles = [
            e for e in links if "sequence_role" in e or e["predicate"] == "component_of"
        ]
        proof, nodes, evidence = {}, {}, {}
        names = {key} | {e["object"] for e in roles}
        support = []
        if any(e.get("sequence_role") == "choice" for e in roles):
            owners = [e["object"] for e in roles if e["predicate"] == "component_of"]
            require(len(owners) == 1, "ambiguous choice owner")
            owner = owners[0]
            origin, support = self.source_owner(key, owner)
            names.add(origin)
            links.extend(support)
        for name in names:
            root = self.nodes[name]
            refs = sorted(
                e["object"]
                for e in self.edges[name]
                if e["predicate"] == "supported_by"
            )
            require(refs and root["id"] == name, "unproven sequence term")
            proof[name] = refs
            nodes[name] = {k: v for k, v in root.items() if k != "sequence_review"}
            for ref in refs:
                if ref.startswith("pdf:"):
                    require(ref.split(":")[1] == source, "foreign sequence book")
                    evidence[ref] = ref
                else:
                    require(
                        self.units.get(ref) and ref in self.evidence,
                        "missing sequence evidence",
                    )
                    evidence[ref] = [
                        self.evidence[ref],
                        digest(self.units[ref].encode()),
                    ]
        stamp = digest(canonical([key, nodes, links, proof, evidence]))
        return stamp, dict(
            proof=proof,
            edges=roles,
            review=stamp,
            **({"continuation": support} if support else {}),
        )

    def compile(self, key, schema, rows):
        node = self.nodes[key]
        stamp, proof = self.proof(key)
        require(node["sequence_review"] == stamp, "changed sequence")
        (w,) = node["component_witnesses"]
        (owner,) = [
            e["object"] for e in proof["edges"] if e["predicate"] == "component_of"
        ]
        require(
            w["owner"] == owner
            and w["section"] == "Actions"
            and self.nodes[owner]["definition_witness"]["source"]
            == node["sequence_source"],
            "sequence owner",
        )
        roles = {}
        choices = {}
        for edge in proof["edges"]:
            if edge["predicate"] == "component_of":
                continue
            role = edge["sequence_role"]
            if role == "choice":
                key_id = edge["object"]
                require(
                    edge["predicate"] == "uses_concept"
                    and key_id not in choices
                    and isinstance(edge["terms"], dict),
                    "duplicate or qualified choice",
                )
                choices[key_id] = edge
                continue
            require(
                edge["predicate"] == "uses_concept" and role not in roles,
                "sequence relationship",
            )
            roles[role] = edge
        require(
            set(roles)
            == (
                {"payment", "permission", "activation"}
                | (set() if choices else {"child"})
            ),
            "incomplete sequence",
        )
        require(
            self.nodes[roles["permission"]["object"]]["mechanics"][
                "listed_actions_supplement_general"
            ]
            is True,
            "sequence permission",
        )
        require(
            roles["activation"]["terms"] == {"payment": "once", "selection": "per_use"},
            "unsupported activation",
        )
        cost = roles["payment"]["terms"]
        require(
            set(cost) == {"pool", "amount"}
            and isinstance(cost["pool"], str)
            and cost["pool"].strip(),
            "sequence cost",
        )
        positive(cost["amount"])
        if choices:
            origin, _ = self.source_owner(key, owner)
            keys, count, quotas = selection(node["mechanics"], origin)
            require(set(keys) == choices.keys(), "different choice domain")
        else:
            keys = [roles["child"]["object"]]
            terms = roles["child"]["terms"]
            require(
                set(terms) == {"count"} and positive(terms["count"]) > 1, "repetition"
            )
            count = terms["count"]
        pins = {}
        evidence = [proof]
        for child in keys:
            row = rows[child]
            body = row["program"]
            offer = body["ports"]["offer"]
            require(
                body["schema"] == schema
                and body["held"] == []
                and set(body["ports"]) == {"offer"}
                and self.nodes[child]["strike_source"] == node["sequence_source"]
                and offer["profile"]["owner"] == owner
                and offer["cost"] == cost
                and digest(canonical(body)) == row["sha256"],
                "unbound child",
            )
            evidence.extend(row["proof"])
            pins[child] = row["sha256"]
        sequence = dict(owner=owner, count=count)
        if choices:
            for child, edge in choices.items():
                terms = edge["terms"]
                if quotas is None:
                    require(terms == {}, "qualified free choice")
                else:
                    require(set(terms) == {"count"} and positive(terms["count"]) == quotas[child],
                            "inconsistent child quantity")
            sequence["choices"] = pins
            if quotas is not None:
                sequence["quotas"] = quotas
        else:
            sequence.update(child=keys[0], sha256=pins[keys[0]])
        program = dict(
            schema=schema, ports=dict(offer=dict(sequence=sequence, cost=cost)), held=[]
        )
        return dict(
            program=program,
            proof=evidence,
            sha256=digest(canonical(program)),
        )


def extend(graph, units, schema, rows, holds):
    candidates = {
        k
        for k, n in graph.nodes.items()
        if "sequence_review" in n or "sequence_source" in n
    }
    candidates.update(e["subject"] for e in graph.edges if "sequence_role" in e)
    if not candidates:
        return
    reader = Reader(graph, units)
    for k in sorted(candidates):
        require(k not in rows, "sequence collision")
        try:
            rows[k] = reader.compile(k, schema, rows)
        except (
            Review,
            KeyError,
            TypeError,
            ValueError,
            IndexError,
            AttributeError,
        ) as error:
            holds[k] = {__name__: str(error) or "incomplete sequence"}
        else:
            holds[k] = {}
