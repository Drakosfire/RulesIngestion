"""One registered gated construction for all SL8 stages."""
from scripts.sl6_uncapped import (FIVE,SIX,U,ROOT,BASE,FILES,PRIOR,CAP,N,PLAN,read,save,
                                  digest,require,panels,AUDIT,RELATIONS)
from extraction.native_evidence import construct
from semantic_lifting.occurrences import Registry
import os
import sys
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from semantic_lifting.roles import Roles
PRIOR7 = Path(os.environ['SEVEN'])
OUT = Path(os.environ['EIGHT'])
SPEC = PLAN.with_name('roles.json')
EXTRA = ('scripts/sl6_uncapped.py','extraction/native_evidence.py','extraction/native_source.py',
         'extraction/native_grid.py','extraction/table_candidates.py')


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
                  calls=2*(N+1),entries=N,cap_nano=CAP,tariff=list(RATES),model=DEEPSEEK_FLASH,
                  route=ROUTE.endpoint,protocol=gate.digest(om/'Research/preflight/sl8.md'),
                  seal=gate.digest(FIVE/'run/sealed.json'))
    frozen.update({k:digest(v) for k,v in blobs.items()})
    frozen.update({k:gate.digest(ROOT/k) for k in (*BASE,*FILES,*EXTRA,'scripts/sl5_transfer.py','semantic_lifting/transfer.py')})
    frozen.update({k:gate.digest(SIX/k) for k in PRIOR})
    frozen.update({k:gate.digest(native/k) for k in ('doc.json','structure.json','document.json')})
    frozen.update({'sl6u/'+k:gate.digest(U/k) for k in ('dev-score.json','test-score.json','seal.json','downstream.json')})
    frozen['dev-gold'] = gate.digest(FIVE/'gold.json')
    for k in ('scripts/sl7.py','scripts/sl7_stages.py','semantic_lifting/occurrences.py'):
        frozen[k]=gate.digest(ROOT/k)
    for k in ('extra.json','packets.lock','calls.lock','dev-score.json','test-score.json','downstream.json'):
        frozen['sl7/'+k]=gate.digest(PRIOR7/k)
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
        runner = RulesPilotRunner(spend=ledger,arm='sl8',receipt=OUT/'usage.jsonl',
                  api_key=os.environ['OPENROUTER_API_KEY'] if mode=='infer' else 'offline')
        for filename in ('packets.lock','calls.lock'):
            require(all(gate.digest(PRIOR7/k)==h for k,h in read(PRIOR7/filename).items()),'SL7 drift')
        roles = Roles(reg)
        state.update(roles=roles,runner=runner)
        return dict(classified=sum(bool(v) for v in roles.types.values()),
                    ambiguous=sum(len(v)>1 for v in reg.titles.values()),claims=len(reg.records),native=len(reg.items),bound=len(reg.bound),
                    paths=len(reg.witnesses),continuations=len(reg.continuations),
                    route=int(runner.spend is ledger),prompts=int(AUDIT.startswith(RELATIONS)),
                    cache=len(read(U/'seal.json')),unlimited=reg.delivery_probe())
    with TemporaryDirectory() as tmp:
        plan = Path(tmp)/'stage.json'
        save(plan,dict(read(SPEC),repeat_reason='SL8 isolated stage '+mode+' on frozen controls'))
        with gate.experiment('srd-role-resolution',plan,PRIOR7/'downstream.json',
                dict(source='3B',lifting='generalized',discovery='saved-U',limits='removed',assembly='occurrences',resolution='roles'),
                frozen,construct=build) as receipt:
            print(receipt.stem,flush=True)
            from scripts.sl8_stages import stage
            stage(mode,**state)


if __name__=='__main__':
    main()
