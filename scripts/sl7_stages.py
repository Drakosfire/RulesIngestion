"""Separate host provenance, extraction and independent evaluation."""
from collections import defaultdict
from scripts.sl7 import OUT, FIVE, SIX, U, SPEC, ROOT, panels, read, save, require, digest, AUDIT, RELATIONS
from scripts.sl5_score import card, adjudicate
from semantic_lifting.bounded import wire


def check():
    lock = read(SPEC.with_name('occurrences-lock.json'))
    for k,h in lock['files'].items():
        require(digest((ROOT/k).read_bytes())==h,'implementation drift')
    require(digest((OUT/'extra.json').read_bytes())==lock['rubric'],'rubric drift')


def assemble(reg):
    for label,names in panels():
        for i,name in enumerate(names):
            leaf = f'{i:02}'
            folder = OUT/label/leaf
            folder.mkdir(exist_ok=True,parents=True)
            headings = read(U/label/leaf/'object.json')['parsed']['headings']
            data,trace = reg.assemble(name,headings)
            save(folder/'packet.json',data)
            save(folder/'trace.json',trace)
            if label=='test' and i==0:
                original = read(SIX/'blind'/leaf/'object.json')['result']['parsed']['headings']
                stress,paths = reg.assemble(name,original)
                save(folder/'stress.json',stress)
                save(folder/'stress-trace.json',paths)
    save(OUT/'held.json',reg.held)
    save(OUT/'packets.lock',{str(p.relative_to(OUT)):digest(p.read_bytes())
              for label,_ in panels() for p in sorted((OUT/label).rglob('*.json'))})


def coverage(reg,label,names):
    gold = read((FIVE if label=='dev' else SIX)/'gold.json')
    old = read(SIX/('dev-support.json' if label=='dev' else 'blind-support.json'))
    new = read(OUT/'extra.json')
    results = []
    for i,name in enumerate(names):
        folder = OUT/label/f'{i:02}'
        data,trace = read(folder/'packet.json'),read(folder/'trace.json')
        observed = defaultdict(set)
        for alias,path in trace['aliases'].items():
            rid = path['record']
            for pid,e in zip(reg.occurrences[rid],reg.records[rid]['evidence']):
                require(e['quote'] in data['claims'][alias]['quotes'],'missing quote')
                observed[pid].add(e['quote'])
        losses = {}
        for atom in gold[name]['atoms']:
            k = str(atom['id'])
            added = not old[name][k]
            bundles = new[name][k] if added else old[name][k]
            pool = set().union(*(reg.quotes[p] for p in atom['refs']))
            delivered = set().union(*(observed[p] for p in atom['refs']))
            require(all(b and set(b)<=pool for b in bundles),'unbound support')
            hit = any(set(b)<=delivered for b in bundles)
            losses[k] = ('new-' if added else '')+('hit' if hit else 'miss')
        results.append(dict(losses=losses,rows=len(data['claims']),size=len(wire(data)),
                            complete=int(all(v.endswith('hit') for v in losses.values()))))
    return results


def infer(runner):
    root = OUT/'calls'
    root.mkdir(exist_ok=False)
    for i in range(12):
        leaf = f'{i:02}'
        data = read(OUT/'test'/leaf/'packet.json')
        folder = root/leaf
        folder.mkdir()
        runner.arm = 'occurrence-'+leaf
        if not data['claims']:
            save(folder/'empty.json',{})
            continue
        for stage,prompt in [('edge',RELATIONS),('mechanics',AUDIT)]:
            (folder/(stage+'.attempt')).touch(exist_ok=False)
            result = runner.extract(stage,instructions=prompt,user_content=wire(data).decode())
            save(folder/(stage+'.json'),result)
            if stage=='edge':
                data['proposals'] = result['parsed']
        print(i,flush=True)
    save(OUT/'calls.lock',{str(p.relative_to(OUT)):digest(p.read_bytes())
                           for p in sorted(root.rglob('*.json'))})


def export():
    gold = read(SIX/'gold.json')
    dest = OUT/'cards'
    dest.mkdir(exist_ok=True)
    for i in range(12):
        leaf = f'{i:02}'
        data = read(OUT/'test'/leaf/'packet.json')
        file = OUT/'calls'/leaf/'mechanics.json'
        result = read(file)['parsed'] if file.exists() else {}
        item = gold[data['entry']]
        c = card(dict(reviewed=result),data['claims'],[a['id'] for a in item['atoms']])
        refs = {r for f in c['facts'] for r in f['assertion'].get('refs',[])}
        c['citations'] = {r:data['claims'][r]['quotes'] for r in refs if r in data['claims']}
        save(dest/(leaf+'.json'),dict(name=data['entry'],gold=item,cards={'S':c}))


def stage(mode,reg,runner):
    check()
    if mode=='pack':
        assemble(reg)
    require(all(digest((OUT/k).read_bytes())==h for k,h in read(OUT/'packets.lock').items()),'packet drift')
    if mode=='pack':
        for label,names in panels():
            save(OUT/(label+'-score.json'),coverage(reg,label,names))
    elif mode=='infer':
        infer(runner)
    else:
        require(all(digest((OUT/k).read_bytes())==h for k,h in read(OUT/'calls.lock').items()),'response drift')
        export()
        if mode=='report':
            results = []
            for i in range(12):
                filename = f'{i:02}.json'
                results.append(adjudicate(read(OUT/'cards'/filename)['cards']['S'],
                                          read(OUT/'reviews'/filename)['S']))
            save(OUT/'downstream.json',results)
        else:
            require(mode=='export','unknown stage')
