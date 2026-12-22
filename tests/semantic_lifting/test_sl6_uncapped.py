import json
from types import SimpleNamespace

import pytest

from scripts.sl6_uncapped import FREE, DISCOVER, ask, librarian, traversal


class Fake:
    def __init__(self):
        self.index = self
        self.sections = {str(i):{str(i)} for i in range(802)}

    def packet(self, aliases):
        return {k: 'é'*400 for k in aliases}


def test_no_delivery_ceiling():
    t = Fake()
    result = librarian(t,'0',list(t.sections))
    assert result['size']>500000 and len(result['aliases'])==802
    assert not result['hard']
    assert FREE.replace('Use distinct','Use at most 18 distinct')==DISCOVER
    assert librarian(t,'0',['0'])['hard']==1


def test_restore_order():
    t = Fake()
    old = dict(paths={'start':[], 'end':[]},reachable=['0','1','2'],truncated=1)
    t.select = lambda *_:old
    t.owners = dict(start={'2','1'},end={'0'})
    t.index.select = lambda *args:old if len(args)==2 else {'C1':'2'}
    assert traversal(t,'2','C',old)['aliases']=={'C1':'2','C2':'1','C3':'0'}


def test_large_audit_and_no_repeat(tmp_path):
    calls = []
    def extract(stage,**kwargs):
        calls.append(json.loads(kwargs['user_content']))
        return dict(parsed={'facts':[]})
    runner = SimpleNamespace(extract=extract)
    import scripts.sl6_uncapped as study
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(study,'U',tmp_path)
        for _ in range(2):
            ask(runner,tmp_path/'test','mechanics','prompt',{'quotes':'x'*500001})
        assert len(calls)==1
        with pytest.raises(ValueError,match='cache drift'):
            ask(runner,tmp_path/'test','mechanics','different',{})
