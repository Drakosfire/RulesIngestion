"""Read-only reconciliation of 3B proposals with native physical occurrences."""
from collections import defaultdict, Counter

from extraction.native_evidence import bind
from extraction.native_source import HEADINGS, usable
from semantic_lifting.automatic_source import key
from semantic_lifting.srd_program import require


def verified(index, citation, quote):
    loc = bind(index, citation['physical'],dict(key=citation['key'],quote=quote,
                                               offset=citation['chars'][0]))
    for field in ('source','key','physical','chars','sha256'):
        require(loc[field]==citation[field],'native drift '+field)
    return loc


class Registry:
    def __init__(self,index,records,graph,passages,structure):
        self.items = index['items']
        self.paths = structure['paths']
        self.uncertain = set(structure['uncertain'])
        self.titles = defaultdict(list)
        self.candidates = defaultdict(set)
        self.held = {}
        self.bound = {}
        self.quotes = defaultdict(set)
        self.records = records
        self.witnesses = {}
        self.rejected = Counter()
        self.index = index
        self.occurrences = {}
        self.continuations = {}
        sites = {(p['page'],r):pid for pid,p in passages.items() for r in p['refs']}
        for k,row in self.items.items():
            if row['kind'] in HEADINGS and usable(row):
                self.titles[key(row['text'])].append(k)
            for prior in row['continuations']:
                if prior.split('@')[0]==k.split('@')[0] and self.items[prior]['span'][1]<=row['span'][0]:
                    self.continuations[k] = prior
        for rid,refs in graph['nodes'].items():
            r = records[rid]
            try:
                require(not r['rejection'] and r['binding'],'unbound')
                cites = r['binding']['citations']
                require(len(cites)==len(r['evidence'])>0 and
                        set(refs)=={c['key'] for c in cites},'binding mismatch')
                locs = [verified(index,c,e['quote']) for c,e in zip(cites,r['evidence'])]
                ids = [sites[c['physical'],c['key']] for c in locs]
            except (ValueError,KeyError,IndexError) as exc:
                self.rejected[str(exc)] += 1
                continue
            self.bound[rid] = locs
            self.occurrences[rid] = ids
            for pid,e in zip(ids,r['evidence']):
                self.quotes[pid].add(e['quote'])
            keys = [c['key'].split('::')[0] for c in locs]
            choices = {self.parent(k) for k in keys}
            if len(choices)!=1 or None in choices:
                self.held[rid] = dict(keys=keys,alternatives=sorted(choices- {None}))
                continue
            parent = choices.pop()
            self.candidates[parent].add(rid)
            self.witnesses[rid] = dict(keys=keys,candidate=parent,
                continuation=[(self.continuations[k],k) for k in keys if k in self.continuations])

    def parent(self,k):
        row = self.items[k]
        if k in self.uncertain or not usable(row):
            return None
        if row['kind'] in HEADINGS:
            return k
        path = self.paths.get(k,[])
        if not path or path!=row['headings'] or path[-1] in self.uncertain:
            return None
        if k in self.continuations:
            prior = self.continuations[k]
            if self.paths.get(prior)!=path or prior in self.uncertain:
                return None
        return path[-1]

    def assemble(self,name,headings):
        requested = list(dict.fromkeys([name,*headings]))
        data = dict(entry=name,claims={})
        trace = dict(held={},aliases={})
        emitted = set()
        for title in requested:
            matches = self.titles.get(key(title),[])
            if len(matches)!=1:
                trace['held'][title] = matches
                continue
            parent = matches[0]
            if parent in emitted:
                continue
            emitted.add(parent)
            title_row = self.items[parent]
            # Bind the printed label independently. No promotion to owner.
            label = title_row['text']
            anchor = bind(self.index,title_row['page'],dict(key=parent,quote=label))
            rows = self.candidates.get(parent,set())
            if not rows:
                trace['held'][title] = matches
                continue
            for rid in sorted(rows):
                row = self.records[rid]
                keys = self.witnesses[rid]['keys']
                quotes = [label]
                extra = []
                for k,e in zip(keys,row['evidence']):
                    if k in self.continuations:
                        prev = self.continuations[k]
                        earlier = self.items[prev]
                        extra.append(bind(self.index,earlier['page'],dict(key=prev,quote=earlier['text'])))
                        quotes.append(earlier['text'])
                    quotes.append(e['quote'])
                claim = dict(claim=[row['subject'],row['predicate'],row['object']],
                             quotes=list(dict.fromkeys(quotes)),candidate_heading=label)
                for field in ('timing','conditions','exceptions','scope','uncertainty'):
                    if row.get(field):
                        claim[field] = row[field]
                alias = 'C'+str(len(data['claims'])+1)
                data['claims'][alias] = claim
                trace['aliases'][alias] = dict(record=rid,anchor=anchor,
                                               additional=extra,**self.witnesses[rid])
        return data,trace

    def delivery_probe(self):
        # Exercise actual serialization of the largest uniquely titled group.
        choices = [v[0] for v in self.titles.values() if len(v)==1]
        parent = max(choices,key=lambda p:len(self.candidates[p]))
        packet,_ = self.assemble(self.items[parent]['text'],[])
        require(len(packet['claims'])==len(self.candidates[parent]),'delivery loss')
        return len(packet['claims'])
