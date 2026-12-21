import hashlib
import json

import pytest

from mechanical_definitions import Definition, preview, read, verify_source


@pytest.fixture
def sample():
    def group(cite, **fields):
        return dict(cite=cite, fields=fields)

    return dict(version='companion.v1', book='workshop', pdf_sha256='0'*64,
                pdf_page=1, printed_page=1,
                regions={k: dict(owner=k, box=[0, 0, 10, 10], pixels='1'*64)
                         for k in ('build', 'drone')},
                inputs=dict(power=dict(cite='drone', minimum=1, maximum=5)),
                ability=dict(cost=group('build', parts=2)),
                creature=dict(core=group('drone', charge=dict(ref='power', scale=2))),
                choice='mode', choice_cite='build',
                variants=dict(scan=group('drone', radius=4), lift=group('drone', load=2)),
                link=dict(cite='build', origin='build', companion='drone', count=1,
                          controller='independent', initiative='separate', turn='independent',
                          duration=3, unit='minute', sustain='none', end_stat='charge',
                          at_or_below=0, ends_with_origin=False))


def test_preview(sample, tmp_path):
    data = json.dumps(sample).encode()
    digest = hashlib.sha256(data).hexdigest()
    d = read(data, expected_digest=digest)
    result = preview(d, dict(power=4, mode='scan'))
    assert result['creature']['core']['charge'] == 8
    assert result['variant'] == {'scan': {'radius': 4}}
    with pytest.raises(ValueError):
        read(data+b' ', expected_digest=digest)
    path = tmp_path / 'changed.pdf'
    path.write_bytes(b'changed')
    with pytest.raises(ValueError, match='source changed'):
        verify_source(d, path)
    data = b'{"a":1,"a":2}'
    with pytest.raises(ValueError, match='duplicate'):
        read(data, expected_digest=hashlib.sha256(data).hexdigest())


@pytest.mark.parametrize('path,value', [
    ('version', 'other'), ('link.cite', 'drone'), ('link.companion', 'other'),
    ('link.end_stat', 'missing'), ('ability.cost.cite', 'missing'),
    ('creature.core.fields.charge.divisor', 0), ('creature.core.fields.charge.ref', 'other'),
    ('creature.core.fields.charge.scale', 99999), ('link.count', True),
    ('variants.scan.fields.radius', 'run()'), ('link.execute', 'code'),
    ('inputs.power.maximum', 0), ('regions.build.box', [0, 0, 0, 1])])
def test_invalid(sample, path, value):
    node = sample
    *parents, key = path.split('.')
    for parent in parents:
        node = node[parent]
    node[key] = value
    with pytest.raises(ValueError):
        Definition.model_validate(sample)
