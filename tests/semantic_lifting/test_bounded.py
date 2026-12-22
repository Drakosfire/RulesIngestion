import pytest
from semantic_lifting.bounded import winner,score,wire


def test_premises():
    item = {'atoms':[{'id':i} for i in range(4)]}
    assert score(item,{'0':[],'1':[['a','b']],'2':[['c']],'3':[['a'],['d']]},
                 {'a'},{'a','b'})=={'0':'missing','1':'omitted','2':'unreached','3':'hit'}
    with pytest.raises(ValueError):
        score(item,{'0':[[]]},set(),set())


def test_frozen_order():
    row = {a:dict(complete=0,hits=1,hard=0,size=1) for a in 'ABC'}
    assert winner([row])=='A'
    row['C']['complete']=1
    assert winner([row])=='C'


def test_wire():
    assert len(wire({'x':'é'}))==10


def test_preflight_rejects_drift(monkeypatch,tmp_path):
    import scripts.sl6_blind as blind
    lock = tmp_path/'lock'
    lock.write_text('{"files":{"scripts/sl6.py":"drift"}}')
    monkeypatch.setattr(blind,'LOCK',lock)
    with pytest.raises(ValueError,match='drift'):
        blind.check_lock()


def example(monkeypatch):
    from semantic_lifting import bounded
    from semantic_lifting.automatic_source import Index
    import json
    titles = ['Start', 'Second', 'Third', 'Fourth']
    class Fake(Index):
        def __init__(self, blobs):
            self.sections = {name:{name} for name in titles}
            self.rows = {name:dict(subject=name,predicate='ref',object='',
                         binding={'citations':[dict(physical=1,key=name)]},
                         evidence=[dict(quote=quote)])
                         for name,quote in zip(titles,['rule','Third','Fourth','end'])}
    monkeypatch.setattr(bounded,'Index',Fake)
    return bounded.Traversal({'passages.json':json.dumps({
        name:dict(page=1,refs=[name],heading=name) for name in titles}),
        'auto.json':json.dumps(dict(links=[['Start','Second',['relation']]]))})


def test_direction_and_depth(monkeypatch):
    t = example(monkeypatch)
    assert t.select('Start',False)['reachable']==['Second','Start']
    assert t.select('Second',False)['reachable']==['Second']
    c = t.select('Start',True)
    assert c['reachable']==['Second','Start','Third']
    assert c['paths']['Third']==[['Start','relation','Second'],['Second','printed third','Third']]


def test_omit_without_losing_seed(monkeypatch):
    from semantic_lifting import bounded
    t = example(monkeypatch)
    monkeypatch.setattr(bounded,'ROWS',1)
    a = t.select('Start',True)
    assert a['aliases']=={'C1':'Start'} and a['truncated']==2
    monkeypatch.setattr(bounded,'SIZE',a['size'])
    assert t.select('Start',True)['hard']==1
