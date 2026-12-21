"""Discover, review and seal a source-only candidate before separate qualification."""
import argparse
import json
import os
from pathlib import Path
import sys

from semantic_lifting.automatic_source import DISCOVER, LIFT, REVIEW, Index, digest, grounded, key
from semantic_lifting.effect_program import Cast, Program, Save, Target
from semantic_lifting.srd_program import require

ROOT = Path(__file__).resolve().parents[1]
PLAN = ROOT / "evals/semantic_lifting/srd_effects/automatic.json"
PINS = ("semantic_lifting/srd_program.py", "semantic_lifting/effect_program.py",
        "scripts/run_srd_effects.py")
FAMILY = "srd-auto-effects"


def probe():
    p = Program("a", "b", frozenset(), frozenset(), frozenset({"a"}), frozenset(),
                frozenset(), "failure", "resource")
    c = Cast(p, "x", {"x": Target()})
    c.apply(Save("initial", "x", "failure"))
    return int(not c.maintained)


def discover(index, seed, start, ask):
    selection = ask(DISCOVER, dict(entry=start, claims=index.packet(seed),
                                   inventory=sorted(index.sections)))["headings"]
    require(isinstance(selection, list) and all(isinstance(h, str) for h in selection), "Invalid headings")
    selection = list(dict.fromkeys(h for h in selection if key(h) != key(start)))
    require(0 < len(selection) <= 18, "Invalid selection")
    unmatched = [h for h in selection if h not in index.sections]
    selection = [h for h in selection if h not in unmatched]
    aliases = index.select([start, *selection])
    packet = dict(entry=start, claims=index.packet(aliases))
    first = ask(LIFT, packet)
    reviewed = ask(REVIEW, dict(packet, proposals=first))
    return dict(start=start, selected=selection, unmatched=unmatched, aliases=aliases, reviewed=reviewed)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("directory", type=Path)
    parser.add_argument("--plan", type=Path, default=PLAN)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--start", default="Sleep")
    parser.add_argument("--infer", action="store_true", help="Allow metered remote cache misses")
    parser.add_argument("--original", action="store_true", help="Replay original prompts from cache")
    parser.add_argument("--qualify", type=Path, help="Write cache-only qualification report")
    parser.add_argument("--compose", action="store_true")
    parser.add_argument("--revision", type=int, choices=range(1, 7), default=6)
    args = parser.parse_args()
    require(not args.compose or args.qualify, "composition is qualification only")
    require(not (args.qualify and args.infer), "offline qualification only")
    require(not (args.original and args.infer), "original is replay only")
    buddy = Path(os.environ["BUDDY_ROOT"]).resolve()
    sys.path[:0] = [os.environ["DUNGEON_RESEARCH_ROOT"], str(buddy), str(buddy/"src")]
    from Research.preflight import gate
    from scripts.sl4_pilot import CAP, DEEPSEEK_FLASH, Pilot, RATES, ROUTE, STAGES
    import evals.rules_pilot_runner as pilot

    for module in ("runner", "provider", "spend"):
        name = "rules_pilot_" + module
        require(Path(sys.modules["evals."+name].__file__).resolve() == buddy/"evals"/(name+".py"),
                "Wrong pilot import")
    blobs = {n: (Path(os.environ["AUTO3"])/n).read_bytes()
             for n in ("auto.json", "assembled.json", "passages.json")}
    frozen = dict(start=args.start, calls=len(STAGES), cap_nano=CAP, tariff=list(RATES),
                  model=DEEPSEEK_FLASH, route=ROUTE.endpoint)
    frozen.update({n: digest(b) for n, b in blobs.items()})
    frozen.update({n: gate.digest(ROOT/n) for n in PINS})
    frozen.update({f.name: gate.digest(f) for f in (buddy/"evals").glob("rules_pilot_*.py")
                   if f.stem.split("_")[-1] in {"runner", "provider", "spend"}})
    state = {}

    def construct():
        index = Index(blobs)
        seed = index.select([args.start])
        worker = Pilot(args.directory, os.environ["OPENROUTER_API_KEY"] if args.infer else None)
        state.update(index=index, seed=seed, worker=worker)
        return dict(bound_records=len(index.rows), heading_index=len(index.sections),
                    seed_claims=len(seed), reject_unbound=int(not grounded(
                        {"rejection": None, "binding": None}, [], {})),
                    pilot_route=int(isinstance(worker.runner, pilot.RulesPilotRunner)
                                    and ROUTE.endpoint == "deepinfra/fp8"),
                    pinned_files=len(PINS), actor_probe=probe())

    with gate.experiment(FAMILY, args.plan, os.environ["SRD_GRAPH"],
                         dict(source="automatic", resolver="sl3"), frozen,
                         check=args.check, construct=construct) as receipt:
        if args.check:
            return
        def ask(prompt, packet):
            from semantic_lifting.automatic_source import AUDIT, AUDITS
            if prompt.endswith(AUDIT):
                version = 1 if args.original else args.revision
                prompt = prompt.removesuffix(AUDIT) + "".join(AUDITS[:version-1])
            return state["worker"].ask(prompt, packet)

        candidate = discover(state["index"], state["seed"], args.start, ask)
        if args.qualify:
            from scripts.qualify_automatic import qualify
            data = (args.directory/"candidate.json").read_bytes()
            sealed = json.loads(data)
            sealed.pop("receipt")
            require(sealed == dict(candidate, frozen=frozen), "candidate drift")
            return qualify(state["index"], candidate, os.environ["SRD_GRAPH"],
                           args.qualify, receipt.stem, digest(data), args.compose)
        candidate.update(receipt=receipt.stem, frozen=frozen)
        with (args.directory/"candidate.json").open("x") as out:
            json.dump(candidate, out, sort_keys=True)


if __name__ == "__main__":
    main()
