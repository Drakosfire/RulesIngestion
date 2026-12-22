from copy import deepcopy
import hashlib

import pytest

from semantic_lifting.occurrences import Registry, verified


def fixture():
    source = dict(book='sample',version='edition',export='snapshot')
    items = {}
    paths = {}
    def add(k,text,heading=None,page=1,prior=None):
        paths[k] = [heading] if heading else []
        items[k] = dict(page=page,text=text,kind='text' if heading else 'section_header',
                        headings=paths[k],held=False,printed=None,span=[20 if prior else 0,(20 if prior else 0)+len(text)],
                        continuations=[prior] if prior else [])
    add('h','Entry')
    add('p@0','If you','h')
    add('p@1','or an ally','h',2,'p@0')
    add('q','More','h',2)
    add('next','Neighbor',page=2)
    add('r','unrelated','next',2)
    add('a','Repeated')
    add('b','Repeated',page=2)
    add('s','other','a')
    rows,refs,passages = {},{},{}
    for k in ('p@0','p@1','q','r','s'):
        item = items[k]
        quote = item['text']
        c = dict(source=source,key=k,physical=item['page'],chars=[0,len(quote)],
                 sha256=hashlib.sha256(quote.encode()).hexdigest())
        rows[k] = dict(subject='Unknown',predicate='has',object=quote,rejection=None,
                       evidence=[dict(quote=quote)],binding=dict(citations=[c]))
        refs[k] = [k]
        passages[k] = dict(page=item['page'],refs=[k])
    return (dict(source=source,items=items),rows,dict(nodes=refs),passages,
            dict(paths=paths,uncertain=[]))


def test_continuation_preserves_subject_and_neighbors():
    args = fixture()
    original = deepcopy(args[1])
    reg = Registry(*args)
    data,trace = reg.assemble('Entry',['Repeated'])
    assert len(data['claims'])==3
    assert trace['held']=={'Repeated':['a','b']}
    assert data['claims']['C2']['quotes']==['Entry','If you','or an ally']
    assert data['claims']['C2']['claim'][0]=='Unknown'
    assert trace['aliases']['C2']['continuation']==[('p@0','p@1')]
    assert args[1]==original


def test_conflicting_and_uncertain_held():
    idx,rows,graph,passages,structure = fixture()
    structure['uncertain']=['q']
    for name in ['evidence','binding']:
        if name=='evidence':
            rows['s'][name]+=rows['r'][name]
        else:
            rows['s'][name]['citations']+=rows['r'][name]['citations']
    graph['nodes']['s'].append('r')
    reg = Registry(idx,rows,graph,passages,structure)
    assert set(reg.held)=={'s','q'}
    assert reg.held['s']['alternatives']==['a','next']


@pytest.mark.parametrize('field,value',[('source',{}),('physical',7),('sha256','bad'),('chars',[0,2])])
def test_binding_rejects_drift(field,value):
    idx,rows,*_ = fixture()
    c = rows['q']['binding']['citations'][0]
    c[field] = value
    with pytest.raises(ValueError):
        verified(idx,c,'More')


def test_overlapping_offsets_do_not_create_a_join():
    args = fixture()
    args[0]['items']['p@1']['span'] = [3,13]
    reg = Registry(*args)
    assert not reg.continuations
