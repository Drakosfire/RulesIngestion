"""One registered gated construction for all SL7 stages."""
from scripts.sl6_uncapped import (FIVE,SIX,U,ROOT,BASE,FILES,PRIOR,CAP,N,PLAN,read,save,
                                  digest,require,panels,AUDIT,RELATIONS)
from extraction.native_evidence import construct
from semantic_lifting.occurrences import Registry
import os
import sys
import json
from pathlib import Path
from tempfile import TemporaryDirectory

OUT = Path(os.environ.get('SEVEN','.'))
SPEC = PLAN.with_name('occurrences.json')
EXTRA = ('scripts/sl6_uncapped.py','extraction/native_evidence.py','extraction/native_source.py',
         'extraction/native_grid.py','extraction/table_candidates.py')


def source(reg):
    for label,gold,support in [('dev',FIVE/'gold.json',SIX/'dev-support.json'),
                               ('test',SIX/'gold.json',SIX/'blind-support.json')]:
        data = {}
        rubric = read(support)
        for name,item in read(gold).items():
            for atom in item['atoms']:
                n = str(atom['id'])
                if not rubric[name][n]:
                    data.setdefault(name,{})[n] = dict(claim=atom['claim'],
                        quotes={k:sorted(reg.quotes[k]) for k in atom['refs']})
        save(OUT/(label+'-source.json'),data)
    print('bound',len(reg.bound),'held',len(reg.held),'rejected',reg.rejected.most_common(4))


def main():
    mode = sys.argv[1]
    native = Path(os.environ['NATIVE'])
    om = Path(os.environ['DUNGEON_RESEARCH_ROOT'])
    buddy = Path(os.environ['BUDDY_ROOT']).resolve()
    sys.path[:0] = [str(om),str(buddy),str(buddy/'src')]
    from Research.preflight import gate
    from scripts.sl4_pilot import (DEEPSEEK_FLASH, ROUTE, RATES, PilotSpend, PilotTariff,
                                   RulesPilotRunner)
    blobs = {k:(Path(os.environ['AUTO3'])/k).read_bytes()
             for k in ('assembled.json','auto.json','passages.json')}
    frozen = dict(seeds=gate.digest(FIVE/'seeds.json'),reserve=gate.digest(FIVE/'reserve.json'),
                  calls=2*N,entries=N,cap_nano=CAP,tariff=list(RATES),model=DEEPSEEK_FLASH,
                  route=ROUTE.endpoint,protocol=gate.digest(om/'Research/preflight/sl7.md'),
                  seal=gate.digest(FIVE/'run/sealed.json'))
    frozen.update({k:digest(v) for k,v in blobs.items()})
    frozen.update({k:gate.digest(ROOT/k) for k in (*BASE,*FILES,*EXTRA,'scripts/sl5_transfer.py','semantic_lifting/transfer.py')})
    frozen.update({k:gate.digest(SIX/k) for k in PRIOR})
    frozen.update({k:gate.digest(native/k) for k in ('doc.json','structure.json','document.json')})
    frozen.update({'sl6u/'+k:gate.digest(U/k) for k in ('dev-score.json','test-score.json','seal.json','downstream.json')})
    frozen['dev-gold'] = gate.digest(FIVE/'gold.json')
    for k in ('provider','runner','spend'):
        path = Path(sys.modules['evals.rules_pilot_'+k].__file__).resolve()
        require(path.parent==buddy/'evals','adapter drift')
        frozen[path.name] = gate.digest(path)
    state = {}
    def build():
        for directory,file in [(U,'seal.json'),(SIX/'blind','sealed.json')]:
            require(all(gate.digest(directory/k)==v for k,v in read(directory/file).items()),'cache drift')
        structure = read(native/'structure.json')
        index = construct(native/'doc.json',**read(native/'document.json'),structure=structure)
        reg = Registry(index,json.loads(blobs['assembled.json'])['records'],
                       json.loads(blobs['auto.json']),json.loads(blobs['passages.json']),structure)
        ledger = PilotSpend(OUT/'budget.sqlite',cap=CAP,
            tariff=PilotTariff(DEEPSEEK_FLASH,ROUTE.context_tokens,*RATES))
        runner = RulesPilotRunner(spend=ledger,arm='sl7',receipt=OUT/'usage.jsonl',
                  api_key=os.environ['OPENROUTER_API_KEY'] if mode=='infer' else 'offline')
        state.update(reg=reg,runner=runner)
        return dict(claims=len(reg.records),native=len(reg.items),bound=len(reg.bound),
                    paths=len(reg.witnesses),continuations=len(reg.continuations),
                    route=int(runner.spend is ledger),prompts=int(AUDIT.startswith(RELATIONS)),
                    cache=len(read(U/'seal.json')),unlimited=reg.delivery_probe())
    with TemporaryDirectory() as tmp:
        plan = Path(tmp)/'stage.json'
        save(plan,dict(read(SPEC),repeat_reason='SL7 isolated stage '+mode+' on frozen controls'))
        with gate.experiment('srd-occurrence-reconciliation',plan,U/'downstream.json',
                dict(source='3B',lifting='generalized',discovery='saved-U',limits='removed',assembly='occurrences'),
                frozen,construct=build) as receipt:
            print(receipt.stem,flush=True)
            if mode=='source':
                source(state['reg'])
            else:
                from scripts.sl7_stages import stage
                stage(mode,**state)


if __name__=='__main__':
    main()
