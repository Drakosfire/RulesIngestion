"""Sealed held-out packet generation and offline scoring for SL6."""
import json
import os
from pathlib import Path
from scripts.sl5_score import card, adjudicate, read
from scripts.sl5_transfer import save, CAP, ROOT
from scripts.sl6 import SIX, FIVE, N, original, packet, evaluate, winner
from semantic_lifting.bounded import wire
from semantic_lifting.automatic_source import digest
from semantic_lifting.srd_program import require
from semantic_lifting.transfer import RELATIONS, AUDIT

LOCK = ROOT/'evals/semantic_lifting/srd_effects/bounded-lock.json'


def check_lock():
    lock = read(LOCK)
    for path,h in lock['files'].items():
        require(digest((ROOT/path).read_bytes())==h,'implementation drift')
    for name,h in lock['local'].items():
        require(digest((SIX/name).read_bytes())==h,'development drift')
    require(winner(read(SIX/'dev-score.json'))==lock['choice']=='C','choice drift')


def infer(t,names):
    from scripts.sl4_pilot import Pilot, RulesPilotRunner, PilotSpend, PilotTariff, DEEPSEEK_FLASH, ROUTE, RATES
    out = SIX/'blind'
    out.mkdir(exist_ok=True)
    pilot = Pilot.__new__(Pilot)
    pilot.remote = True
    spend = PilotSpend(out/'budget.sqlite',cap=CAP,
            tariff=PilotTariff(DEEPSEEK_FLASH,ROUTE.context_tokens,*RATES))
    pilot.runner = RulesPilotRunner(spend=spend,arm='blind',receipt=out/'usage.jsonl',
                                    api_key=os.environ['OPENROUTER_API_KEY'])
    def call(stage, prompt, data):
        pilot.next = iter([stage])
        if not (pilot.directory/(stage+'.json')).exists():
            marker = pilot.directory/(stage+'.attempt')
            require(not marker.exists(),'already attempted')
            marker.touch(exist_ok=False)
        return pilot.ask(prompt,data)

    require(not (out/'sealed.json').exists(),'sealed')
    for i,name in enumerate(names):
        folder = out/f'{i:02}'
        folder.mkdir(exist_ok=True)
        pilot.runner.arm = 'A-'+folder.name
        pilot.directory = folder
        a = original(t,name,lambda p,d:call('object',p,d))
        arms = dict(A=a,C=t.select(name,True))
        save(folder/'selection.json',arms)
        cache = {}
        for arm,selection in arms.items():
            dest = folder/arm
            dest.mkdir(exist_ok=True)
            pilot.directory = dest
            pilot.runner.arm = arm+'-'+folder.name
            if not selection['aliases']:
                continue
            data = packet(t,name,selection['aliases'])
            sig = digest(wire(data))
            if sig not in cache:
                try:
                    proposal = call('edge',RELATIONS,data)
                    cache[sig] = call('mechanics',AUDIT,dict(data,proposals=proposal))
                except ValueError as error:
                    cache[sig] = {}
                    print(i,arm,type(error).__name__)
            save(dest/'reviewed.json',cache[sig])
        print(i,a['hard'],arms['C']['size'],flush=True)
    save(out/'sealed.json',{str(p.relative_to(out)):digest(p.read_bytes())
                            for p in sorted(out.rglob('*.json'))})


def stage(mode,t):
    check_lock()
    groups = read(FIVE/'reserve.json')
    require(len(groups)==6 and all(len(v)==2 for v in groups.values()),'families')
    names = [name for group in groups.values() for name in group]
    require(len(set(names))==len(names)==N and not set(names)&set(read(FIVE/'seeds.json')),'inventory')
    if mode=='source':
        # No packets, predictions or automatic links given to the source reviewer.
        save(SIX/'source.json',{name:{p:v['text'] for p,v in t.passages.items()
                      if v['heading'].strip()==name} for name in names})
        return
    if mode=='infer':
        infer(t,names)
        return
    gold = read(SIX/'gold.json')
    require(set(gold)==set(names),'rubric inventory')
    if mode=='support':
        for i,name in enumerate(names):
            refs = {p for a in gold[name]['atoms'] for p in a['refs']}
            save(SIX/'support'/f'{i:02}.json',dict(name=name,gold=gold[name],
                 automatic={p:sorted({e['quote'] for r in t.owners[p]
                                     for e in t.index.rows[r]['evidence']}) for p in refs}))
        return
    out = SIX/'blind'
    require(read(out/'sealed.json')=={str(p.relative_to(out)):digest(p.read_bytes())
            for p in out.rglob('*.json') if p!=out/'sealed.json'},'output drift')
    arms = {name:read(out/f'{i:02}'/'selection.json') for i,name in enumerate(names)}
    if mode=='evidence':
        results = evaluate(t,gold,arms,read(SIX/'blind-support.json'))
        save(SIX/'blind-score.json',results)
        for i,name in enumerate(names):
            cards = {}
            paths = []
            for arm,selection in arms[name].items():
                file = out/f'{i:02}'/arm/'reviewed.json'
                data = packet(t,name,selection['aliases'])['claims']
                quotes = {a:r['quotes'] for a,r in data.items()}
                item = card({'reviewed':read(file)} if file.exists() else {},quotes,
                            [a['id'] for a in gold[name]['atoms']])
                refs = {r for f in item['facts'] for r in f['assertion'].get('refs',[])}
                cards[arm] = dict(item,citations={r:quotes[r] for r in refs if r in quotes})
                if arm=='C':
                    delivered = {p for r in selection['aliases'].values() for p in t.loc[r]}
                    for p,path in selection['paths'].items():
                        if p in delivered and path:
                            paths.append([[t.passages[s]['heading'],role,t.passages[d]['heading'],s,d]
                                          for s,role,d in path])
            save(SIX/'cards'/f'{i:02}.json',dict(name=name,gold=gold[name],cards=cards,paths=paths))
        return
    require(mode=='report','unknown stage')
    results = []
    for i in range(N):
        c = read(SIX/'cards'/f'{i:02}.json')
        review = read(SIX/'reviews'/f'{i:02}.json')
        results.append({a:adjudicate(c['cards'][a],review[a]) for a in 'AC'})
    save(SIX/'downstream.json',results)
