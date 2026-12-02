"""Collect fingerprinted Android APK inventory and static REA evidence for one selected package."""
import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
from pathlib import Path, PurePosixPath


def rea_command():
    if shutil.which('rea'):
        return [shutil.which('rea')]
    if os.name == 'nt' and os.environ.get('LOCALAPPDATA'):
        root = Path(os.environ['LOCALAPPDATA']) / 'AppAutopsy/rea-runtime/node_modules'
        node, script = root / 'node/bin/node.exe', root / 'rea-agents/scripts/rea.mjs'
        if node.is_file() and script.is_file():
            return [str(node), str(script)]
    raise RuntimeError('REA CLI unavailable. Use the registered MCP provider in the IDE.')


def fingerprint(path):
    digest = hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            digest.update(block)
    return digest.hexdigest()


def collect(package, output, device=None):
    if not re.fullmatch(r'[A-Za-z][A-Za-z0-9_]*(?:\.[A-Za-z0-9_]+)*', package):
        raise ValueError('Invalid Android package')
    output.mkdir(parents=True, exist_ok=False)
    adb = ['adb'] + (['-s', device] if device else [])
    listed = subprocess.check_output(adb + ['shell', 'pm', 'path', package], timeout=30, text=True)
    artifacts = []
    for line in listed.splitlines():
        if not line.startswith('package:'):
            continue
        source = PurePosixPath(line[8:].strip())
        if source.parts[:3] != ('/', 'data', 'app') or '..' in source.parts or source.suffix != '.apk':
            continue
        path = output / source.name
        if path.exists():
            raise ValueError(f'Conflicting APK names: {path.name}')
        subprocess.run(adb + ['pull', str(source), str(path)], check=True, timeout=300, stdout=subprocess.DEVNULL)
        artifacts.append({'file': path.name, 'sha256': fingerprint(path), 'source_ref': str(source)})
    if not artifacts:
        raise ValueError('No accessible installed application APK paths')
    (output / 'artifacts.json').write_text(json.dumps(artifacts, indent=2), encoding='utf-8')
    base = output / 'base.apk'
    if not base.is_file():
        raise ValueError('Base APK missing; see artifacts.json')
    env = os.environ.copy()
    jar = Path.home() / '.local/share/rea/android/jadx-headless-mcp-0.8.0-all.jar'
    if jar.is_file():
        env.setdefault('REA_JADX_MCP_JAR', str(jar))
    command = rea_command() + ['inspect-android-package', str(base.resolve()), '--json']
    inspect = subprocess.run(command, env=env, capture_output=True, text=True, encoding='utf-8',
                             errors='replace', timeout=240)
    if inspect.returncode:
        raise RuntimeError(inspect.stderr.strip() or 'REA package inspection failed')
    evidence = json.loads(inspect.stdout)
    (output / 'rea-package.json').write_text(json.dumps(evidence, ensure_ascii=False, indent=2), encoding='utf-8')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('package')
    parser.add_argument('--out', type=Path, required=True, help='Fresh, local artifact directory')
    parser.add_argument('--device')
    args = parser.parse_args()
    collect(args.package, args.out, args.device)
