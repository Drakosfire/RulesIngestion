"""SL9a only. Single gated process, one immutable reservation per attempt."""
import hashlib
import json
import os
import sys
import time
from decimal import Decimal, ROUND_CEILING
from pathlib import Path

from semantic_lifting.bounded import wire
from semantic_lifting.transfer import RELATIONS, AUDIT

CAP = 5_000_000_000
DOC = Path('evals/semantic_lifting/srd_effects')
FILES = ('test/00/packet.json', 'dev/15/packet.json', 'test/05/packet.json')
CARDS = ('cards/00.json', 'cards/12.json', 'cards/05.json')
CASES = (0, 1, 2, 0)


def read(path):
    return json.loads(path.read_bytes())


def write(path, data):
    with path.open('xb') as stream:
        stream.write(wire(data))
        stream.flush()
        os.fsync(stream.fileno())


def exposure(route):
    _, context, maximum, price, output, _ = route
    return context * price + maximum * output


def funding(route, payload, remaining):
    # Plain text only. Cover four tokens per escaped byte plus envelope overhead.
    _, context, maximum, pi, po, _ = route
    inputs = min(context, 4096 + 4 * len(json.dumps(payload).encode()))
    limit = min(maximum, (remaining - inputs*pi)//po)
    if limit <= 0:
        return 0, None
    return inputs*pi + limit*po, limit if limit < maximum else None


def used(root):
    total = 0
    for path in root.glob('*.hold'):
        reserve = read(path)['reserve']
        response = path.with_suffix('.json')
        charge = read(response)['charge'] if response.exists() else None
        if charge is not None and not 0 <= charge <= reserve:
            raise ValueError('provider charge outside reservation')
        total += reserve if charge is None else charge
    return total


def dispatch(root, name, model, effort, route, prompt, packet):
    import httpx
    hold = root / (name + '.hold')
    output = root / (name + '.json')
    tag, _, _, pi, po, _ = route
    payload = dict(model=model, messages=[
        dict(role='system', content=prompt),
        dict(role='user', content=wire(packet).decode())],
        provider=dict(order=[tag], allow_fallbacks=False, require_parameters=True,
                      max_price=dict(prompt=pi/1000, completion=po/1000)),
        response_format=dict(type='json_object'), reasoning=dict(effort=effort))
    fingerprint = hashlib.sha256(wire(payload)).hexdigest()
    if hold.exists():
        if read(hold)['request'] != fingerprint:
            raise ValueError('changed payload')
        return read(output)['parsed'] if output.exists() else None
    reserve, financial_limit = funding(route, payload, CAP-used(root))
    if not reserve:
        print('insufficient headroom', name, flush=True)
        return None
    if financial_limit:
        payload['max_tokens'] = financial_limit
    key = os.environ['OPENROUTER_API_KEY']
    write(hold, dict(request=fingerprint, financial_limit=financial_limit, reserve=reserve, model=model, effort=effort, tag=tag))
    start = time.monotonic()
    r = httpx.post('https://openrouter.ai/api/v1/chat/completions',
                   headers={'Authorization': 'Bearer ' + key}, json=payload, timeout=300)
    data = r.json()
    usage = data.get('usage') or {}
    cost = usage.get('cost')
    charge = None if cost is None else int((Decimal(str(cost))*10**9).to_integral_value(rounding=ROUND_CEILING))
    parsed = None
    if r.is_success and data.get('model') == model:
        try:
            choice = data['choices'][0]
            obj = json.loads(choice['message']['content'])
            if choice['finish_reason'] == 'stop' and isinstance(obj.get('facts'), list):
                parsed = obj
        except (AttributeError, KeyError, IndexError, TypeError, ValueError):
            pass
    write(output, dict(parsed=parsed, usage=usage, charge=charge, model=data.get('model'),
                       provider=data.get('provider'), response=data.get('id'), status=r.status_code,
                       elapsed=round(time.monotonic()-start, 3), error=data.get('error',{}).get('message')))
    print(name, r.status_code, data.get('model'), charge, parsed is not None, used(root), flush=True)
    if charge is None or r.status_code in (401, 403):
        raise RuntimeError('inspect missing bill or authorization')
    return parsed


def main(mode):
    om = Path(os.environ['DUNGEON_RESEARCH_ROOT'])
    sys.path.insert(0, str(om))
    from Research.preflight import gate
    root = Path(os.environ['NINE'])/'calls'
    source = Path(os.environ['EIGHT'])
    routes = DOC/'sl9a-routes.json'
    profiles = [(m, e, r) for m, r in read(routes).items() for e in r[-1]]
    frozen = {k: gate.digest(source/k) for k in FILES + CARDS}
    frozen.update(protocol=gate.digest(om/'Research/preflight/sl9a.md'),
                  routes=gate.digest(routes), prompt=gate.digest(Path('semantic_lifting/transfer.py')),
                  wire=gate.digest(Path('semantic_lifting/bounded.py')), cap=CAP,
                  attempts=len(profiles)*len(CASES)*2)
    packets = []

    def build():
        packets.extend(read(source/p) for p in FILES)
        root.mkdir(exist_ok=True)
        return dict(claims=min(len(p['claims']) for p in packets),
                    obligations=sum(len(read(source/p)['gold']['atoms']) for p in CARDS),
                    control=sum(e == 'none' and m.endswith('flash-1017') for m,e,r in profiles),
                    configs=len(profiles), cases=len(CASES), prompts=int(AUDIT.startswith(RELATIONS)))

    with gate.experiment('srd-sl9a', DOC/'sl9a.json', source/'downstream.json',
                         dict(packet='roles', lifting='SL5', profile='smoke'),
                         frozen, construct=build) as receipt:
        print(receipt.stem, used(root), flush=True)
        if mode == 'mask':
            from scripts.sl9a_review import mask
            print(len(mask(root,source,packets)))
        if mode == 'run':
            for i, (m, e, r) in enumerate(profiles):
                for j, case in enumerate(CASES):
                    prefix = f'{i:02}-{j}-'
                    p = packets[case]
                    proposal = dispatch(root, prefix+'edge', m, e, r, RELATIONS, p)
                    if proposal is not None:
                        dispatch(root, prefix+'audit', m, e, r, AUDIT, dict(p, proposals=proposal))


if __name__ == '__main__':
    main(sys.argv[1])
