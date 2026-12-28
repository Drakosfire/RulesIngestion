"""Compile an observer independently of cast delivery from admitted Gold."""
from pathlib import Path
from argparse import ArgumentParser
from semantic_lifting.gold_space import read_gold
from semantic_lifting.reviewed import canonical, require, digest, Review

GOLD = "fab956d3ce17ed9890080eed09e57c6f37790e9d981878c092abd7f62031ebc5"


def rule(graph, key, concepts):
    support = graph.links(key, "supported_by")
    require(support and support <= graph.evidence.keys(), "missing support")
    require(concepts <= graph.links(key, "uses_concept"), "missing relationship")
    return graph.nodes[key]["mechanics"], sorted(support)


def observer(graph):
    obscures, first = rule(graph, "light_obscures", {"dim_light", "lightly_obscured"})
    check, second = rule(graph, "light_obscured_perception", {
        "lightly_obscured", "wisdom", "skill_perception", "disadvantage"
    })
    dark, third = rule(graph, "glossary_darkvision", {"darkness"})
    require(obscures == {"illumination": "Dim Light", "obscurement": "Lightly Obscured"}
            and check == {"check": "Wisdom (Perception)", "relies_on": "sight",
                          "penalty": "Disadvantage", "obscurement": obscures["obscurement"]},
            "unsupported check")
    require(dark["requires_within_range"] is True
            and dark["light_perception"] == {"Darkness": "Dim Light", "Dim Light": "Bright Light"}
            and dark["darkness_colors"] == "shades_of_gray", "unsupported sense")
    roles = {}
    for role in ("inner_brightness", "outer_brightness", "observer_sense"):
        matches = {e["object"] for e in graph.edges
                   if e["predicate"] == "uses_concept" and e.get("role") == role}
        require(len(matches) == 1, "ambiguous light role")
        roles[role] = matches.pop()
    require(roles == dict(inner_brightness="bright_light", outer_brightness="dim_light",
                          observer_sense="glossary_darkvision"), "roles")
    return dict(schema="point_light_v1", gold=GOLD, roles=roles, darkvision=dark,
                obscures=obscures, perception=check, support=[first, second, third])


def bands(graph, key):
    """Transfer control for a hooded radial emitter. No item name enters execution."""
    m, _ = rule(graph, key, {"bright_light", "dim_light"})
    require(m["shape"] == "radius" and m["change_hood_action"] == "Bonus Action", "shape")
    return [(m["bright_feet"], m["additional_dim_feet"]), (0, m["lowered_dim_feet"])]


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("gold", type=Path)
    cli.add_argument("output", type=Path)
    args = cli.parse_args()
    graph, _ = read_gold(args.gold.read_bytes(), GOLD)
    raw = canonical(observer(graph))
    require(bands(graph, "gear_hooded_lantern_light") == [(30, 30), (0, 5)], "transfer")
    for subject, pred in [("light_obscures", "uses_concept"),
                          ("light_obscured_perception", "supported_by"),
                          ("glossary_darkvision", "uses_concept")]:
        from dataclasses import replace
        broken = replace(graph, edges=[e for e in graph.edges
                                      if (e["subject"], e["predicate"]) != (subject, pred)])
        try:
            observer(broken)
        except Review:
            continue
        raise AssertionError(subject)
    args.output.write_bytes(raw)
    print(digest(raw), "open 30+30, lowered 5, three broken joins refused")


if __name__ == "__main__":
    main()
