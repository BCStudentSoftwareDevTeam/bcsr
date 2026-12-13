import pytest

from app.loadConfig import load_config


@pytest.mark.unit
@pytest.mark.parametrize(('options', 'override', 'expected'), [
    ({}, 'override.yaml', 'app/config.yaml'),
    ({'filename': 'explicit.yaml'}, 'override.yaml', 'explicit.yaml'),
    ({'filename': 'explicit.yaml', 'env_var': 'BCSR_SECRET_CONFIG'}, 'override.yaml', 'override.yaml'),
    ({'filename': 'explicit.yaml', 'env_var': 'BCSR_SECRET_CONFIG'}, None, 'explicit.yaml'),
    ({'filename': 'explicit.yaml', 'env_var': 'BCSR_SECRET_CONFIG'}, 'missing.yaml', None),
], ids=['default', 'explicit', 'override', 'fallback', 'missing-override'])
def test_load_config(tmp_path, monkeypatch, options, override, expected):
    monkeypatch.chdir(tmp_path)
    (tmp_path / 'app').mkdir()
    for filename in ('app/config.yaml', 'explicit.yaml', 'override.yaml'):
        (tmp_path / filename).write_text(f'source: {filename}\n', encoding='utf-8')

    if override is None:
        monkeypatch.delenv('BCSR_SECRET_CONFIG')
    else:
        monkeypatch.setenv('BCSR_SECRET_CONFIG', override)

    if expected is None:
        with pytest.raises(FileNotFoundError, match='missing.yaml'):
            load_config(**options)
    else:
        assert load_config(**options) == {'source': expected}
