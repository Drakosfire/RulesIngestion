import pytest

from semantic_lifting.automatic_source import DISCOVER, LIFT, REVIEW
from semantic_lifting.transfer import paired_ask, RELATIONS, AUDIT
from scripts.sl5_score import card, adjudicate
from scripts.sl5_transfer import save


def test_pair():
    calls = []
    common = {}
    def call(prompt, packet):
        calls.append(prompt)
        return packet
    for arm in 'AB':
        ask = paired_ask(arm,call,common)
        assert ask(DISCOVER,1) == 1
        ask(LIFT,2)
        ask(REVIEW,3)
    assert calls == [DISCOVER,LIFT,REVIEW,RELATIONS,AUDIT]
    with pytest.raises(ValueError,match='mismatch'):
        ask(LIFT,4)


def sample(ref='C1'):
    return card({'reviewed':{'facts':[{'refs':[ref]}]}},{'C1':['a']},[1,2])


def test_split_and_coverage():
    r = dict(groups=[[[0],'accept',[1],False,''],[[0],'accept',[2],False,'']],
             forbidden=False,gaps={})
    c = adjudicate(sample(),r)
    assert c['references'] == c['complete'] == 1
    assert c['claims'] == c['hits'] == 2
    assert not adjudicate(sample(),dict(r,forbidden=True))['complete']
    with pytest.raises(ValueError,match='unsupported'):
        adjudicate(sample('missing'),r)
    with pytest.raises(ValueError,match='coverage'):
        adjudicate(sample(),dict(r,groups=r['groups'][:1]))
    with pytest.raises(ValueError,match='missing judgement'):
        adjudicate(sample(),dict(r,groups=[]))


def test_failure():
    c = adjudicate(card({}, {}, [1]),dict(groups=[],forbidden=False,gaps={'1':'discovery'}))
    assert c['complete'] == c['claims'] == 0
    assert c['discovery'] == 1


def test_seal(tmp_path):
    path = tmp_path/'sealed'
    save(path,1)
    save(path,1)
    with pytest.raises(ValueError,match='drift'):
        save(path,2)
