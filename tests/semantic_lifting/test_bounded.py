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
