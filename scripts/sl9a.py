"""SL9a only. Single gated process, one immutable reservation per attempt."""
import hashlib
import json
import os
import sys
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


def main(mode):
    if mode not in ('report','verify','mask'):
        raise ValueError('Paid SL9a screening closed. Replay only.')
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
        files = sorted(root.glob('*')) + [root.parent/'votes.json']
        hashes = {str(p.relative_to(root.parent)): gate.digest(p) for p in files}
        if hashlib.sha256(json.dumps(hashes, sort_keys=True).encode()).hexdigest() != '4226eabf80afe0b9000da3f5cde3a5ce13319cbe8c0a95c473c2e84d0f296549':
            raise ValueError('sealed receipts or votes changed')
        return dict(claims=min(len(p['claims']) for p in packets),
                    obligations=sum(len(read(source/p)['gold']['atoms']) for p in CARDS),
                    control=sum(e == 'none' and m.endswith('flash-1017') for m,e,r in profiles),
                    configs=len(profiles), cases=len(CASES), prompts=int(AUDIT.startswith(RELATIONS)))

    with gate.experiment('srd-sl9a', DOC/'sl9a.json', source/'downstream.json',
                         dict(packet='roles', lifting='SL5', profile='smoke'),
                         frozen, construct=build) as receipt:
        print(receipt.stem, used(root), flush=True)
        if mode == 'report':
            from scripts.sl9a_review import summarize
            print(json.dumps(summarize(root,source,packets)))
        if mode == 'mask':
            from scripts.sl9a_review import mask
            print(len(mask(root,source,packets)))


if __name__ == '__main__':
    main(sys.argv[1])
