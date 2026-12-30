"""Project standard actions and alternative costs from the same cited menu."""

from .common_program import SCHEMA, combine
from .reviewed import canonical, digest, require


def attach(g, spec):
    """Add role edges. Labels and program identities never select handlers."""
    menu = spec["menu"]
    choices = g.links(menu, "uses_concept")
    require(choices == set(spec["rules"]) | {"action", spec["clock"]}, "menu mismatch")
    require(not set(spec["incidental"]) & choices, "duplicate choice")
    require("ordinary" not in g.nodes[menu], "already projected")
    g.nodes[menu]["ordinary"] = dict(
        clock=spec["clock"],
        checks=spec["checks"],
        forms=sorted(
            kind
            for group in ("rules", "incidental")
            for forms in spec[group].values()
            for kind in forms
        ),
    )
    seen = set()
    for group in ("rules", "incidental"):
        for root, forms in spec[group].items():
            require(forms and root in g.nodes, "missing action")
            for kind, links in forms.items():
                require(
                    kind not in seen and links and len(set(links)) == len(links),
                    "ambiguous form",
                )
                seen.add(kind)
                g.edges.append(
                    dict(
                        subject=menu,
                        predicate="uses_concept",
                        role="form",
                        object=root,
                        form=kind,
                        terms=spec["qualifiers"].get(kind, {}),
                        cost=spec["costs"].get(kind, "ordinary"),
                        providers=sorted(links),
                    )
                )
                for provider in links:
                    require(provider in g.nodes, "unknown provider")
                    g.edges.append(
                        dict(
                            subject=root,
                            predicate="uses_concept",
                            role="provider." + kind,
                            object=provider,
                        )
                    )
    require(set(spec["qualifiers"]) | set(spec["costs"]) <= seen, "orphan qualifier")


def form_providers(g, root):
    """Partition only fully declared menu links from a root's own terms."""
    expected = {}
    actual = {}
    for e in g.edges:
        role = e.get("role", "")
        if e["object"] == root and role == "form":
            spec = g.nodes[e["subject"]].get("ordinary", {})
            kind = e.get("form")
            keys = e.get("providers")
            require(
                e["predicate"] == "uses_concept"
                and kind in spec.get("forms", [])
                and isinstance(kind, str)
                and kind
                and kind not in expected
                and isinstance(keys, list)
                and keys
                and keys == sorted(set(keys))
                and all(key in g.nodes for key in keys),
                "invalid menu declaration",
            )
            expected[kind] = keys
        elif (
            e["subject"] == root
            and isinstance(role, str)
            and role.startswith("provider.")
        ):
            require(
                e["predicate"] == "uses_concept"
                and set(e) == {"subject", "object", "predicate", "role"},
                "invalid menu provider",
            )
            actual.setdefault(role.removeprefix("provider."), []).append(e["object"])
    require({k: sorted(v) for k, v in actual.items()} == expected, "lost provider")
    return {"provider." + kind for kind in expected}


def compile_actions(g, menu, policy, grants, sources):
    proof = {}

    def cited(k):
        refs = sorted(g.links(k, "supported_by"))
        require(
            k in g.nodes
            and refs
            and all(r in g.evidence or r.startswith("pdf:") for r in refs),
            "missing evidence for " + k,
        )
        proof[k] = [refs, g.nodes[k]]
        return g.nodes[k]

    spec = cited(menu)["ordinary"]
    require("action" in g.links(spec["clock"], "uses_concept"), "missing turn")
    cited(spec["clock"])
    checks = {k: cited(k) for k in spec["checks"]}
    require(
        checks["d20_compare"]["success_operator"] == "gte"
        and checks["glossary_advantage_cancellation"]["mechanics"]["opposed_mode"]
        == "normal",
        "unsupported check",
    )
    roots = {
        e["object"]
        for e in g.edges
        if e["subject"] == menu
        and e["predicate"] == "uses_concept"
        and e.get("role") == "listed_action"
    } - {"action", spec["clock"]}
    forms = {}
    checked = set()
    operations = policy["ports"]["economy"]["operations"]
    for edge in g.edges:
        if edge["subject"] != menu or edge.get("role") != "form":
            continue
        kind = edge["form"]
        root = edge["object"]
        if root not in checked:
            form_providers(g, root)
            checked.add(root)
        owner = cited(root)
        require(kind not in forms, "duplicate projection")
        links = g.links(root, "uses_concept", "provider." + kind)
        require(sorted(links) == edge["providers"] and links, "lost provider")
        providers = {k: cited(k) for k in sorted(links)}
        title = owner.get("label")
        if kind == "cast":
            require("glossary_magic_action" in g.links(root, "uses_concept"), "magic")
            title = "Magic"
        require(root not in roots or title, "no action label")
        cost = edge["cost"]
        require(
            cost in operations
            or cost == "ordinary"
            or (root not in roots and cost is None),
            "unsupported price",
        )
        terms = combine(owner.get("mechanics", {}), edge["terms"])
        for key, n in providers.items():
            m = n.get("mechanics", {})
            if "natural_roll" in m:
                m = {"natural": {str(m["natural_roll"]): m}}
            terms = combine(terms, m)
        if kind == "discover":
            terms["skills"] = [
                row[0] for row in providers["glossary_search_table"]["rows"]
            ]
        if kind == "recall":
            terms["skills"] = sorted(
                k.removeprefix("skill_").title()
                for k in g.links("glossary_study_areas", "uses_concept")
                if k.startswith("skill_") and cited(k)
            )
        if kind == "request":
            terms["skills"] = [
                row[0] for row in providers["glossary_influence_checks_table"]["rows"]
            ]
        forms[kind] = dict(
            root=root, label=title or kind.title(), operation=cost, terms=terms
        )
    require(sorted(forms) == spec["forms"], "missing alternative")
    require(roots and roots <= {f["root"] for f in forms.values()}, "unbound action")
    require(grants and grants.keys() == sources.keys(), "unverified grant")
    alternatives = {}
    for key, grant in grants.items():
        entry = sources[key]
        p = grant["program"]
        require(
            entry["digest"] == grant["digest"] == digest(canonical(p))
            and not p["held"],
            "grant digest",
        )
        active = p["ports"]["activate"]
        require(
            active["budget"] == "bonus"
            and active["effects"][0] == dict(kind="nonprovoking", until="turn_end"),
            "wrong grant",
        )
        base = forms["ward"]["root"]
        require(
            forms["ward"]["terms"].get("movement_provokes_for_rest_of_turn") is False
            and forms["ward"]["terms"].get("disengage_window") == "rest_of_turn",
            "movement conflict",
        )
        targets = {base}
        if "action" in entry:
            native, sep, action = key.rpartition(".")
            require(
                sep
                and action == entry["action"] == base
                and not active.get("payment")
                and len(active["effects"]) == 1,
                "grant action mismatch",
            )
            data = cited(native)["mechanics"]
            require(
                data.get("action") == "Bonus Action" and "trigger" not in data,
                "wrong activation",
            )
            if "choices" in data:
                require(
                    set(data)
                    == {"action", "choices", "max_choices", "requires_own_turn"}
                    and type(data["max_choices"]) is int
                    and data["max_choices"] == 1
                    and data["requires_own_turn"] is True,
                    "incomplete choice",
                )
                targets = g.links(native, "uses_concept") & roots
                require(
                    base in targets
                    and len(targets) == len(data["choices"])
                    and sorted(cited(k)["label"] for k in targets)
                    == sorted(data["choices"]),
                    "lost option",
                )
            else:
                require(
                    data
                    == dict(
                        action="Bonus Action",
                        grants=[cited(base)["label"]],
                        point_cost=0,
                    )
                    and base in g.links(native, "uses_concept"),
                    "incomplete conjunction",
                )
        else:
            require(
                active.get("payment")
                and len(active["effects"]) == 2
                and active["effects"][1]
                == dict(kind="armor", until="next_start", value="paid_die"),
                "missing independent grant",
            )
        alternatives[key] = sorted(targets)
    port = dict(roots=sorted(roots), forms=forms, alternatives=alternatives)
    return dict(
        schema=SCHEMA,
        held=[],
        ports=dict(standard=port),
        proof=digest(canonical([proof, port, policy["proof"], sources])),
    )
