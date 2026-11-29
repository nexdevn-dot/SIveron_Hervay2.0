"""Initialize only private container state; never start the sales heartbeat by default."""
import asyncio
import os
from pathlib import Path
import shutil
import sys


def prepare_files(root: Path, state: Path):
    state.mkdir(parents=True, exist_ok=True)
    for name in ('data', 'home'):
        (state / name).mkdir(exist_ok=True)
    config = state / 'harvey.local.yaml'
    if not config.exists():
        shutil.copyfile(root / 'config/development.yaml', config)
    env = state / '.env'
    if not env.exists():
        env.write_text('# Private container integration settings; never distribute.\n')
    if not (state / 'skills').exists():
        shutil.copytree(root / 'default-skills', state / 'skills')
    for name in ('harvey.local.yaml', '.env', 'data', 'skills'):
        link = root / name
        target = state / name
        if link.is_symlink():
            if link.resolve() != target.resolve():
                raise RuntimeError(f'Unexpected existing path: {name}')
        elif link.exists():
            raise RuntimeError(f'Refusing to replace existing path: {name}')
        else:
            link.symlink_to(target, target_is_directory=target.is_dir())
    for path in (config, env):
        path.chmod(0o600)
    (state / 'home').chmod(0o700)


async def initialize_database(state: Path):
    from harvey.signals import seed_signal_catalog
    from harvey.state import StateManager
    path = state / 'data/harvey.db'
    fresh = not path.exists()
    sm = StateManager(str(path))
    await sm.init_db()
    await seed_signal_catalog(sm)
    if fresh:
        await sm.set_setting('sending_paused', 'Neutral Docker starter environment')


def main():
    os.umask(0o077)
    root, state = Path('/app'), Path('/state')
    prepare_files(root, state)
    asyncio.run(initialize_database(state))
    os.chdir(root)
    args = sys.argv[1:] or ['dashboard', '--host', '0.0.0.0', '--port', '5555']
    os.execv(sys.executable, [sys.executable, '-m', 'harvey', *args])


if __name__ == '__main__':
    main()
