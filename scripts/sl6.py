"""SL6 stage driver. Each stage requires the same registered source and controls."""
import json
import os
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from scripts.sl5_transfer import BASE, CAP, ROOT, save
from scripts.sl5_score import read
from semantic_lifting.bounded import Traversal, ROWS, SIZE, HOPS, score, winner, wire
from semantic_lifting.automatic_source import DISCOVER, digest
from semantic_lifting.transfer import RELATIONS, AUDIT
from semantic_lifting.srd_program import require

PLAN = ROOT/'evals/semantic_lifting/srd_effects/bounded.json'
SIX = Path(os.environ.get('SIX','.'))
FIVE = Path(os.environ.get('FIVE','.'))
N = 12


def packet(t, name, aliases):
    return dict(entry=name, claims=t.index.packet(aliases))


def original(t, name, ask):
    from semantic_lifting.automatic_source import key
    seed = t.index.select([name])
    chosen = ask(DISCOVER,dict(packet(t,name,seed),inventory=sorted(t.index.sections)))['headings']
    chosen = list(dict.fromkeys(h for h in chosen if key(h)!=key(name)))
    titles = [name]+[h for h in chosen if h in t.index.sections]
    reached = set().union(*(t.index.sections[h] for h in titles))
    result = dict(aliases={},hard=1,size=0,reachable=sorted(reached))
    if 0 < len(chosen) <= 18:
        try:
            aliases = t.index.select(titles)
        except ValueError:
            return result
        size = len(wire(packet(t,name,aliases)))
        if size < SIZE:
            result.update(aliases=aliases,hard=0,size=size)
    return result


def evaluate(t, gold, arms, support):
    results = []
    for name,strategies in arms.items():
        item = gold[name]
        case = dict(family=item['family'])
        by_ref = {}
        for atom in item['atoms']:
            quotes = {e['quote'] for p in atom['refs'] for r in t.owners[p]
                      for e in t.index.rows[r]['evidence']}
            by_ref[str(atom['id'])] = quotes
            require(all(set(b)<=quotes for b in support[name][str(atom['id'])]),'unbound rubric')
        for arm,a in strategies.items():
            def seen(rows):
                return {e['quote'] for r in rows for e in t.index.rows[r]['evidence']}
            chosen = set(a['aliases'].values())
            reachable = set(a['reachable'])
            # Match exact quotes at the inventoried passages, not identical text elsewhere.
            selected, pool = set(),set()
            for atom in item['atoms']:
                n = str(atom['id'])
                owners = set().union(*(t.owners[p] for p in atom['refs']))
                selected.update((n,q) for q in seen(chosen & owners))
                pool.update((n,q) for q in seen(reachable & owners))
            evidence = {n:[[(n,q) for q in b] for b in bs] for n,bs in support[name].items()}
            losses = score(item,evidence,selected,pool)
            hits = list(losses.values()).count('hit')
            case[arm] = dict(losses=losses,hits=hits,complete=int(hits==len(losses)),
                            hard=a['hard'],size=a['size'],rows=len(chosen))
        results.append(case)
    return results


def development(t,pilot):
    arms = {}
    for i,name in enumerate(read(FIVE/'seeds.json')):
        folder = FIVE/'run'/f'{i:02}'
        pilot.directory = folder/'A'
        pilot.next = iter(['object'])
        a = original(t,name,pilot.ask)
        saved = folder/'packet.json'
        require(bool(a['aliases'])==saved.exists(),'replay status')
        if saved.exists():
            require(read(saved)==packet(t,name,a['aliases']),'replay packet')
        arms[name] = dict(A=a,B=t.select(name,False),C=t.select(name,True))
    save(SIX/'dev.json',arms)
    results = evaluate(t,read(FIVE/'gold.json'),arms,read(SIX/'dev-support.json'))
    save(SIX/'dev-score.json',results)
    print('winner',winner(results))


def main():
    mode = sys.argv[1]
    om = Path(os.environ['DUNGEON_RESEARCH_ROOT'])
    buddy = Path(os.environ['BUDDY_ROOT']).resolve()
    sys.path[:0] = [str(om),str(buddy),str(buddy/'src')]
    from Research.preflight import gate
    from scripts.sl4_pilot import Pilot, DEEPSEEK_FLASH, ROUTE, RATES
    blobs = {k:(Path(os.environ['AUTO3'])/k).read_bytes()
             for k in ('assembled.json','auto.json','passages.json')}
    frozen = dict(seeds=gate.digest(FIVE/'seeds.json'),reserve=gate.digest(FIVE/'reserve.json'),
                  calls=5*N, entries=N, cap_nano=CAP,tariff=list(RATES),model=DEEPSEEK_FLASH,
                  route=ROUTE.endpoint,protocol=gate.digest(om/'Research/preflight/sl6.md'),
                  rows=ROWS,bytes=SIZE,hops=HOPS,seal=gate.digest(FIVE/'run/sealed.json'))
    frozen.update({k:digest(v) for k,v in blobs.items()})
    frozen.update({k:gate.digest(ROOT/k) for k in (*BASE,'scripts/sl5_transfer.py','semantic_lifting/transfer.py')})
    for k in ('provider','runner','spend'):
        stem = 'rules_pilot_'+k
        path = Path(sys.modules['evals.'+stem].__file__).resolve()
        require(path==buddy/'evals'/(stem+'.py'),'adapter drift')
        frozen[path.name] = gate.digest(path)
    state = {}
    def construct():
        seal = read(FIVE/'run/sealed.json')
        require(all(gate.digest(FIVE/'run'/k)==v for k,v in seal.items()),'cache drift')
        require(gate.digest(FIVE/'gold.json')==read(PLAN.with_name('transfer-lock.json'))['gold'],'gold drift')
        t = Traversal(blobs)
        pilot = Pilot(SIX,None)
        state.update(t=t,pilot=pilot)
        return dict(bound=len(t.index.rows),inventory=len(t.index.sections),links=len(t.graph),
                    prompts=int(AUDIT.startswith(RELATIONS)),route=int(not pilot.remote),
                    cache=len(seal),graph=sum(map(len,t.graph.values())),printed=sum(map(len,t.printed.values())))
    with TemporaryDirectory() as tmp:
        plan = Path(tmp)/'stage.json'
        save(plan,dict(read(PLAN),repeat_reason='Separated registered stage '+mode+' using sealed prior evidence'))
        with gate.experiment('srd-bounded-discovery',plan,FIVE/'report.json',
                dict(source='3B',lifting='generalized',discovery='bounded-comparison'),
                frozen,construct=construct) as receipt:
            print(receipt.stem,flush=True)
            if mode=='dev':
                development(**state)
            else:
                from scripts.sl6_blind import stage
                stage(mode,state['t'])


if __name__ == '__main__':
    main()
