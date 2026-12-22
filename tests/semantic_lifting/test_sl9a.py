import pytest
from scripts.sl9a import CAP, dispatch, used, write, exposure, read, DOC


def test_cap(tmp_path):
    write(tmp_path/'a.hold',dict(reserve=CAP))
    assert used(tmp_path)==CAP
    route=next(iter(read(DOC/'sl9a-routes.json').values()))
    assert dispatch(tmp_path,'b','m','high',route,'x',{}) is None
    assert not (tmp_path/'b.hold').exists()
    write(tmp_path/'a.json',dict(charge=None))
    assert used(tmp_path)==CAP
    write(tmp_path/'b.hold',dict(reserve=1))
    write(tmp_path/'b.json',dict(charge=2))
    with pytest.raises(ValueError):
        used(tmp_path)


def test_profile():
    routes=read(DOC/'sl9a-routes.json')
    assert len(routes)==10 and sum(len(r[-1]) for r in routes.values())==13
    assert all(0<exposure(r)<=CAP for r in routes.values())


def test_remaining_money_only():
    from scripts.sl9a import funding
    route=next(iter(read(DOC/'sl9a-routes.json').values()))
    assert funding(route,{},1)==(0,None)
    reserve,limit=funding(route,{},100_000_000)
    assert reserve<=100_000_000 and 0<limit<route[2]
    assert funding(route,{},CAP)[1] is None
