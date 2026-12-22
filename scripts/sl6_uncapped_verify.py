"""Validate SL6 uncapped dispatches and compare saved score files offline."""
import json
import sqlite3
from collections import Counter

from scripts.sl6_uncapped import U, SIX, CAP, PLAN_U, read, require, digest


def usage():
    freeze = read(PLAN_U)['freeze']
    require(all(digest((U/k).read_bytes())==v for k,v in read(U/'seal.json').items()),'seal')
    with sqlite3.connect((U/'budget.sqlite').resolve().as_uri()+'?mode=ro',uri=True) as db:
        bills = db.execute('SELECT arm, stage, billed FROM dispatch ORDER BY id').fetchall()
        require(db.execute('SELECT cap FROM budget').fetchone()==(CAP,), 'cap drift')
    rows = [json.loads(line) for line in (U/'usage.jsonl').read_text().splitlines()]
    calls = [(r['arm'],r['pass']) for r in rows]
    require(len(set(calls))==len(rows)<=freeze['calls'],'unexpected dispatch')
    require(calls==[(a,b) for a,b,_ in bills],'ledger mismatch')
    require(len(list(U.rglob('*.attempt')))==len(rows),'missing usage')
    require(sum(r['pass']=='object' for r in rows)==36,'inventory')
    for r in rows:
        saved=read(U/r['arm']/(r['pass']+'.json'))
        require('error' not in saved and saved['response_id']==r['provider_response_id'],'failed call')
        require(r['response_model']==freeze['model'] and not r['retry_count']
                and r['pilot_route']['endpoint']==freeze['route'],'route')
    require(sum(c for _,_,c in bills)<=CAP,'overspend')
    print('billed nano',sum(c for _,_,c in bills))
    for prefix in ('dev','test'):
        group = [r for r in rows if r['arm'].startswith(prefix)]
        print(prefix,len(group),{k:sum(r[k] for r in group) for k in
              ('input_tokens','cached_input_tokens','output_tokens','cost_usd','latency_ms')},
              'largest request',max(r['input_tokens'] for r in group))


def compare():
    for label,prior in [('dev','dev'),('test','blind')]:
        base = read(SIX/(prior+'-score.json'))
        new = read(U/(label+'-score.json'))
        require(len(base)==len(new),'panel size')
        for a in ('AH','AU','CC')+ (('BB',) if label=='dev' else ()):
            x,y = a
            records = [v[y] for v in new]
            change = Counter((s=='hit',r['losses'][k]=='hit') for v,r in zip(base,records)
                             for k,s in v[x]['losses'].items())
            print(label,a,change,{k:sum(r[k] for r in records) for k in ('complete','hard','size','rows')})
    for arm in ('A','H-free','U-free','C','C-free'):
        sums = Counter()
        for r in read(U/'downstream.json'):
            sums.update(r[arm])
        print(arm,sums)


if __name__=='__main__':
    usage()
    if (U/'downstream.json').exists():
        compare()
