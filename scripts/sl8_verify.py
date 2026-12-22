"""Read-only checks on the sealed SL8 stage outputs and provider ledger."""
from collections import Counter
import sqlite3
from scripts.sl8 import OUT,PRIOR7,U,CAP,SPEC,read,digest,require
import json


def check():
    for name in ('calls.lock','packets.lock'):
        require(all(digest((OUT/k).read_bytes())==v for k,v in read(OUT/name).items()),'seal')
    freeze = read(SPEC)['freeze']
    usage = list(map(json.loads,(OUT/'usage.jsonl').read_text().splitlines()))
    with sqlite3.connect((OUT/'budget.sqlite').resolve().as_uri()+'?mode=ro',uri=True) as db:
        bills = db.execute('SELECT arm,stage,billed FROM dispatch ORDER BY id').fetchall()
        require(db.execute('SELECT cap FROM budget').fetchone()==(CAP,), 'cap')
    calls = [(r['arm'],r['pass']) for r in usage]
    require(calls==[(a,s) for a,s,_ in bills] and len(calls)==len(set(calls))<=freeze['calls'],'calls')
    require(len(list((OUT/'calls').rglob('*.attempt')))==len(calls),'attempts')
    for r in usage:
        leaf = r['arm'].split('-')[-1]
        raw = read(OUT/'calls'/leaf/(r['pass']+'.json'))
        require(r['response_model']==freeze['model'] and not r['retry_count'] and
                r['pilot_route']['endpoint']==freeze['route'] and not r['reasoning_tokens'],'route')
        require(raw['response_id']==r['provider_response_id'],'response')
    for p in (OUT/'calls').glob('*/cached.json'):
        i = p.parent.name
        require(read(p)==read(PRIOR7/'calls'/i/'mechanics.json') and
                read(OUT/'test'/i/'packet.json')==read(PRIOR7/'test'/i/'packet.json'),'cache drift')
    require(sum(v for _,_,v in bills)<=CAP,'billing')
    print(len(calls),'dispatches',sum(v for _,_,v in bills),'nano')
    print({k:sum(r[k] for r in usage) for k in
          ('input_tokens','cached_input_tokens','output_tokens','cost_usd','latency_ms')})
    for panel in ('dev','test'):
        before = read(PRIOR7/(panel+'-score.json'))
        after = read(OUT/(panel+'-score.json'))
        original = read(U/(panel+'-score.json'))
        pairs = Counter()
        for a,b,c in zip(before,after,original,strict=True):
            for k,v in a['losses'].items():
                pairs[v.endswith('hit'),int(k) in b['hits'],c['U']['losses'][k]=='hit']+=1
        print(panel,pairs,'complete',sum(r['complete'] for r in after))
    if (OUT/'downstream.json').exists():
        rows = read(OUT/'downstream.json')
        require(len(rows)==13,'panel size')
        print('twelve',sum((Counter(r) for r in rows[:12]),Counter()))
        print('Darkvision',rows[-1])
    if (OUT/'fresh-results.json').exists():
        results=read(OUT/'fresh-results.json')
        print('fresh',Counter((r['decision'].get('destination')==r['fixture']['expected'],
             r['neutral']['status'],r['withdrawal']['status']) for r in results))


if __name__=='__main__':
    check()
