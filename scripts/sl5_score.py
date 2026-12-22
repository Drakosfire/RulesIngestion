"""Offline review export and aggregation. Only open the key after verifying the seal."""
import json
import os
import sys
import sqlite3
from collections import Counter, defaultdict
from pathlib import Path
from tempfile import TemporaryDirectory

from scripts.sl5_transfer import (LOCK, PLAN, ROOT, BASE, N, CAP, Index, compile_control,
                                  discover, probe, run_case, save, require, digest)
from semantic_lifting.transfer import counts, AUDIT, RELATIONS


def read(path):
    return json.loads(path.read_bytes())


def card(candidate, packet, required):
    output = candidate.get('reviewed', {})
    facts = output.get('facts')
    broken = not isinstance(facts, list)
    rows = []
    seen = set()
    for fact in facts if not broken else []:
        identity = json.dumps(fact, sort_keys=True)
        if identity in seen:
            continue
        seen.add(identity)
        refs = fact.get('refs') if isinstance(fact, dict) else None
        if not isinstance(refs, list) or not refs:
            refs = [None]
            broken = True
        valid = sum(isinstance(r, str) and r in packet for r in refs)
        rows.append(dict(assertion=fact, total=len(refs), valid=valid))
    return dict(facts=rows, required=required, failed=broken, unresolved=output.get('unresolved'))


def export(root, state, gold, passages):
    dest = root/'cards'
    dest.mkdir()
    keys = {(p['page'], ref): pid for pid,p in passages.items() for ref in p['refs']}
    sources = defaultdict(set)
    for record,row in state['index'].rows.items():
        for c,e in zip(row['binding']['citations'], row['evidence']):
            sources[keys[c['physical'],c['key']]].add((record,e['quote']))
    for i,name in enumerate(state['seeds']):
        key = gold[name]
        ids = [a['id'] for a in key['atoms']]
        require(set(ids) == set(key['chain_requires_all']), 'chain definition')
        directory = root/'run'/f'{i:02}'
        packet = directory/'packet.json'
        quotes = {a:v['quotes'] for a,v in read(packet)['claims'].items()} if packet.exists() else {}
        cards = {}
        for arm in 'AB':
            file = directory/arm/'candidate.json'
            cards[arm] = card(read(file) if file.exists() else {}, quotes, ids)
        refs = {r for a in key['atoms'] for r in a['refs']}
        cited = {r for c in cards.values() for f in c['facts'] if isinstance(f['assertion'],dict)
                 for r in f['assertion'].get('refs',[]) if isinstance(r,str)}
        available = {r: sorted({q for _,q in sources[r]}) for r in refs}
        save(dest/f'{i:02}.json', dict(name=name, gold=key, cards=cards,
             citations={r:quotes[r] for r in cited if r in quotes}, automatic=available,
             packet=sorted(set(q for qs in quotes.values() for q in qs).intersection(
                         q for qs in available.values() for q in qs))))
    save(root/'cards.lock', {p.name:digest(p.read_bytes()) for p in dest.glob('*.json')})


def adjudicate(original, review):
    # One group per distinct assertion. Reviewers split compound assertions and
    # identify duplicates explicitly. Every emitted row must be accounted for.
    rows = original['facts']
    facts, decisions, covered = [], [], set()
    for indices,status,hits,invented,reason in review['groups']:
        require(indices and all(type(i) is int and 0 <= i < len(rows) for i in indices), 'index')
        covered.update(indices)
        facts.append({k:sum(rows[i][k] for i in indices) for k in ('valid','total')})
        decisions.append(dict(status=status,hits=hits,invented=invented,reason=reason))
    require(covered == set(range(len(rows))), 'missing judgement')
    require(type(review['forbidden']) is bool, 'control judgement')
    score = counts(dict(original,facts=facts),dict(review,decisions=decisions))
    for k,metric in [('total','references'),('valid','valid')]:
        score[metric] = sum(row[k] for row in rows)
    score['forbidden'] = int(review['forbidden'])
    return score


def discovery_losses(root, state):
    """Replay the unchanged selector with saved headings to locate shared stops."""
    losses = {}
    for i,name in enumerate(state['seeds']):
        folder = root/'run'/f'{i:02}'
        if (folder/'packet.json').exists():
            continue
        index = state['index']
        def librarian(prompt, packet):
            require(prompt.startswith('You are a reference librarian'), 'unexpected downstream pass')
            return read(folder/'A/object.json')['result']['parsed']
        try:
            discover(index,index.select([name]),name,librarian)
        except ValueError as error:
            losses[i] = str(error).split(':')[0]
    return losses


def report(root):
    locks = read(root/'cards.lock')
    totals = defaultdict(Counter)
    outcomes = []
    for i in range(N):
        file = root/'cards'/f'{i:02}.json'
        require(digest(file.read_bytes()) == locks[file.name], 'card drift')
        item = read(file)
        family = item['gold']['family']
        review = read(root/'reviews'/file.name)
        row = dict(family=family, case=i)
        for arm in 'AB':
            score = adjudicate(item['cards'][arm], review[arm])
            totals[family+'/'+arm].update(score)
            totals['all/'+arm].update(score)
            row[arm] = dict(score)
        outcomes.append(row)
    return dict(totals=totals, cases=outcomes)


def main():
    root = Path(os.environ['FIVE'])
    run = root/'run'
    buddy = Path(os.environ['BUDDY_ROOT']).resolve()
    om = Path(os.environ['DUNGEON_RESEARCH_ROOT'])
    sys.path[:0] = [str(om), str(buddy), str(buddy/'src')]
    from Research.preflight import gate
    from scripts.sl4_pilot import Pilot, ROUTE, DEEPSEEK_FLASH, RATES
    lock = read(LOCK)
    require(read(run/'start.json')['lock'] == gate.digest(LOCK), 'lock drift')
    require(all(gate.digest(ROOT/k) == d for k,d in lock['files'].items()), 'code drift')
    require(read(run/'sealed.json') == {str(p.relative_to(run)):gate.digest(p)
             for p in run.rglob('*.json') if p != run/'sealed.json'}, 'seal drift')
    blobs = {k:(Path(os.environ['AUTO3'])/k).read_bytes()
             for k in ('assembled.json','auto.json','passages.json')}
    prior = Path(os.environ['SL4'])
    frozen = dict(seeds=gate.digest(root/'seeds.json'), reserve=gate.digest(root/'reserve.json'),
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
        usage = [json.loads(line) for line in (run/'usage.jsonl').read_text().splitlines()]
        calls = [(row['arm'], row['pass']) for row in usage]
        with sqlite3.connect((run/'budget.sqlite').as_uri()+'?mode=ro',uri=True) as db:
            records = db.execute('SELECT arm, stage, billed FROM dispatch ORDER BY id').fetchall()
        require(calls == [(a,s) for a,s,_ in records] and len(set(calls)) == len(calls)
                and 0 < len(calls) <= N*5, 'dispatch mismatch')
        require(sum(b for _,_,b in records) <= CAP, 'overspend')
        require(all(row['response_model'] == DEEPSEEK_FLASH and not row['retry_count']
                    and row['pilot_route']['endpoint'] == ROUTE.endpoint for row in usage),
                'unexpected provider or retry')
        index = Index(blobs)
        seeds = read(root/'seeds.json')
        control = discover(index,index.select(['Sleep']),'Sleep',Pilot(prior,None).ask)
        _,refs = compile_control(control,index)
        cached = Pilot(root,None)
        for i,name in enumerate(seeds):
            folder = run/f'{i:02}'
            require(run_case(index,name,folder,cached) == read(folder/'status.json'), 'replay')
        state.update(index=index,seeds=seeds)
        return dict(bound=len(index.rows), inventory=len(index.sections), seeds=len(seeds),
                    actor_probe=probe(), control=len(refs), route=int(not cached.remote),
                    paired=int(AUDIT.startswith(RELATIONS)), sealed=len(lock['files']))

    mode = sys.argv[1]
    require(mode in ('export','report','diagnose'), 'offline mode')
    with TemporaryDirectory() as tmp:
        plan = Path(tmp)/'offline.json'
        save(plan,dict(read(PLAN),repeat_reason='Offline sealed cache replay for independent '+mode))
        with gate.experiment('srd-blind-transfer',plan,prior/'composed.json',
                dict(lifting='paired',source='3B',resolver='sl3'),frozen,construct=construct) as receipt:
            require(gate.digest(root/'gold.json') == lock['gold'], 'gold drift')
            if mode == 'diagnose':
                print(discovery_losses(root,state))
            elif mode == 'export':
                export(root,state,read(root/'gold.json'),json.loads(blobs['passages.json']))
            else:
                save(root/'report.json',report(root))
            print(receipt.stem)


if __name__ == '__main__':
    main()
