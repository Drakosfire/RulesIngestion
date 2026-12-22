"""Replay SL6 with unrestricted delivery, preserving all original run files."""
import os
import sys
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from scripts.sl6 import (BASE, CAP, N, FIVE, SIX, ROOT, PLAN, HOPS, Traversal, read,
                         save, wire, digest, packet, evaluate, require, AUDIT, RELATIONS)
from semantic_lifting.automatic_source import DISCOVER, key
from scripts.sl5_score import card, adjudicate

U = Path(os.environ.get('U','.'))
PLAN_U = PLAN.with_name('uncapped.json')
FREE = DISCOVER.replace('at most 18 distinct exact titles','distinct exact titles')
FILES = ('scripts/sl6.py','scripts/sl6_blind.py','semantic_lifting/bounded.py','scripts/sl5_score.py')
PRIOR = ('dev.json','dev-score.json','dev-support.json','gold.json','blind-support.json',
         'blind/sealed.json','downstream.json','scope.json')


def full(t,name,rows,hard=False):
    aliases = {f'C{i}':r for i,r in enumerate(rows,1)} if not hard else {}
    return dict(aliases=aliases,reachable=sorted(rows),hard=int(hard),
                size=len(wire(packet(t,name,aliases))) if aliases else 0)


def librarian(t,name,choice):
    names = list(dict.fromkeys(h for h in choice if key(h)!=key(name)))
    rows = set(t.index.sections[name])
    for h in names:
        if h in t.index.sections:
            rows.update(t.index.sections[h])
    return full(t,name,sorted(rows),not names)


def traversal(t,name,arm,old):
    # Recover the order before packing, keeping the frozen search exactly.
    replay = t.select(name,arm=='C')
    require(replay==old,'SL6 traversal drift')
    rows = list(t.index.select([name]).values())
    visited = set(rows)
    for p in replay['paths']:
        rows.extend(sorted(t.owners[p]-visited))
        visited.update(t.owners[p])
    require(sorted(rows)==old['reachable'],'frontier drift')
    result = full(t,name,rows)
    if not old['truncated']:
        require(result['aliases']==old['aliases'],'order drift')
    return result


def ask(runner,folder,stage,prompt,data):
    folder.mkdir(exist_ok=True,parents=True)
    path = folder/(stage+'.json')
    signature = digest(wire([prompt,data]))
    if path.exists():
        saved = read(path)
        require(signature==saved['signature'],'cache drift')
        return saved['parsed']
    marker = folder/(stage+'.attempt')
    require(not marker.exists(),'attempt without receipt')
    marker.touch(exist_ok=False)
    runner.arm = str(folder.relative_to(U))
    try:
        result = runner.extract(stage,instructions=prompt,user_content=wire(data).decode())
    except Exception as exc:
        save(path,dict(signature=signature,parsed={},error=type(exc).__name__))
        print(runner.arm,stage,type(exc).__name__,flush=True)
        return {}
    save(path,dict(signature=signature,**result))
    return result['parsed']


def generate(t,runner):
    for label,names in panels():
        for i,name in enumerate(names):
            folder = U/label/f'{i:02}'
            prior = SIX/'blind'/folder.name if label=='test' else FIVE/'run'/folder.name/'A'
            old = read(prior/'selection.json') if label=='test' else read(SIX/'dev.json')[name]
            h = librarian(t,name,read(prior/'object.json')['result']['parsed']['headings'])
            if not old['A']['hard']:
                require(h['aliases']==old['A']['aliases'],'heading replay drift')
            seed = t.index.select([name])
            proposal = ask(runner,folder,'object',FREE,dict(packet(t,name,seed),
                           inventory=sorted(t.index.sections)))
            uncapped = librarian(t,name,proposal.get('headings',[]))
            arms = dict(H=h,U=uncapped)
            for arm in ('BC' if label=='dev' else 'C'):
                arms[arm] = traversal(t,name,arm,old[arm])
            save(folder/'selection.json',arms)
            print(label,i,len(uncapped['aliases']),uncapped['size'],flush=True)
            if label=='dev':
                continue
            cache = {digest(wire(a['aliases'])):k for k,a in old.items() if a['aliases']}
            sources = {}
            for arm,a in arms.items():
                sig = digest(wire(a['aliases']))
                if not a['aliases']:
                    sources[arm] = 'empty'
                    continue
                if sig not in cache:
                    data = packet(t,name,a['aliases'])
                    first = ask(runner,folder/arm,'edge',RELATIONS,data)
                    if first:
                        ask(runner,folder/arm,'mechanics',AUDIT,dict(data,proposals=first))
                    cache[sig] = arm+'-new'
                sources[arm] = cache[sig]
            save(folder/'sources.json',sources)
    save(U/'seal.json',{str(p.relative_to(U)):digest(p.read_bytes())
        for label,_ in panels() for p in sorted((U/label).rglob('*.json'))})


def panels():
    return [('dev',read(FIVE/'seeds.json')),
            ('test',[n for names in read(FIVE/'reserve.json').values() for n in names])]


def export(t):
    for label,names in panels():
        arms = {n:read(U/label/f'{i:02}'/'selection.json') for i,n in enumerate(names)}
        gold = read((FIVE if label=='dev' else SIX)/'gold.json')
        support = read(SIX/('dev-support.json' if label=='dev' else 'blind-support.json'))
        save(U/(label+'-score.json'),evaluate(t,gold,arms,support))
    (U/'cards').mkdir(exist_ok=True)
    for i,name in enumerate(names):
        folder = U/'test'/f'{i:02}'
        cards = {}
        for arm,source in read(folder/'sources.json').items():
            if source!=arm+'-new':
                continue
            a = arms[name][arm]
            file = folder/arm/'mechanics.json'
            claims = t.index.packet(a['aliases'])
            item = card({'reviewed':read(file)['parsed']} if file.exists() else {},
                        claims,[a['id'] for a in gold[name]['atoms']])
            refs = {r for f in item['facts'] for r in f['assertion'].get('refs',[])}
            cards[arm] = dict(item,citations={r:claims[r]['quotes'] for r in refs if r in claims})
        save(U/'cards'/(folder.name+'.json'),dict(name=name,gold=gold[name],cards=cards))


def report():
    baseline = read(SIX/'downstream.json')
    for i,r in enumerate(baseline):
        name = f'{i:02}'
        item = read(U/'cards'/(name+'.json'))
        decisions = read(U/'reviews'/(name+'.json')) if item['cards'] else {}
        scores = {a+'-new':adjudicate(v,decisions[a]) for a,v in item['cards'].items()}
        lookup = dict(r,**scores,empty=dict(cases=1,required=len(item['gold']['atoms']),hits=0,complete=0))
        for arm,source in read(U/'test'/name/'sources.json').items():
            r[arm+'-free'] = lookup[source]
    save(U/'downstream.json',baseline)


def main():
    mode = sys.argv[1]
    om = Path(os.environ['DUNGEON_RESEARCH_ROOT'])
    buddy = Path(os.environ['BUDDY_ROOT']).resolve()
    sys.path[:0] = [str(om),str(buddy),str(buddy/'src')]
    from Research.preflight import gate
    from scripts.sl4_pilot import (DEEPSEEK_FLASH, ROUTE, RATES, PilotSpend, PilotTariff,
                                   RulesPilotRunner)
    blobs = {k:(Path(os.environ['AUTO3'])/k).read_bytes()
             for k in ('assembled.json','auto.json','passages.json')}
    frozen = dict(seeds=gate.digest(FIVE/'seeds.json'),reserve=gate.digest(FIVE/'reserve.json'),
                  calls=36+6*N,entries=N,cap_nano=CAP,tariff=list(RATES),model=DEEPSEEK_FLASH,
                  route=ROUTE.endpoint,protocol=gate.digest(om/'Research/preflight/sl6u.md'),
                  hops=HOPS,seal=gate.digest(FIVE/'run/sealed.json'))
    frozen.update({k:digest(v) for k,v in blobs.items()})
    frozen.update({k:gate.digest(ROOT/k) for k in (*BASE,*FILES,'scripts/sl5_transfer.py','semantic_lifting/transfer.py')})
    frozen.update({k:gate.digest(SIX/k) for k in PRIOR})
    for k in ('provider','runner','spend'):
        path = Path(sys.modules['evals.rules_pilot_'+k].__file__).resolve()
        require(path.parent==buddy/'evals','adapter drift')
        frozen[path.name] = gate.digest(path)
    state = {}
    def construct():
        for directory in (FIVE/'run',SIX/'blind'):
            require(all(gate.digest(directory/k)==v for k,v in read(directory/'sealed.json').items()),'drift')
        t = Traversal(blobs)
        ledger = PilotSpend(U/'budget.sqlite',cap=CAP,
            tariff=PilotTariff(DEEPSEEK_FLASH,ROUTE.context_tokens,*RATES))
        runner = RulesPilotRunner(spend=ledger,arm='initial',receipt=U/'usage.jsonl',
                  api_key=os.environ['OPENROUTER_API_KEY'] if mode=='infer' else 'offline')
        state.update(t=t,runner=runner)
        return dict(bound=len(t.index.rows),links=len(t.graph),prompts=int(AUDIT.startswith(RELATIONS)),
                    route=int(runner.spend is ledger),cache=len(read(SIX/'blind/sealed.json')),
                    printed=sum(map(len,t.printed.values())),uncapped=int('18' not in FREE and FREE!=DISCOVER))
    with TemporaryDirectory() as tmp:
        plan = Path(tmp)/'stage.json'
        save(plan,dict(read(PLAN_U),repeat_reason='Uncapped paired stage '+mode+' using saved SL6 controls'))
        with gate.experiment('srd-sl6-unlimited',plan,SIX/'blind-score.json',
                dict(source='3B',lifting='generalized',discovery='bounded-comparison',limits='removed'),
                frozen,construct=construct) as receipt:
            print(receipt.stem,flush=True)
            if mode=='infer':
                require(not (U/'seal.json').exists(),'sealed')
                generate(**state)
            else:
                require(all(gate.digest(U/k)==v for k,v in read(U/'seal.json').items()),'seal drift')
                if mode=='export':
                    export(state['t'])
                elif mode=='report':
                    report()
                else:
                    raise ValueError(mode)


if __name__=='__main__':
    main()
