"""Masked adjudication and accounting for SL9a."""
import hashlib
from pathlib import Path
from scripts.sl9a import read, write, CASES, CARDS, FILES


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
