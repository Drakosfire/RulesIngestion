"""Compile per-source growth from witnessed initial, recurring and variable increments."""

import re
from semantic_lifting.reviewed import canonical, digest, require


def basis_values(g, roles, cite, attribute):
    require(
        set(roles)
        == {
            "initial",
            "fixed",
            "gain",
            "pool",
            "start",
            "first_die",
            "modifier",
            "change",
        }
        and len(set(roles.values())) == len(roles),
        "growth roles",
    )
    records = {r: cite(n) for r, n in roles.items()}
    begin = records["initial"]["mechanics"]
    gain = records["gain"]["mechanics"]
    require(
        begin.get("adds") == attribute + "_modifier"
        and begin.get("base_by_class") is True
        and begin.get("feature_bonuses_separate") is True
        and g.links(roles["initial"], "uses_concept", "level_context")
        == {roles["first_die"]}
        and g.links(roles["modifier"], "uses_concept", "output")
        == g.links(roles["initial"], "uses_concept", begin["adds"])
        and len(g.links(roles["modifier"], "uses_concept", "output")) == 1,
        "starting policy",
    )
    require(
        gain.get("fixed_table") == roles["fixed"]
        and {roles["initial"], roles["fixed"]}
        <= g.links(roles["gain"], "uses_concept", "context")
        and roles["start"]
        in g.links(roles["gain"], "uses_concept", "multiclass_context")
        and type(gain.get("rolled_minimum_hp")) is int
        and gain["rolled_minimum_hp"] == 1
        and gain.get("fixed_minimum_hp") == "unresolved_if_below_one"
        and type(gain.get("hit_dice_gained")) is int
        and gain["hit_dice_gained"] == 1
        and canonical(records["start"]["mechanics"])
        == canonical(
            dict(
                initial_character_level=1,
                later_levels_use_new_class_post_first_level_rule=True,
            )
        )
        and records["pool"]["mechanics"] == {"pool_by": "die_type"}
        and records["change"]["mechanics"].get(attribute + "_increase_hp_basis")
        == "attained_character_level",
        "growth policy",
    )
    initial = {}
    fixed = {}
    for row in records["initial"]["rows"]:
        require(
            type(row["base"]) is int and row["base"] > 0 and row["classes"],
            "starting amount",
        )
        for title in row["classes"]:
            require(title and title not in initial, "starting owner")
            initial[title] = row["base"]
    for owners, text in records["fixed"]["rows"]:
        amount = re.fullmatch(r"([1-9][0-9]*) \+ Con\. modifier", text)
        require(amount, "fixed increment")
        for name in re.split(r", (?:or )?| or ", owners):
            require(name and name not in fixed, "fixed owner")
            fixed[name] = int(amount[1])
    require(initial.keys() == fixed.keys(), "growth domain")
    modifiers = []
    for b in records["modifier"]["rows"]:
        require(
            all(type(b[k]) is int for k in ("min", "max", "modifier"))
            and b["min"] == len(modifiers) + 1
            and b["min"] <= b["max"] <= 30,
            "score domain",
        )
        modifiers.extend([b["modifier"]] * (b["max"] - b["min"] + 1))
    require(len(modifiers) == 30, "incomplete scores")
    config = dict(
        attribute=attribute,
        modifiers=modifiers,
        minimum=gain["rolled_minimum_hp"],
        fixed_below="hold",
        pool="faces",
        initial="once",
        units=gain["hit_dice_gained"],
    )
    return (initial, fixed, config), digest(canonical([roles, records, config]))


def source_values(cite, key, core, source, heading, basis):
    start, fixed, _ = basis
    name = cite(key)["definition_witness"]["title"]
    trait = cite(core)
    grant = cite(source)
    options = [value for title, value in trait["rows"] if title == heading]
    require(len(options) == 1, "die row")
    text = options[0]
    require(
        name in start
        and heading == "Hit Point Die"
        and text == f"D{start[name]} per {name} level",
        "class die",
    )
    detail = grant["mechanics"]
    stated = detail.get("hit_point_die")
    groups = [detail[k] for k in ("trait_grants", "core_traits") if k in detail]
    require(
        (stated is not None or groups)
        and ("hit_point_die" not in detail or stated == f"D{start[name]}")
        and all(isinstance(group, list) and heading in group for group in groups)
        and detail.get("trait_source", core) == core,
        "later die",
    )
    data = dict(faces=start[name], initial=start[name], fixed=fixed[name])
    return data, digest(
        canonical([key, name, core, trait, source, grant, heading, data])
    )


def growth(g, root, tracks, cite):
    links = [e for e in g.edges if e["predicate"] in ("growth_basis", "growth_terms")]
    spec = g.nodes[root]["rank_policy"]
    if "growth" not in spec:
        require(not links, "undeclared growth")
        return None
    policy = [e for e in links if e["predicate"] == "growth_basis"]
    roles = {e["role"]: e["object"] for e in policy}
    require(
        spec["growth"] is True
        and policy
        and len(roles) == len(policy)
        and all(
            e["subject"] == root
            and set(e)
            == {"subject", "predicate", "object", "role", "witness", "attribute"}
            for e in policy
        ),
        "growth basis",
    )
    field = policy[0]["attribute"]
    basis, signature = basis_values(g, roles, cite, field)
    require(
        all(e["witness"] == signature and e["attribute"] == field for e in policy),
        "basis drift",
    )
    sources = {}
    names = set()
    for e in links:
        if e["predicate"] != "growth_terms":
            continue
        key, core, source = e["subject"], e["object"], e["source"]
        require(
            set(e)
            == {
                "subject",
                "object",
                "predicate",
                "heading",
                "source",
                "initial",
                "fixed",
                "faces",
                "witness",
            }
            and key in tracks
            and key not in sources
            and g.links(key, "entry_traits") == {core}
            and g.links(key, "entry_source") == {source},
            "growth owner",
        )
        data, proof = source_values(cite, key, core, source, e["heading"], basis)
        require(
            e["witness"] == proof
            and canonical({k: e[k] for k in data}) == canonical(data),
            "growth drift",
        )
        sources[key] = data
        names.add(cite(key)["definition_witness"]["title"])
    require(
        sources.keys() == tracks.keys() and len(names) == len(sources), "missing growth"
    )
    if tracks.keys() == g.links(root, "rank_track"):
        require(names == basis[0].keys(), "extra class row")
    return dict(basis[2], sources=sources)
