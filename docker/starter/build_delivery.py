"""Export a clean committed source snapshot plus starter files, never local state."""
import argparse
import hashlib
import io
from pathlib import Path
import subprocess
import tarfile
import zipfile


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--source', type=Path, required=True, help='Reviewed Git checkout')
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    sha = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=args.source, text=True).strip()
    archive = subprocess.check_output(['git', 'archive', 'HEAD'], cwd=args.source)
    files = {}
    with tarfile.open(fileobj=io.BytesIO(archive)) as tar:
        for entry in tar:
            if not entry.isfile():
                continue
            path = Path(entry.name)
            if path.is_absolute() or '..' in path.parts:
                raise ValueError('Unsafe archive path')
            if (path.name in {'.env', 'harvey.local.yaml', 'auth.json', 'credentials.json'}
                    or path.suffix in {'.db', '.sqlite', '.sqlite3'}
                    or path.parts[0] in {'.git', '.venv', '.tools', '.cache', 'data', 'exports'}):
                raise ValueError(f'Private path in committed export: {path}')
            files[path.as_posix()] = tar.extractfile(entry).read()
    starter = Path(__file__).resolve().parent
    for p in starter.iterdir():
        if p.is_file() and (p.suffix in {'.py', '.md', '.yaml', '.cmd', '.command', '.dockerignore'} or p.name == 'Dockerfile'):
            files['docker/starter/' + p.name] = p.read_bytes()
    # Do not ship legacy agent-autostart recipes in the colleague's build kit.
    files.pop('Dockerfile', None)
    files.pop('docker-compose.yml', None)
    for relative in ('docs/local-llm/README.md', 'docs/INDEX.md', 'docs/modules/platform.md'):
        files[relative] = (starter.parents[1] / relative).read_bytes()
    files['tests/test_docker_starter.py'] = (starter.parents[1] / 'tests/test_docker_starter.py').read_bytes()
    files['Start.cmd'] = b'@echo off\r\ncall "%~dp0docker\\starter\\Start.cmd"\r\n'
    files['Start.command'] = b'#!/usr/bin/env bash\nset -euo pipefail\nexec bash "$(dirname -- "$0")/docker/starter/Start.command"\n'
    files['START_HERE_DOCKER_DE.md'] = (starter / 'README_DE.md').read_bytes()
    files['STARTER_BUILD_STATUS.txt'] = (
        f'Source commit: {sha}\nSource build kit only. No Docker image included.\n'
        'Docker build, container runtime and GPU/Maps behavior remain unverified.\n'
        'Local llama.cpp Brain provider is not implemented.\n').encode()
    checksums = ''.join(f'{hashlib.sha256(value).hexdigest()}  {name}\n'
                        for name, value in sorted(files.items()))
    files['SHA256SUMS.txt'] = checksums.encode()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(args.output, 'w', zipfile.ZIP_DEFLATED) as bundle:
        for name, content in sorted(files.items()):
            item = zipfile.ZipInfo('Siveron-Starter/' + name)
            item.compress_type = zipfile.ZIP_DEFLATED
            item.create_system = 3
            item.external_attr = (0o100755 if name.endswith('.command') else 0o100644) << 16
            bundle.writestr(item, content)
    digest = hashlib.sha256(args.output.read_bytes()).hexdigest()
    args.output.with_suffix(args.output.suffix + '.sha256').write_text(digest + '  ' + args.output.name + '\n')
    print(f'{args.output} ({args.output.stat().st_size} bytes, {len(files)} files)')


if __name__ == '__main__':
    main()
