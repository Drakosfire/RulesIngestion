"""Verify packet/dispatch identity and summarize paired SL7 regressions."""
from collections import Counter
import json
import sqlite3

from scripts.sl7 import OUT, SPEC, CAP, U, read, require, digest


def verify():
    for file in ('packets.lock','calls.lock'):
        require(all(digest((OUT/k).read_bytes())==h for k,h in read(OUT/file).items()),'drift')
    with sqlite3.connect((OUT/'budget.sqlite').resolve().as_uri()+'?mode=ro',uri=True) as db:
        bills = db.execute('SELECT arm,stage,billed FROM dispatch ORDER BY id').fetchall()
        require(db.execute('SELECT cap FROM budget').fetchone()==(CAP,),'cap')
    rows = [json.loads(line) for line in (OUT/'usage.jsonl').read_text().splitlines()]
    spec = read(SPEC)['freeze']
    calls = [(r['arm'],r['pass']) for r in rows]
    require(calls==[(a,b) for a,b,_ in bills] and len(set(calls))==len(rows)<=spec['calls'],'ledger')
    require(len(list((OUT/'calls').rglob('*.attempt')))==len(rows),'attempts')
    for r in rows:
        leaf = r['arm'].split('-')[-1]
        response = read(OUT/'calls'/leaf/(r['pass']+'.json'))
        require(response['response_id']==r['provider_response_id'],'identity')
        require(r['response_model']==spec['model'] and not r['retry_count']
                and r['pilot_route']['endpoint']==spec['route'],'routing')
    require(sum(c for _,_,c in bills)<=CAP,'billing')
    print('calls',len(rows),'billed nano',sum(c for _,_,c in bills))
    print({k:sum(r[k] for r in rows) for k in
           ('input_tokens','cached_input_tokens','output_tokens','cost_usd','latency_ms')})
    for label in ('dev','test'):
        old = read(U/(label+'-score.json'))
        new = read(OUT/(label+'-score.json'))
        require(len(old)==len(new),'panel size')
        counts = Counter((a['U']['losses'][n],v) for a,b in zip(old,new) for n,v in b['losses'].items())
        print(label,counts,sum(r['complete'] for r in new),sum(r['size'] for r in new))
    if (OUT/'downstream.json').exists():
        keys = ('accept','claims','hits','required','complete','valid','references','invented')
        results = read(OUT/'downstream.json')
        for i,(a,b) in enumerate(zip(read(U/'downstream.json'),results,strict=True)):
            print(i,a['U-free']['hits'],b['hits'],b['complete'],b.get('invented',0))
        print({k:sum(r.get(k,0) for r in results) for k in keys})


if __name__=='__main__':
    verify()
