"""Offline passage selection. Proposals are addresses, never semantic authority."""
import json
import re
from collections import defaultdict

from semantic_lifting.automatic_source import Index, key
from semantic_lifting.srd_program import require

ROWS, SIZE, HOPS = 800, 500000, 2


def wire(data):
    return json.dumps(data, sort_keys=True, ensure_ascii=False, separators=(',', ':')).encode()


def terms(text):
    return tuple(re.findall(r"[\w'-]+", text.casefold()))


class Traversal:
    def __init__(self, blobs):
        self.index = Index(blobs)
        self.passages = json.loads(blobs['passages.json'])
        keys = {(v['page'],ref):p for p,v in self.passages.items() for ref in v['refs']}
        self.owners = defaultdict(set)
        self.loc = {}
        self.titles = defaultdict(set)
        for row, record in self.index.rows.items():
            ids = {keys[c['physical'],c['key']] for c in record['binding']['citations']}
            self.loc[row] = ids
            for p in ids:
                self.owners[p].add(row)
                title = terms(self.passages[p]['heading'])
                if 0 < len(title) <= 7:
                    self.titles[title].add(p)
        self.graph = defaultdict(dict)
        for a,b,roles in json.loads(blobs['auto.json'])['links']:
            if a in self.owners and b in self.owners:
                self.graph[a][b] = '+'.join(roles)
        self.printed = {}
        for p,owners in self.owners.items():
            names = set()
            for row in owners:
                for e in self.index.rows[row]['evidence']:
                    tokens = terms(e['quote'])
                    for i in range(len(tokens)):
                        for width in range(min(7,len(tokens)-i),0,-1):
                            phrase = tokens[i:i+width]
                            if phrase in self.titles:
                                names.add(phrase)
                                break
            self.printed[p] = sorted(names)

    def select(self, name, expand):
        seed = self.index.select([name])
        paths = {p:[] for r in seed.values() for p in sorted(self.loc[r])}
        frontier = sorted(paths)
        ambiguous = set()
        for depth in range(HOPS):
            candidates = {}
            for p in frontier:
                links = dict(self.graph[p])
                if expand:
                    for phrase in self.printed[p]:
                        targets = self.titles[phrase]
                        if len(targets) > 6:
                            ambiguous.add(' '.join(phrase))
                            continue
                        for dest in targets:
                            links.setdefault(dest,'printed '+' '.join(phrase))
                for dest,role in links.items():
                    if dest not in paths:
                        rank = (role.startswith('printed'),len(links),p,role)
                        candidates[dest] = min(rank,candidates.get(dest,rank))
            frontier = sorted(candidates,key=lambda q:(candidates[q],q))
            for dest in frontier:
                _,_,p,role = candidates[dest]
                paths[dest] = paths[p]+[[p,role,dest]]
        ordered = list(seed.values())
        reached = set(ordered)
        for p in paths:
            ordered.extend(sorted(self.owners[p]-reached))
            reached.update(self.owners[p])
        selected = {}
        packet = dict(entry=name,claims={})
        size = len(wire(packet))
        for row in ordered:
            if len(selected) == ROWS:
                break
            alias = f'C{len(selected)+1}'
            claim = self.index.packet({alias:row})
            cost = len(wire(claim))-2+bool(selected)
            if size+cost < SIZE:
                packet['claims'].update(claim)
                selected[alias] = row
                size += cost
        require(size == len(wire(packet)) < SIZE,'wire budget')
        return dict(aliases=selected, paths=paths, ambiguous=sorted(ambiguous),
                    reachable=sorted(reached), truncated=len(reached)-len(selected),
                    hard=int(not selected), size=size)


def score(item, support, selected, reachable):
    out = {}
    for atom in item['atoms']:
        n = str(atom['id'])
        bundles = support[n]
        require(all(bundle and all(bundle) for bundle in bundles),'empty support')
        if not bundles:
            out[n] = 'missing'
        elif any(set(b) <= selected for b in bundles):
            out[n] = 'hit'
        elif any(set(b) <= reachable for b in bundles):
            out[n] = 'omitted'
        else:
            out[n] = 'unreached'
    return out


def winner(results):
    def rank(arm):
        rows = [case[arm] for case in results]
        return (-sum(r['complete'] for r in rows), -sum(r['hits'] for r in rows),
                sum(r['hard'] for r in rows),sum(r['size'] for r in rows),arm)
    return min('ABC',key=rank)
