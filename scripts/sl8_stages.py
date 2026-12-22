"""Frozen SL8 replay. Probe names are fixtures and never feed the resolver."""
from collections import defaultdict
import time

from scripts.sl8 import OUT, PRIOR7, SPEC, ROOT, panels, FIVE, SIX, U, read, save, require, digest, RELATIONS, AUDIT
from scripts.sl5_score import card, adjudicate
from semantic_lifting.roles import Request
from semantic_lifting.bounded import wire


def probes(roles):
    run = roles.resolve
    spell = run(Request('Darkvision','spell'))
    sense = run(Request('Darkvision','sense'))
    grant = Request('Darkvision','sense',spell.get('destination',''),'grants')
    result = run(grant)
    cases = dict(spell=spell,sense=sense,grant=result,neutral=run(Request('Darkvision')),
                 unsupported=run(Request('Darkvision','weapon')))
    for role in ('definition','spell'):
        for name in ('Resistance','Darkness'):
            cases[name+role] = run(Request(name,role))
    for role in ('definition','procedure'):
        cases['buffer'+role] = run(Request('Temporary Hit Points',role))
    for kind,ids in [('destination',[sense.get('destination')]),('origin',[spell.get('destination')]),
                     ('grant',result['witnesses']),('classification',sense.get('role_support',[])),
                     ('spell',spell.get('role_support',[]))]:
        cases['withdraw_'+kind] = run(grant,ids)
    times = []
    for _ in range(1000):
        start = time.perf_counter_ns()
        run(grant)
        times.append(time.perf_counter_ns()-start)
    print('warm grant ns p50 p95',sorted(times)[499],sorted(times)[949])
    return cases


def coverage(reg,item,support,trace):
    seen = defaultdict(set)
    for path in trace['aliases'].values():
        rid = path['record']
        for pid,e in zip(reg.occurrences[rid],reg.records[rid]['evidence']):
            seen[pid].add(e['quote'])
    hits = []
    for a in item['atoms']:
        available = set().union(*(seen[p] for p in a['refs']))
        if any(b and set(b)<=available for b in support[str(a['id'])]):
            hits.append(a['id'])
    return hits


def pack(roles):
    extra = read(PRIOR7/'extra.json')
    for label,names in panels():
        gold = read((FIVE if label=='dev' else SIX)/'gold.json')
        old = read(SIX/('dev-support.json' if label=='dev' else 'blind-support.json'))
        results = []
        for i,name in enumerate(names):
            leaf = f'{i:02}'
            folder = OUT/label/leaf
            folder.mkdir(parents=True,exist_ok=True)
            titles = read(U/label/leaf/'object.json')['parsed']['headings']
            data,trace = roles.assemble(name,titles)
            save(folder/'packet.json',data)
            save(folder/'trace.json',trace)
            if label=='test' and i==0:
                stress = read(SIX/'blind'/leaf/'object.json')['result']['parsed']['headings']
                packet,paths = roles.assemble(name,stress)
                save(folder/'stress.json',packet)
                save(folder/'stress-trace.json',paths)
            hits = coverage(roles.reg,gold[name],dict(old[name],**extra.get(name,{})),trace)
            results.append(dict(hits=hits,complete=int(len(hits)==len(gold[name]['atoms'])),
                                size=len(wire(data)),rows=len(data['claims'])))
        save(OUT/(label+'-score.json'),results)
    save(OUT/'probes.json',probes(roles))
    save(OUT/'packets.lock',{str(p.relative_to(OUT)):digest(p.read_bytes())
             for label,_ in panels() for p in sorted((OUT/label).rglob('*.json'))})


def cases():
    for i in range(13):
        yield i, ('test' if i<12 else 'dev'),(f'{i:02}' if i<12 else '15')


def infer(runner):
    root = OUT/'calls'
    root.mkdir()
    for i,label,leaf in cases():
        packet = read(OUT/label/leaf/'packet.json')
        dest = root/f'{i:02}'
        dest.mkdir()
        if not packet['claims']:
            save(dest/'empty.json',{})
            continue
        if i<12 and read(PRIOR7/label/leaf/'packet.json')==packet:
            save(dest/'cached.json',read(PRIOR7/'calls'/leaf/'mechanics.json'))
            continue
        runner.arm = 'roles-'+dest.name
        for stage,prompt in [('edge',RELATIONS),('mechanics',AUDIT)]:
            (dest/(stage+'.attempt')).touch(exist_ok=False)
            result = runner.extract(stage,instructions=prompt,user_content=wire(packet).decode())
            save(dest/(stage+'.json'),result)
            if stage=='edge':
                packet['proposals'] = result['parsed']
        print(i,flush=True)
    save(OUT/'calls.lock',{str(p.relative_to(OUT)):digest(p.read_bytes()) for p in sorted(root.rglob('*.json'))})


def export(report):
    folder = OUT/'cards'
    folder.mkdir(exist_ok=True)
    results = []
    for i,label,leaf in cases():
        base = OUT/'calls'/f'{i:02}'
        if (base/'cached.json').exists():
            results.append(read(PRIOR7/'downstream.json')[i])
            continue
        file = base/'mechanics.json'
        packet = read(OUT/label/leaf/'packet.json')
        name = packet['entry']
        gold = read((FIVE if label=='dev' else SIX)/'gold.json')[name]
        claims = packet['claims']
        item = card(dict(reviewed=read(file)['parsed'] if file.exists() else {}),claims,
                    [a['id'] for a in gold['atoms']])
        refs = {r for f in item['facts'] for r in f['assertion'].get('refs',[])}
        item['citations'] = {r:claims[r]['quotes'] for r in refs if r in claims}
        save(folder/(base.name+'.json'),dict(name=name,gold=gold,cards=dict(S=item)))
        if report:
            results.append(adjudicate(item,read(OUT/'reviews'/(base.name+'.json'))['S']))
    if report:
        save(OUT/'downstream.json',results)


def fresh(roles):
    checks = []
    for fixture in read(OUT/'fresh.json'):
        query = Request(fixture['name'],fixture['role'])
        r = roles.resolve(query)
        neutral = roles.resolve(Request(query.name))
        removed = roles.resolve(query,[fixture['expected']])
        checks.append(dict(fixture=fixture,decision=r,neutral=neutral,withdrawal=removed))
    save(OUT/'fresh-results.json',checks)


def stage(mode,roles,runner):
    for k,h in read(SPEC.with_name('roles-lock.json'))['files'].items():
        require(digest((ROOT/k).read_bytes())==h,'code drift')
    if mode=='pack':
        return pack(roles)
    require(all(digest((OUT/k).read_bytes())==h for k,h in read(OUT/'packets.lock').items()),'packet drift')
    if mode=='fresh':
        return fresh(roles)
    if mode=='infer':
        return infer(runner)
    require(mode in ('report','export'),'unknown mode')
    require(all(digest((OUT/k).read_bytes())==h for k,h in read(OUT/'calls.lock').items()),'response drift')
    export(mode=='report')
