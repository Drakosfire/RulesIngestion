from types import SimpleNamespace
from semantic_lifting.roles import Roles,Request


def index():
    items = {'s':'Veil','g':'Veil','l':'Special Senses','a':'Spell Descriptions','b':'Rules Glossary'}
    def record(pred,obj,*quotes):
        return dict(subject='Rules Glossary',predicate=pred,object=obj,
                    evidence=[dict(quote=q) for q in quotes])
    reg = SimpleNamespace(items={k:dict(text=v) for k,v in items.items()},
        titles={'veil':['s','g']},paths={'s':['a'],'g':['b'],'l':[]},held={},
        candidates={'s':{'level','grant'},'g':{'effect'},'l':{'list'}},
        records=dict(level=record('is','spell','Level 3 Illusion'),
                     grant=record('grants','Veil','A willing creature gains Veil.'),
                     effect=record('allows','sight','If you have Veil you see through smoke.'),
                     list=record('defines','Veil','Rules Glossary defines these senses','Veil')))
    return Roles(reg)


def test_role_and_relationship():
    r = index()
    assert r.resolve(Request('Veil'))['status']=='ambiguous'
    assert r.resolve(Request('Veil','spell'))['destination']=='s'
    assert r.resolve(Request('Veil','definition'))['destination']=='g'
    assert r.resolve(Request('Veil','unsupported'))['status']=='unresolved'
    request = Request('Veil','sense','s','grants')
    result = r.resolve(request)
    assert (result['destination'],result['witnesses'],result['role_support'])==('g',['grant'],['list'])
    for missing in ['s','g','grant','level','effect','list','l','b']:
        assert r.resolve(request,[missing])['status']=='unresolved'
    assert r.resolve(Request('Veil','spell','g','grants'))['status']=='unresolved'


def test_a_mention_does_not_establish_grant():
    r = index()
    request = Request('Veil','sense','s','grants')
    r.reg.records['grant']['evidence'][0]['quote']='The name of this spell is Veil.'
    assert r.resolve(request)['status']=='unresolved'


def test_role_collision_stays_open():
    r = index()
    r.reg.titles['veil'].append('second')
    r.types['second'] = {'spell':['another']}
    assert r.resolve(Request('Veil','spell'))['status']=='ambiguous'
