"""Repeat two measured stops, then change one redundant field at a time."""

import sys
from pathlib import Path
from . import study
from .graph import CONTROL, HERE, bind
from semantic_lifting.gold_space import read_gold, project_gold
from semantic_lifting.reviewed import canonical, digest, require

gate = study.gate
FAMILY = "h4-held260-aliases"
METRICS = ["roots", "paired", "opaque", "records", "cases", "mutations"]


def pins():
    pins = study.pins()
    require(pins == gate.load(HERE / "plan.json")["freeze"], "original pins")
    return dict(pins, alias_runner=gate.digest(HERE / "aliases.py"))


def settings(frozen):
    return dict(graph=frozen["alias_runner"])


def run(evidence, out):
    prior = gate.load(evidence)
    src = gate.load(study.BASE.with_suffix(".gold"))["graph"]["sources"]
    ref = gate.load(study.BASE.with_suffix(".compiled"))
    held = set(prior["screen"])
    data = gate.load(HERE / "bindings.json")
    results = {}
    for arm, key in [("single", CONTROL), ("subscriptions", "spell_cloudkill")]:
        graph, units = read_gold(
            study.BASE.with_suffix(".gold").read_bytes(), gate.load(study.BASE)["graph"]
        )
        if arm == "single":
            for suffix, (role, fields) in data[key].items():
                node = graph.nodes[key + "_" + suffix]
                if role == "boundary":
                    node["mechanics"].update(fields)
                node["semantics"] = dict(
                    recipient="area", area_fields=sorted(node["mechanics"])
                )
            delta = [key, data[key], "single exposure"]
        else:
            delta = bind(graph, data)
        prev = prior["arms"][arm]
        overlays = [*src["overlays"], digest(canonical(delta))]
        raw = project_gold(graph, units, release=src["release"], overlays=overlays)
        g, u = read_gold(raw, prev["graph"])
        if arm == "single":
            # Only damage grows. Retain its original level under the damage spelling.
            n = g.nodes[key + "_damage"]
            m = n["mechanics"]
            require(
                m["base_slot"] == g.nodes[key]["level"] == 5
                and "base_slot_level" not in m,
                "damage basis",
            )
            m["base_slot_level"] = m.pop("base_slot")
            n["semantics"]["area_fields"] = sorted(m)
            change = "damage slot alias"
        else:
            # Header and mechanics repeat the same range. Keep the supported header.
            n = g.nodes[key]
            require(
                n["range"] == "120 feet" and n["mechanics"] == dict(range_feet=120),
                "duplicate range",
            )
            del n["mechanics"]
            change = "header only range"
        raw = project_gold(
            g,
            u,
            release=src["release"],
            overlays=overlays + [digest(canonical([key, change]))],
        )
        revised, txt = read_gold(raw, digest(raw))
        require(txt == units and revised.evidence == graph.evidence, "evidence")
        stops, compiled = study.compile_pair(revised, txt, ref, held, set(data))
        require(
            {k for k in held if prev["stops"][k] != stops[k]} <= {key}, "unrelated stop"
        )
        require(study.replay(revised, txt, compiled, held) == prior["prior"], "prior")
        results[key] = dict(
            change=change,
            before=prev["stops"][key],
            after=stops[key],
            graph=digest(raw),
        )
    study.walls.write(out, canonical(results))
    print(results)
    return dict(
        roots=len(ref["stops"]),
        paired=len(results),
        opaque=2 * 339,
        records=len(ref["rows"]),
        **prior["prior"],
    )


def main():
    frozen = pins()
    evidence = Path(sys.argv[1])

    def construct():
        observed = run(evidence, Path(sys.argv[2]))
        require(frozen == pins(), "drift")
        return observed

    with gate.experiment(
        FAMILY,
        HERE / "aliases.json",
        evidence,
        settings(frozen),
        frozen,
        check=len(sys.argv) == 2,
        construct=construct,
    ) as receipt:
        if receipt:
            print(receipt.stem, gate.digest(sys.argv[2]))


if __name__ == "__main__":
    main()
