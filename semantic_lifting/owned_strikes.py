"""Lower reviewed owner-bound attacks through the common offer port."""

from collections import defaultdict
import re
from .reviewed import canonical, digest, require, Review
from .offers import dice


def positive(n):
    require(type(n) is int and 0 < n <= 10000, "positive quantity")
    return n


def hit_damage(value):
    """A list gives ordered, simultaneous parts of one hit. Keep scalar bodies stable."""
    if isinstance(value, list):
        require(len(value) >= 2, "incomplete components")
        return {"components": [pool(part) for part in value]}
    return pool(value)


def pool(damage):
    require(isinstance(damage, dict), "damage record")
    require(set(damage) == {"type", "amount", "dice"}, "damage scope")
    kind = damage["type"]
    require(isinstance(kind, str) and kind.strip() == kind and kind, "damage type")
    fixed = positive(damage["amount"])
    if damage["dice"] is None:
        return {"kind": kind, "fixed": fixed}
    parsed = re.fullmatch(r"([1-9]\d*d[1-9]\d*)([+-]\d+)?", damage["dice"])
    require(parsed, "unbound damage")
    modifier = int(parsed[2] or 0)
    require(abs(modifier) <= 10000, "damage modifier")
    return dict(kind=kind, average=fixed, modifier=modifier, **dice(parsed[1]))


class Reader:
    def __init__(self, g, units):
        self.nodes = g.nodes
        self.refs = defaultdict(set)
        self.links = defaultdict(list)
        self.units = units
        self.evidence = g.evidence
        for edge in g.edges:
            key = edge["subject"]
            if edge["predicate"] == "supported_by":
                self.refs[key].add(edge["object"])
            else:
                self.links[key].append(edge)

    def proof(self, k):
        edges = sorted(self.links[k], key=canonical)
        roles = [
            e for e in edges if "strike_role" in e or e["predicate"] == "component_of"
        ]
        proof = {}
        nodes = {}
        citations = {}
        for name in {k} | {e["object"] for e in roles}:
            refs = sorted(self.refs[name])
            require(refs and self.nodes[name]["id"] == name, "uncited strike")
            proof[name] = refs
            nodes[name] = {
                f: v for f, v in self.nodes[name].items() if f != "strike_review"
            }
            for ref in refs:
                if ref.startswith("pdf:"):
                    require(
                        ref.split(":")[1] == self.nodes[k]["strike_source"],
                        "wrong book",
                    )
                    citations[ref] = ref
                else:
                    require(
                        self.units.get(ref) and ref in self.evidence,
                        "missing strike evidence",
                    )
                    citations[ref] = [
                        self.evidence[ref],
                        digest(self.units[ref].encode()),
                    ]
        stamp = digest(canonical([k, nodes, edges, proof, citations]))
        return stamp, dict(proof=proof, edges=roles)

    def compile(self, k, schema):
        stamp, proof = self.proof(k)
        root = self.nodes[k]
        require(stamp == root["strike_review"], "changed strike")
        (w,) = root["component_witnesses"]
        (owner,) = [
            e["object"] for e in proof["edges"] if e["predicate"] == "component_of"
        ]
        require(
            w["owner"] == owner
            and w["section"] == "Actions"
            and self.nodes[owner]["definition_witness"]["source"]
            == root["strike_source"],
            "owner",
        )
        roles = {}
        for e in proof["edges"]:
            if e["predicate"] == "component_of":
                continue
            role = e["strike_role"]
            require(
                e["predicate"] == "uses_concept" and role not in roles, "duplicate role"
            )
            roles[role] = e

        def rule(role):
            e = roles.pop(role)
            return self.nodes[e["object"]]

        def facts(role):
            return rule(role)["mechanics"]

        def claim(role):
            term = roles[role]["strike_term"]
            rule(role)
            return term

        require(
            facts("permission")["listed_actions_supplement_general"] is True, "grant"
        )
        cost = claim("payment")
        target = claim("target")
        require(
            canonical(target) == canonical({"count": 1, "selection": "observed"})
            and canonical(roles["pattern"]["strike_term"])
            == canonical({"when": "hit", "applications": 1})
            and facts("pattern")["hit_or_miss_outcomes"] == ["hit", "miss"],
            "target or trigger",
        )
        require(
            set(cost) == {"pool", "amount"}
            and isinstance(cost["pool"], str)
            and cost["pool"].strip(),
            "payment",
        )
        positive(cost["amount"])
        comparison = rule("compare")["comparison"]
        require(comparison == "gte", "comparison")
        natural = [facts("miss"), facts("critical")]
        crit = facts("critical_damage")
        require(
            crit["includes_other_attack_dice"] is True
            and positive(crit["modifier_applications"]) == 1,
            "critical",
        )
        multiplier = positive(crit["dice_rolls_each"])
        require(
            natural[0]["hits"] is False
            and natural[0]["critical"] is False
            and natural[1]["hits"] is True
            and natural[1]["critical"] is True
            and positive(natural[0]["natural_roll"])
            < positive(natural[1]["natural_roll"]),
            "natural outcomes",
        )
        require(
            facts("damage")["resolution_modes"] == ["fixed", "rolled"], "damage policy"
        )

        m = root["strike_fields"]
        require(
            set(m) == {"bonus", "distances", "damage"}
            and type(m["bonus"]) is int
            and abs(m["bonus"]) <= 10000,
            "profile",
        )
        limits = m["distances"]
        require(limits and set(limits) <= {"melee", "ranged"}, "delivery")
        for mode, values in limits.items():
            rule(mode)
            require(
                isinstance(values, list)
                and (
                    len(values) == 1
                    or mode == "ranged"
                    and len(values) == 2
                    and positive(values[1]) > positive(values[0])
                ),
                "modes",
            )
            positive(values[0])
            if len(values) == 2:
                require(
                    facts("long")
                    == {"beyond_long": "out_of_range", "beyond_normal": "Disadvantage"},
                    "range policy",
                )
        require(not roles, "additional strike semantics")
        profile = dict(
            owner=owner,
            bonus=m["bonus"],
            distances=limits,
            damage=hit_damage(m["damage"]),
            comparison=comparison,
            target=target,
        )
        offer = dict(profile=profile, cost=cost, natural=natural, multiplier=multiplier)
        program = dict(schema=schema, ports=dict(offer=offer), held=[])
        return dict(
            program=program,
            proof=[dict(**proof, review=stamp)],
            sha256=digest(canonical(program)),
        )


def extend(graph, units, schema, rows, holds):
    candidates = {
        k
        for k, n in graph.nodes.items()
        if "strike_fields" in n or "strike_review" in n
    }
    candidates.update(e["subject"] for e in graph.edges if "strike_role" in e)
    if not candidates:
        return
    reader = Reader(graph, units)
    for k in sorted(candidates):
        require(k not in rows, "conflicting program")
        try:
            rows[k] = reader.compile(k, schema)
        except (
            Review,
            KeyError,
            ValueError,
            TypeError,
            AttributeError,
            IndexError,
        ) as exc:
            holds[k] = {__name__: str(exc) or "incomplete strike"}
        else:
            holds[k] = {}
