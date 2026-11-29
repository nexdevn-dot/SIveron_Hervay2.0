"""Container bootstrap contracts, without a Docker daemon or live services."""
import importlib.util
import os
from pathlib import Path
import shutil

import pytest
import yaml

from harvey.state import StateManager

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('docker_starter_bootstrap', ROOT / 'docker/starter/bootstrap.py')
bootstrap = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bootstrap)


def layout(tmp_path):
    root, state = tmp_path / 'app', tmp_path / 'state'
    (root / 'config').mkdir(parents=True)
    (root / 'default-skills').mkdir()
    shutil.copyfile(ROOT / 'config/development.yaml', root / 'config/development.yaml')
    return root, state


@pytest.mark.skipif(os.name == 'nt', reason='Bootstrap runs inside a Linux container; requires POSIX symlinks and modes')
@pytest.mark.asyncio
async def test_fresh_starter_is_neutral_and_restart_preserves_private_state(tmp_path):
    root, state = layout(tmp_path)
    bootstrap.prepare_files(root, state)
    await bootstrap.initialize_database(state)
    config = yaml.safe_load((state / 'harvey.local.yaml').read_text())
    assert config['channels']['email']['enabled'] is False
    assert config['channels']['email']['max_daily_sends'] == 0
    assert config['channels']['email']['require_approval'] is True
    assert config['channels']['linkedin']['enabled'] is False
    sm = StateManager(str(state / 'data/harvey.db'))
    assert await sm.get_setting('sending_paused')
    assert not await sm.confirmed_signal_codes()
    (state / '.env').write_text('# private user content\n')
    (state / 'skills' / 'custom.md').write_text('Synthetic knowledge')
    await sm.set_setting('starter_test_marker', 'retained')
    bootstrap.prepare_files(root, state)
    await bootstrap.initialize_database(state)
    assert (state / '.env').read_text() == '# private user content\n'
    assert (state / 'skills/custom.md').read_text() == 'Synthetic knowledge'
    assert await sm.get_setting('starter_test_marker') == 'retained'
    assert (root / 'data').resolve() == (state / 'data').resolve()
    assert (state / 'harvey.local.yaml').stat().st_mode & 0o777 == 0o600


@pytest.mark.skipif(os.name == 'nt', reason='Bootstrap runs inside a Linux container; requires POSIX symlinks')
def test_refuses_to_overwrite_existing_app_path(tmp_path):
    root, state = layout(tmp_path)
    (root / 'data').mkdir()
    (root / 'data/keep.txt').write_text('preserve')
    with pytest.raises(RuntimeError, match='Refusing to replace'):
        bootstrap.prepare_files(root, state)
    assert (root / 'data/keep.txt').read_text() == 'preserve'


def test_compose_is_local_and_has_no_host_credentials():
    service = yaml.safe_load((ROOT / 'docker/starter/compose.yaml').read_text())['services']['dashboard']
    assert service['ports'] == ['127.0.0.1:5555:5555']
    assert service['volumes'] == ['workspace:/state']
    assert not service.get('env_file')
    assert not service.get('privileged')
