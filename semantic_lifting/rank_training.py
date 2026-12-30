"""Source-qualified training. Resolve thresholds independently of starting order."""

from .reviewed import canonical, digest, require
from .srd_program import one


def initial_axes(table, heading, labels):
    matches = [r for r in table["rows"] if r and r[0] == heading]
    require(
        len(matches) == 1 and len(matches[0]) == 2 and isinstance(matches[0][1], str),
        "save row",
    )
    return resolve(matches[0][1].split(" and "), labels)


def resolve(values, labels):
    require(
        type(values) is list
        and values
        and all(type(x) is str and x in labels for x in values)
        and len(values) == len(set(values)),
        "unresolved training",
    )
    return sorted(labels[x] for x in values)


def gains(g, tracks, labels):
    found = {}
    for key, node in g.nodes.items():
        m = node.get("mechanics", {})
        if not isinstance(m, dict):
            continue
        names = {"save_proficiencies", "all_save_proficiencies"} & m.keys()
        if not names:
            continue
        field = one(names, "ambiguous training")
        # A separate optional reroll never gates the passive proficiency.
        # Reject unmodeled conditions rather than treating them as always on.
        require(
            set(m) == {field}
            or (
                set(m) == {field, "must_use_new_roll", "point_cost", "reroll_trigger"}
                and m["reroll_trigger"] == "failed_saving_throw"
                and m["must_use_new_roll"] is True
                and type(m["point_cost"]) is int
                and m["point_cost"] > 0
            ),
            "unsupported training condition",
        )
        owners = [
            e
            for e in g.edges
            if e["predicate"] == "feature_evidence_for" and e["subject"] == key
        ]
        require(len(owners) == 1, "training ownership")
        e = owners[0]
        k = e["object"]
        if k not in tracks:
            require(
                any(
                    x["predicate"] == "rank_track" and x["object"] == k for x in g.edges
                ),
                "unknown training owner",
            )
            continue
        n = e["rank"]
        require(
            type(n) is int
            and 1 <= n <= len(tracks[k]["rows"])
            and type(node["class_level"]) is int
            and node["class_level"] == n,
            "training rank",
        )
        if field == "all_save_proficiencies":
            require(m[field] is True, "invalid scope")
            axes = sorted(labels.values())
        else:
            axes = resolve(m[field], labels)
        found[key] = dict(owner=k, rank=n, axes=axes, anchor=e["anchor"])
    return found


def facts(g, root, tracks, spec, cite):
    roles = spec["basis"]
    heading = spec["heading"]
    require(
        set(roles)
        == {
            "axis",
            "modifier",
            "proficiency",
            "unique",
            "match",
            "initial",
            "later",
            "total",
        }
        and len(set(roles.values())) == len(roles)
        and heading == "Saving Throw Proficiencies",
        "training roles",
    )
    rules = {k: cite(v) for k, v in roles.items()}

    def link(k, role):
        return one(g.links(roles[k], "uses_concept", role), "training reference")

    cap = rules["unique"]["mechanics"]["max_additions"]
    require(
        type(cap) is int
        and cap == 1
        and roles["proficiency"] in g.links(roles["unique"], "uses_concept", "related")
        and link("axis", "context") == link("proficiency", "context")
        and link("axis", "related") == link("modifier", "output")
        and link("total", "context")
        == link("proficiency", "related")
        == link("unique", "context")
        and rules["match"]["mechanics"]["requires_proficiency_in_save_ability"] is True
        and rules["total"]["mechanics"]["level_basis"] == "total_character_level"
        and g.links(root, "growth_basis", "modifier") == {roles["modifier"]},
        "training basis",
    )
    labels = {}
    for key, n in sorted(g.nodes.items()):
        if "ability_label" in n:
            label = cite(key)["ability_label"]
            require(label and label not in labels, "axis collision")
            labels[label] = key
    require(len(labels) == 6, "incomplete training axes")

    def edge(k, p, v, **payload):
        return dict(subject=k, predicate="training_" + p, object=v, **payload)

    proof = digest(canonical([roles, rules, labels, heading]))
    for role, key in roles.items():
        yield edge(root, "basis", key, role=role, witness=proof)
    for label, key in labels.items():
        yield edge(root, "axis", key, label=label)
    for k in sorted(tracks):
        core = one(g.links(k, "entry_traits"), "initial traits")
        entry = one(g.links(k, "entry_source"), "later entry")
        table = cite(core)
        later = cite(entry)
        axes = initial_axes(table, heading, labels)
        detail = later["mechanics"]
        require(
            detail
            and not any("save" in f or "saving" in f for f in detail)
            and heading not in detail.get("core_traits", [])
            and heading not in detail.get("trait_grants", []),
            "unreviewed joining grant",
        )
        yield edge(
            k,
            "initial",
            core,
            axes=axes,
            entry=entry,
            witness=digest(canonical([table, later])),
        )
    for key, data in gains(g, tracks, labels).items():
        yield edge(
            data["owner"],
            "gain",
            key,
            rank=data["rank"],
            anchor=data["anchor"],
            axes=data["axes"],
            witness=digest(canonical(cite(key))),
        )


def training(g, root, tracks, cite):
    edges = [e for e in g.edges if e["predicate"].startswith("training_")]
    policy = g.nodes[root]["rank_policy"]
    if "training" not in policy:
        require(not edges, "undeclared training")
        return None
    spec = policy["training"]
    require(
        type(spec) is dict
        and set(spec) == {"basis", "heading"}
        and policy.get("growth") is True
        and policy.get("branches") is True,
        "training dependencies",
    )
    require(
        sorted(map(canonical, edges))
        == sorted(map(canonical, facts(g, root, tracks, spec, cite))),
        "training evidence drift",
    )
    initial = {}
    grants = {}
    axes = []
    for e in edges:
        p = e["predicate"]
        if p == "training_initial":
            initial[e["subject"]] = dict(source=e["object"], axes=e["axes"])
        if p == "training_axis":
            axes.append(e["object"])
        if p == "training_gain":
            grants[e["object"]] = dict(
                owner=e["subject"], rank=e["rank"], axes=e["axes"]
            )
    return dict(
        axes=sorted(axes),
        initial=initial,
        grants=grants,
        limit=cite(spec["basis"]["unique"])["mechanics"]["max_additions"],
    )
