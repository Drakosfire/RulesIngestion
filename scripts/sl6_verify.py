"""Read-only integrity checks for SL6, without loading credentials or dispatching."""
import json
import sqlite3
from pathlib import Path

from scripts.sl6 import SIX, N, CAP, read
from semantic_lifting.srd_program import require


def verify(out: Path):
    ledger = (out/'budget.sqlite').resolve().as_uri()+'?mode=ro'
    with sqlite3.connect(ledger,uri=True) as db:
        rows = db.execute('SELECT arm,stage,billed FROM dispatch ORDER BY id').fetchall()
        cap,model = db.execute('SELECT cap,model FROM budget').fetchone()
    usage = [json.loads(line) for line in (out/'usage.jsonl').read_text().splitlines()]
    calls = [(u['arm'],u['pass']) for u in usage]
    require(calls == [(a,p) for a,p,_ in rows] and len(set(calls))==len(calls)<=N*5,'attempts')
    require(len(list(out.rglob('*.attempt')))==len(calls),'unreported attempts')
    require(sum(p=='object' for a,p in calls)==N,'missing librarian')
    require(all(u['response_model']==model and u['pilot_route']['endpoint']=='deepinfra/fp8'
                and not u['retry_count'] for u in usage),'route or retry')
    require(all(type(v) is int for _,_,v in rows) and sum(v for _,_,v in rows)<=cap==CAP,'billing')
    for u in usage:
        arm,i = u['arm'].split('-')
        folder = out/i if u['pass']=='object' else out/i/arm
        raw = read(folder/(u['pass']+'.json'))['result']
        require(raw['response_id']==u['provider_response_id'],'response drift')
        if u['pass']=='mechanics':
            require(raw['parsed']==read(folder/'reviewed.json'),'reviewed output drift')
    for arm in ('A','C'):
        group = [u for u in usage if u['arm'].startswith(arm+'-')]
        print(arm,len(group),{k:sum(u[k] for u in group) for k in
              ('input_tokens','cached_input_tokens','output_tokens','cost_usd','latency_ms')})
    print('billed nano',sum(v for _,_,v in rows))


if __name__=='__main__':
    verify(SIX/'blind')
