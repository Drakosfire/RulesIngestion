"""Paired single-attempt SL5 pilot. Gold remains outside the extraction process."""
import argparse
import json
import os
import sys
from pathlib import Path

from scripts.discover_effects import discover, probe, ROOT
from semantic_lifting.automatic_source import Index, digest
from semantic_lifting.automatic_facts import Facts
from semantic_lifting.automatic_slice import lower
from semantic_lifting.srd_program import require
from semantic_lifting.transfer import paired_ask, RELATIONS, AUDIT

PLAN = ROOT/'evals/semantic_lifting/srd_effects/transfer.json'
LOCK = PLAN.with_name('transfer-lock.json')
CAP = 3_000_000_000
N = 24
BASE = ('semantic_lifting/automatic_source.py', 'semantic_lifting/automatic_facts.py',
        'semantic_lifting/automatic_slice.py', 'semantic_lifting/srd_program.py',
        'semantic_lifting/effect_program.py', 'scripts/discover_effects.py', 'scripts/sl4_pilot.py',
        'scripts/qualify_automatic.py', 'scripts/run_srd_effects.py')


def save(path, data):
    if path.exists():
        require(json.loads(path.read_bytes()) == data, 'sealed result drift')
        return
    with path.open('x') as out:
        json.dump(data, out, sort_keys=True, ensure_ascii=False)


def compile_control(candidate, index):
    facts = Facts(candidate, index)
    facts.derive_priority(set(index.select([candidate['start']]).values()))
    return lower(facts).compile()


def run_case(index, name, directory, pilot):
    directory.mkdir(exist_ok=True)
    common = {}
    results = {}
    for arm in ('A', 'B'):
        dest = directory/arm
        dest.mkdir(exist_ok=True)
        pilot.directory = dest
        stages = ('object', 'edge', 'mechanics') if arm == 'A' else ('edge', 'mechanics')
        pilot.next = iter(stages)
        pending = iter(stages)
        def call(prompt, packet):
            pilot.runner.arm = ('shared' if 'object' not in common else arm) + '-' + directory.name
            stage = next(pending)
            if not (dest/(stage+'.json')).exists():
                marker = dest/(stage+'.attempt')
                if marker.exists():
                    raise ValueError('previous attempt failed')
                marker.touch(exist_ok=False)
            return pilot.ask(prompt, packet)
        try:
            seed = index.select([name])
            candidate = discover(index, seed, name, paired_ask(arm, call, common))
            save(dest/'candidate.json', candidate)
            results[arm] = 'sealed'
        except (KeyError, ValueError, TypeError, AttributeError, IndexError) as error:
            results[arm] = type(error).__name__
            continue
        if arm == 'A':
            try:
                compile_control(candidate, index)
                results['profile'] = 'compiled'
            except (ValueError, KeyError, TypeError, AttributeError, IndexError) as error:
                results['profile'] = str(error)
    if 'packet' in common:
        save(directory/'packet.json', common['packet'])
    save(directory/'status.json', results)
    return results


def main():
    p = argparse.ArgumentParser()
    p.add_argument('directory', type=Path)
    p.add_argument('seeds', type=Path)
    p.add_argument('--plan', type=Path, default=PLAN)
    p.add_argument('--check', action='store_true')
    p.add_argument('--infer', action='store_true')
    args = p.parse_args()
    root = args.directory
    buddy = Path(os.environ['BUDDY_ROOT']).resolve()
    om = Path(os.environ['DUNGEON_RESEARCH_ROOT'])
    sys.path[:0] = [str(om), str(buddy), str(buddy/'src')]
    from Research.preflight import gate
    from scripts.sl4_pilot import Pilot, ROUTE, DEEPSEEK_FLASH, RATES, PilotSpend, PilotTariff, RulesPilotRunner
    prior = Path(os.environ['SL4'])
    lock = json.loads(LOCK.read_bytes())
    require(all(gate.digest(ROOT/k) == d for k,d in lock['files'].items()), 'implementation drift')
    blobs = {k:(Path(os.environ['AUTO3'])/k).read_bytes()
             for k in ('assembled.json','auto.json','passages.json')}
    seed_data = args.seeds.read_bytes()
    frozen = dict(seeds=digest(seed_data), reserve=gate.digest(args.seeds.with_name('reserve.json')),
                  calls=N*5, entries=N, cap_nano=CAP, tariff=list(RATES), model=DEEPSEEK_FLASH,
                  route=ROUTE.endpoint, protocol=gate.digest(om/'Research/preflight/sl5.md'))
    frozen.update({k:digest(v) for k,v in blobs.items()})
    frozen.update({k:gate.digest(ROOT/k) for k in BASE})
    for k in ('provider','runner','spend'):
        stem = 'rules_pilot_' + k
        path = Path(sys.modules['evals.'+stem].__file__).resolve()
        require(path == buddy/'evals'/(stem+'.py'), 'wrong adapter')
        frozen[path.name] = gate.digest(path)
    state = {}

    def construct():
        seeds = json.loads(seed_data)
        require(len(set(seeds)) == len(seeds) == N, 'seed inventory')
        index = Index(blobs)
        cached = Pilot(prior, None)
        candidate = discover(index, index.select(['Sleep']), 'Sleep', cached.ask)
        program, refs = compile_control(candidate, index)
        receipt = json.loads((prior/'composed.json').read_bytes())
        require(len(receipt['results']) == 14 and all(r['match'] and r['renamed']
                for r in receipt['results'].values()) and len(refs) == len(receipt['refs']), 'control')
        ledger = PilotSpend(root/'budget.sqlite', cap=CAP,
                            tariff=PilotTariff(DEEPSEEK_FLASH, ROUTE.context_tokens, *RATES))
        pilot = Pilot.__new__(Pilot)
        pilot.remote = args.infer
        pilot.runner = RulesPilotRunner(spend=ledger, arm='shared', receipt=root/'usage.jsonl',
                            api_key=os.environ['OPENROUTER_API_KEY'] if args.infer else 'offline')
        state.update(index=index, seeds=seeds, pilot=pilot)
        return dict(bound=len(index.rows), inventory=len(index.sections), seeds=len(seeds),
                    actor_probe=probe(), control=len(refs), route=int(pilot.runner.spend is ledger),
                    paired=int(AUDIT.startswith(RELATIONS)), sealed=len(lock['files']))

    with gate.experiment('srd-blind-transfer', args.plan, prior/'composed.json',
                         dict(lifting='paired', source='3B', resolver='sl3'), frozen,
                         construct=construct, check=args.check) as receipt:
        if args.check:
            return
        require(args.infer, 'explicit inference required')
        require(not (root/'sealed.json').exists(), 'already sealed')
        save(root/'start.json', dict(lock=gate.digest(LOCK)))
        for i,name in enumerate(state['seeds']):
            result = run_case(state['index'],name,root/f'{i:02}',state['pilot'])
            print(i,result['A'],result['B'],flush=True)
        save(root/'sealed.json', {str(f.relative_to(root)):gate.digest(f)
             for f in sorted(root.rglob('*.json'))})
        print(receipt.stem)


if __name__ == '__main__':
    main()
