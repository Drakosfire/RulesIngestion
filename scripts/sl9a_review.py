"""Masked adjudication and accounting for SL9a."""
import hashlib

from scripts.sl9a import read, write, CASES, CARDS


def mask(root, source, packets):
    folder = root.parent/'masked'
    folder.mkdir(exist_ok=True)
    for k, path in enumerate(CARDS):
        card = read(source/path)
        rows = dict(gold=[a['claim'] for a in card['gold']['atoms']],
                    citations={a:r['quotes'] for a,r in packets[k]['claims'].items()})
        base = folder/str(k)
        base.mkdir(exist_ok=True)
        if not (base/'source.json').exists():
            write(base/'source.json', rows)
    mapping = {}
    for path in sorted(root.glob('*.json')):
        d = read(path)
        if d['parsed'] is None:
            continue
        k = CASES[int(path.stem.split('-')[1])]
        ident = hashlib.sha256(path.read_bytes()).hexdigest()[:12]
        target = folder/str(k)/(ident+'.json')
        if not target.exists():
            write(target,d['parsed'])
        if read(target)!=d['parsed']:
            raise ValueError('stale masked output')
        mapping[path.stem]=ident
    return mapping

def summarize(root, source, packets):
    mapping = mask(root, source, packets)
    votes = read(root.parent/'votes.json')
    if set(votes) != set(mapping.values()):
        raise ValueError('missing or unexpected reviewed answer')
    table = []
    for i in range(13):
        row = dict(profile=i, cost=0, seconds=0, calls=0, limited=0, reasoning=0,
                   input=0, cached=0, output=0, bad_alias=0, refs=0,
                   gained=0, lost=0, edge=[], audit=[], invented=[], unsafe=[], complete=0)
        for j, case in enumerate(CASES):
            pair = []
            for stage in ('edge','audit'):
                name = f'{i:02}-{j}-{stage}'
                path = root/(name+'.json')
                if not path.exists():
                    row[stage].append(None)
                    pair.append(None)
                    continue
                d = read(path)
                hold = read(path.with_suffix('.hold'))
                u = d['usage']
                if d['model'] != hold['model'] or d['charge'] is None:
                    raise ValueError(name)
                row['cost'] += d['charge']
                row['calls'] += 1
                row['seconds'] += d['elapsed']
                row['limited'] += int(bool(hold.get('financial_limit')))
                row['reasoning'] += u['completion_tokens_details'].get('reasoning_tokens',0)
                row['input'] += u['prompt_tokens']
                row['cached'] += u['prompt_tokens_details'].get('cached_tokens',0)
                row['output'] += u['completion_tokens']
                if not d['parsed']:
                    row[stage].append('failed')
                    pair.append(None)
                    continue
                hits, invented, _ = votes[mapping[name]]
                aliases = [r for fact in d['parsed']['facts'] for r in fact.get('refs',[])]
                invalid = sum(r not in packets[case]['claims'] for r in aliases)
                row['bad_alias'] += invalid
                row['refs'] += len(aliases)
                required = set(range(1,1+len(read(source/CARDS[case])['gold']['atoms'])))
                if len(hits)!=len(set(hits)) or not set(hits)<=required:
                    raise ValueError(name)
                pair.append(set(hits))
                row[stage].append(len(hits))
                if invented:
                    row['unsafe'].append(name)
                    if stage=='audit':
                        row['invented'].extend(invented)
                if stage=='audit' and set(hits)==required and not invented and not invalid:
                    row['complete'] += 1
            if None not in pair:
                row['gained'] += len(pair[1]-pair[0])
                row['lost'] += len(pair[0]-pair[1])
        row['seconds'] = round(row['seconds'],3)
        table.append(row)
    return table
