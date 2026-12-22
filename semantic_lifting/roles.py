"""Source-bound research lookup. A candidate never authorizes execution."""
from collections import defaultdict
from copy import copy
from dataclasses import dataclass
import re

from semantic_lifting.automatic_source import key


@dataclass(frozen=True)
class Request:
    name: str
    role: str = ''
    origin: str = ''
    relation: str = ''


def mentions(label, text):
    return bool(re.search(r'(?<!\w)'+re.escape(key(label))+r'(?!\w)',key(text)))


class Roles:
    """SRD document conventions are isolated here. No per-entry routing."""
    def __init__(self, reg):
        self.reg = reg
        self.types = defaultdict(dict)
        self.children = defaultdict(list)
        self.refs = defaultdict(list)
        self.paths = {}
        for parent,ids in reg.candidates.items():
            self.paths[parent] = tuple(reg.items[p]['text'] for p in reg.paths.get(parent,[]))
            if reg.paths.get(parent):
                self.children[reg.paths[parent][-1]].append(parent)
            label = reg.items[parent]['text']
            path = ' / '.join(self.paths[parent]).lower()
            body = self.body(parent)
            if 'spell descriptions' in path and any(re.search(
                    r'\blevel \d+ |\bcantrip\b',q,re.I) for q in body):
                self.types[parent]['spell'] = sorted(r for r in ids if any(
                    re.search(r'\blevel \d+ |\bcantrip\b',e['quote'],re.I) for e in reg.records[r]['evidence']))
            if 'rules glossary' in path and any(mentions(label,q) and key(q)!=key(label) for q in body):
                self.types[parent]['definition'] = sorted(r for r in ids if any(
                    mentions(label,e['quote']) and key(e['quote'])!=key(label) for e in reg.records[r]['evidence']))
            if 'playing the game' in path and any(mentions(label,q) and key(q)!=key(label) for q in body):
                self.types[parent]['procedure'] = sorted(ids)
            for rid in sorted(ids):
                r = reg.records[rid]
                if key(r['predicate'])=='defines' and all(any(mentions(v,e['quote']) for e in r['evidence'])
                        for v in (r['object'],r['subject'])):
                    self.refs[key(r['object'])].append((parent,rid,r['subject']))
        for name,refs in self.refs.items():
            for p in reg.titles.get(name,[]):
                if 'definition' not in self.types.get(p,{}):
                    continue
                for parent,rid,subject in refs:
                    if subject in self.paths[p] and key(reg.items[parent]['text']).endswith('senses'):
                        self.types[p].setdefault('sense',[]).append(rid)

        # Preserve the original hold. A source-cited parent and its direct
        # clause may jointly explain an already referenced procedure.
        self.clauses = defaultdict(set)
        for rid,held in reg.held.items():
            if len(held['alternatives'])!=2 or any(reg.parent(k) is None for k in held['keys']):
                continue
            for parent,child in (held['alternatives'],held['alternatives'][::-1]):
                if 'procedure' not in self.types.get(parent,{}) or reg.paths.get(child,[])[-1:]!=[parent]:
                    continue
                label = reg.items[parent]['text']
                if parent in held['keys'] and child in held['keys'] and any(
                        k not in (parent,child) and mentions(label,e['quote'])
                        for k,e in zip(held['keys'],reg.records[rid]['evidence'])):
                    self.clauses[parent].add(rid)

    def body(self,p):
        return [e['quote'] for r in sorted(self.reg.candidates.get(p,()))
                for e in self.reg.records[r]['evidence']]

    def resolve(self,req,withdrawn=()):
        excluded = set(withdrawn)
        options = self.reg.titles.get(key(req.name),[])
        out = dict(request=vars(req),candidates=list(options),status='unresolved',witnesses=[])
        if not req.role:
            out['status'] = 'ambiguous' if len(options)>1 else 'unresolved'
            return out
        eligible = []
        for p in options:
            roles = self.types.get(p,{})
            if p in excluded or req.role not in roles or set(self.reg.paths.get(p,())) & excluded:
                continue
            if not set(roles[req.role])-excluded:
                continue
            if req.role=='sense' and (not set(roles['definition'])-excluded or not any(
                    x not in excluded and rid not in excluded and rid in roles['sense']
                    for x,rid,_ in self.refs[key(req.name)])):
                continue
            eligible.append(p)
        if len(eligible)!=1:
            if eligible:
                out['status']='ambiguous'
            return out
        dest = eligible[0]
        if req.origin or req.relation:
            if not req.origin or req.origin in excluded or req.origin==dest:
                return out
            if req.relation not in ('grants','mentions','explained_by'):
                return out
            for rid in sorted(self.reg.candidates.get(req.origin,())):
                r = self.reg.records[rid]
                if rid in excluded:
                    continue
                quotes = [e['quote'] for e in r['evidence'] if key(e['quote'])!=key(req.name)]
                if not any(mentions(req.name,q) for q in quotes):
                    continue
                if req.relation=='grants':
                    if not set(self.types[req.origin].get('spell',()))-excluded:
                        continue
                    if req.role not in ('sense','definition') or 'spell' not in self.types[req.origin]:
                        continue
                    if key(r['predicate']) not in ('grants','gives','confers') or not any(
                            re.search(r'\b(has|have|gains?|grants?|gives?|confers?)\b',q,re.I)
                            and mentions(req.name,q) for q in quotes):
                        continue
                if req.relation=='explained_by':
                    if req.role!='procedure' or not any(
                            'see also' in q.lower() and any(mentions(title,q) for title in self.paths[dest])
                            for q in quotes):
                        continue
                out['witnesses'].append(rid)
            if not out['witnesses']:
                return out
        out.update(status='resolved',destination=dest,role_support=sorted(
            set(self.types[dest][req.role])-excluded))
        return out

    def assemble(self,name,headings):
        reg = self.reg
        seed = self.resolve(Request(name,'spell'))
        trace = dict(seed=seed,held={},aliases={},decisions=[],routes={})
        result = dict(entry=name,claims={})
        root = seed.get('destination')
        if not root:
            return result,trace
        routes = trace['routes']
        routes[root] = 'requested spell'
        def link(req):
            decision = self.resolve(req)
            trace['decisions'].append(decision)
            d = decision.get('destination')
            if d:
                routes.setdefault(d,req.relation)
            return d
        for title in dict.fromkeys([name,*headings]):
            options = reg.titles.get(key(title),[])
            if len(options)==1:
                p = options[0]
                if p==root:
                    continue
                if self.paths.get(p,())[:1]==('Classes',) and not any(
                        mentions(title,q) for q in self.body(root)):
                    trace['held'][title]=options
                    continue
                if reg.candidates.get(p):
                    routes.setdefault(p,'unique librarian candidate')
                    continue
            trace['held'][title]=options
        # Explicit source relation takes precedence over the printed label.
        for origin in list(routes):
            for title in trace['held']:
                if not reg.titles.get(key(title)):
                    continue
                if not any(mentions(title,q) and key(q)!=key(title) for q in self.body(origin)):
                    continue
                role = 'sense' if self.refs.get(key(title)) and any(
                    'sense' in self.types.get(p,{}) for p in reg.titles[key(title)]) else 'definition'
                relation = 'grants' if origin==root and role=='sense' else 'mentions'
                dest = link(Request(title,role,origin,relation))
                if not dest:
                    continue
                if role=='sense':
                    for p,rid,_ in self.refs[key(title)]:
                        if rid in self.types[dest]['sense']:
                            routes.setdefault(p,'explicit definition reference')
                procedure = link(Request(title,'procedure',dest,'explained_by'))
                if procedure:
                    for child in self.children[procedure]:
                        if any(mentions(title,q) for q in self.body(child)):
                            routes.setdefault(child,'procedure clause naming subject')
        # Reuse SL7 aliasing and native quote binding, one physical site at a time.
        for parent,reason in routes.items():
            label = reg.items[parent]['text']
            local = copy(reg)
            local.titles = {key(label):[parent]}
            if reason=='explained_by' and self.clauses.get(parent):
                local.candidates = reg.candidates.copy()
                local.candidates[parent] = reg.candidates[parent] | self.clauses[parent]
                local.witnesses = reg.witnesses.copy()
                for rid in self.clauses[parent]:
                    local.witnesses[rid] = dict(**reg.held[rid],candidate=parent,continuation=[])
            packet,paths = local.assemble(label,[])
            for old,claim in packet['claims'].items():
                alias = 'C'+str(len(result['claims'])+1)
                if len(reg.titles[key(label)])>1:
                    claim['candidate_role'] = sorted(self.types.get(parent,{})) or [reason]
                result['claims'][alias] = claim
                trace['aliases'][alias] = paths['aliases'][old]
        return result,trace
