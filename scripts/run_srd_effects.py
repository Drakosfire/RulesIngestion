"""Run the admitted SRD development replay without importing code from the ZIP."""
import argparse
from dataclasses import replace
from hashlib import sha256
from io import BytesIO
import json
import os
from pathlib import Path
import sys
from time import perf_counter
from zipfile import ZipFile

from semantic_lifting.composition import Review
from semantic_lifting.effect_program import Cast, Save, Stop, Target
from semantic_lifting.srd_program import Slice, require

PLAN = Path(__file__).resolve().parents[1] / "evals/semantic_lifting/srd_effects/plan.json"
MEMBERS = dict(cases="sleep-effects-replay-cases.json", graph="srd-sleep-gold.json",
               control="sleep_effects.py")
DEPENDENCIES = ("srd-glossary-page179-gold.json", "srd-glossary-page191-gold.json",
                "srd-priority-gold.json", "srd-saves-gold.json")


def load_slice(archive):
    manifest = json.loads(archive.read("release-manifest.json"))

    def verified(path):
        data = archive.read(path)
        require(sha256(data).hexdigest() == manifest["sha256"][path], "manifest mismatch")
        return json.loads(data)

    joined = verified("source/ingestion/" + manifest["replay_revision"] + "/joins/joined.evidence_units.json")
    units = {u["unit_id"]: u for u in joined["units"]}
    graph = Slice({}, [], {})
    for name in (MEMBERS["graph"], *DEPENDENCIES):
        part = verified("rules_graph/" + name)
        require(part["source"]["sha256"] == manifest["pdf_sha256"], "edition mismatch")
        for node in part["nodes"]:
            require(graph.nodes.setdefault(node["id"], node) == node, "conflicting node")
        graph.edges.extend(part["edges"])
        for ref in part["evidence"].values():
            # PDF-only claims cannot supply this profile. compile() checks every consumed reference.
            if ref["id"].startswith("pdf:"):
                continue
            unit = units[ref["id"]]
            require(all(unit[k] == ref[k] for k in ("content_hash", "page_fingerprint")), "citation drift")
            graph.evidence[ref["id"]] = ref["pdf_page"]
    return graph


def anonymize(program):
    identities = sorted({program.first, program.repeat, program.maintenance, *program.breaks,
                         *program.persists, *(v for pair in program.entails for v in pair)})
    names = {k: f"concept-{i}" for i, k in enumerate(identities)}
    rename = lambda values: frozenset(names[k] for k in values)
    return replace(program, first=names[program.first], repeat=names[program.repeat],
                   maintenance=names[program.maintenance], persists=rename(program.persists),
                   breaks=rename(program.breaks),
                   entails=frozenset((names[a], names[b]) for a, b in program.entails)), names


def construct(archive, worker):
    graph = load_slice(archive)
    program, refs = graph.compile()
    anonymous, aliases = anonymize(program)
    worker.update(program=program, refs=refs, anonymous=anonymous, aliases=aliases,
                  pages={r: sorted({graph.evidence[i] for i in ids}) for r, ids in refs.items()})
    broken = replace(graph, edges=[e for e in graph.edges if e.get("role") != "termination_condition"])
    try:
        broken.compile()
    except Review:
        rejected = 1
    else:
        rejected = 0
    cast = Cast(program, "x", {"x": Target(), "y": Target()})
    cast.apply(Save("initial", "y", "failure"))
    cast.apply(Save("repeat", "y", "failure"))
    before = cast.maintained
    cast.apply(Save("initial", "x", "failure"))
    return dict(verified_units=len(set.union(*refs.values())), cited_rules=len(refs),
                rejected_missing_link=rejected, termination=int(before and not cast.maintained),
                retained_grant=len(cast.targets["y"].external))


def replay(program, aliases, caster, actors, events):
    """Translate fixture vocabulary only. No case IDs or expected states are inputs."""
    def concept(name):
        return aliases.get(name, name)

    targets = {k: Target(external=frozenset(concept(name) for name, flag in
               (("prone", "prone"), ("unconscious", "external_unconscious")) if facts.get(flag)))
               for k, facts in actors.items()}
    cast = Cast(program, caster, targets)
    causes = {"legal_wake": "actor_within_5_ft_spends_action_to_wake_target",
              "damage_target": "target_takes_damage", "end_concentration": concept("concentration")}
    for event in events:
        kind = event["kind"]
        if kind in causes:
            cast.apply(Stop(causes[kind], event.get("target")))
        else:
            cast.apply(Save(kind, event["target"], event.get("result"),
                            event.get("automatic_success", False), event.get("choose_failure", False)))
    phases = {"unspecified": "repeat_success_lifecycle_unspecified", "sustained": "unconscious"}
    result = {}
    for actor, state in cast.targets.items():
        active = state.conditions(program)
        flags = {name: concept(name) in active for name in ("prone", "unconscious", "incapacitated")}
        result[actor] = dict(phase=phases.get(state.phase, state.phase), **flags)
    return dict(concentration=cast.maintained, actors=result), cast.trace


def score(worker, cases):
    require(len({c["id"] for c in cases}) == len(cases) == 14, "case inventory")
    results = {}
    for case in cases:
        facts = [case[k] for k in ("caster", "actors", "events")]
        actual, trace = replay(worker["program"], {}, *facts)
        renamed, _ = replay(worker["anonymous"], worker["aliases"], *facts)
        results[case["id"]] = dict(match=actual == case["expected"], renamed=renamed == actual,
                                   actual=actual, trace=trace)
    return results


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("archive", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--plan", type=Path, default=PLAN)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    sys.path.insert(0, os.environ["DUNGEON_RESEARCH_ROOT"])
    from Research.preflight import gate

    raw = args.archive.read_bytes()
    family = "srd-effect-replay"
    require(sha256(raw).hexdigest() == gate.load(gate.ROOT / "catalog.json")[family]["evidence_sha256"],
            "wrong SRD archive")
    worker = {}
    with ZipFile(BytesIO(raw)) as archive:
        frozen = {k: sha256(archive.read("rules_graph/" + name)).hexdigest() for k, name in MEMBERS.items()}
        actual = dict(source="reviewed-candidate", resolver="role-interpreter")
        start = perf_counter()
        with gate.experiment(family, args.plan, args.archive, actual, frozen, check=args.check,
                             construct=lambda: construct(archive, worker)) as receipt:
            if args.check:
                return
            cases = json.loads(archive.read("rules_graph/" + MEMBERS["cases"]))["cases"]
            results = score(worker, cases)
            report = dict(run=receipt.stem, seconds=perf_counter()-start, results=results,
                          refs={k: sorted(v) for k, v in worker["refs"].items()}, pages=worker["pages"])
            with args.output.open("x") as out:
                json.dump(report, out, indent=2, sort_keys=True)
            require(all(r["match"] and r["renamed"] for r in results.values()), "snapshot mismatch")


if __name__ == "__main__":
    main()
