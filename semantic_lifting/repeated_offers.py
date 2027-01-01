"""Bind paid repetitions to an independently lowered same-owner offer."""

from collections import defaultdict

from .owned_strikes import positive
from .reviewed import Review, canonical, digest, require


class Reader:
    def __init__(self, graph, units):
        self.nodes = graph.nodes
        self.units = units
        self.evidence = graph.evidence
        self.edges = defaultdict(list)
        for edge in graph.edges:
            self.edges[edge["subject"]].append(edge)

    def proof(self, key):
        node = self.nodes[key]
        source = node["sequence_source"]
        links = sorted(self.edges[key], key=canonical)
        roles = [
            e for e in links if "sequence_role" in e or e["predicate"] == "component_of"
        ]
        proof, nodes, evidence = {}, {}, {}
        for name in {key} | {e["object"] for e in roles}:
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
        return stamp, dict(proof=proof, edges=roles, review=stamp)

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
        for edge in proof["edges"]:
            if edge["predicate"] == "component_of":
                continue
            role = edge["sequence_role"]
            require(
                edge["predicate"] == "uses_concept" and role not in roles,
                "sequence relationship",
            )
            roles[role] = edge
        require(
            set(roles) == {"payment", "permission", "activation", "child"},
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
        child = roles["child"]["object"]
        terms = roles["child"]["terms"]
        require(set(terms) == {"count"} and positive(terms["count"]) > 1, "repetition")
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
        sequence = dict(
            owner=owner, child=child, sha256=row["sha256"], count=terms["count"]
        )
        program = dict(
            schema=schema, ports=dict(offer=dict(sequence=sequence, cost=cost)), held=[]
        )
        return dict(
            program=program,
            proof=[proof, *row["proof"]],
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
