"""Report tool availability for AppAutopsy workflows."""
import argparse
import json
import os
import platform
import runpy
import shutil
import subprocess
import sys
from pathlib import Path


def _enable_ansi():
    if not sys.stdout.isatty():
        return False
    if os.name == 'nt':
        try:
            import ctypes
            kernel32 = ctypes.windll.kernel32
            handle = kernel32.GetStdHandle(-11)
            mode = ctypes.c_ulong()
            if kernel32.GetConsoleMode(handle, ctypes.byref(mode)):
                kernel32.SetConsoleMode(handle, mode.value | 0x0004)
        except Exception:
            pass
    return True


USE_COLOR = _enable_ansi()


def _c(text, code):
    return f'\033[{code}m{text}\033[0m' if USE_COLOR else text


def _banner():
    logo = [
        r"    ___                 ___         __",
        r"   /   |  ____  ____   /   | __  __/ /_____  ____  _______  __",
        r"  / /| | / __ \/ __ \ / /| |/ / / / __/ __ \/ __ \/ ___/ / / /",
        r" / ___ |/ /_/ / /_/ // ___ / /_/ / /_/ /_/ / /_/ (__  ) /_/ /",
        r"/_/  |_/ .___/ .___//_/  |_\__,_/\__/\____/ .___/____/\__, /",
        r"      /_/   /_/                          /_/         /____/",
    ]
    colors = ['1;36', '36', '36', '35', '35', '90']
    line = '=' * 66
    print()
    print(_c(line, '90'))
    for row, color in zip(logo, colors):
        print(_c(row, color))
    print()
    print(_c('  AppAutopsy Doctor', '1;37') + _c('  |  Environment & Toolchain Diagnostics', '36'))
    print(_c(f'  OS: {platform.system()}  |  Python: {platform.python_version()}', '90'))
    print(_c(line, '90'))
    print()


def _classify(status):
    low = str(status).lower()
    if any(tok in low for tok in ('missing', 'unavailable', 'unsupported', 'failed', 'unreadable', 'no matching')):
        return 'MISS', '31'
    if any(tok in low for tok in ('unknown', 'none listed', 'verify through')):
        return 'WARN', '33'
    return 'OK  ', '32'


def readiness(config=None):
    rows = {'Python 3.8+': sys.version.split()[0] if sys.version_info >= (3, 8) else 'unsupported'}
    for tool in ('git', 'node', 'npm', 'npx', 'java', 'javac', 'jadx', 'adb', 'rea'):
        rows[tool] = shutil.which(tool) or 'missing from PATH'
    rows['jadx CLI'] = shutil.which('jadx') or 'missing from PATH (optional; for full decompiled/ export)'
    if shutil.which('adb'):
        try:
            check = subprocess.run(['adb', 'devices', '-l'], capture_output=True, text=True, timeout=8)
            rows['Android devices'] = ', '.join(check.stdout.splitlines()[1:]) or 'none listed'
            if check.returncode:
                rows['Android devices'] = 'query failed'
        except (OSError, subprocess.TimeoutExpired):
            rows['Android devices'] = 'query unavailable'
    rows['REA MCP'] = 'unknown (use --mcp-config with a host JSON config)'
    if config:
        try:
            servers = json.loads(config.read_text(encoding='utf-8-sig'))['mcpServers']
            matched = any(name.lower() == 'rea' or 'rea-agents' in str(spec.get('args', []))
                          for name, spec in servers.items())
            rows['REA MCP'] = 'registered' if matched else 'no matching registration'
        except (KeyError, ValueError, OSError, AttributeError, TypeError):
            rows['REA MCP'] = 'unreadable or unsupported config'
    rows['Provider and connection'] = 'verify through the active IDE session'
    adapter = Path(__file__).resolve().parents[1] / 'skills/appautopsy/scripts/android-evidence.py'
    try:
        command = runpy.run_path(str(adapter))['rea_command']()
        env = os.environ.copy()
        jar = Path.home() / '.local/share/rea/android/jadx-headless-mcp-0.8.0-all.jar'
        if jar.is_file():
            env.setdefault('REA_JADX_MCP_JAR', str(jar))
        probe = subprocess.run(command + ['doctor', '--provider', 'jadx', '--client', 'codex', '--json'],
                               capture_output=True, text=True, encoding='utf-8', timeout=30, env=env)
        checks = json.loads(probe.stdout)['scope_checks']
        rows['REA executable'] = ' '.join(command)
        if rows.get('rea') == 'missing from PATH':
            rows['rea'] = f'managed ({command[-1]})'
        for check in checks:
            rows['REA ' + check['name']] = 'ready' if check['ok'] else check.get('classification', 'unavailable')
        if rows.get('jadx') == 'missing from PATH' and (jar.is_file() or rows.get('REA jadx') == 'ready'):
            rows['jadx'] = f'managed ({jar})' if jar.is_file() else 'ready via REA jadx'
        if rows.get('REA MCP') == 'registered' and rows.get('REA jadx') == 'ready':
            rows['Provider and connection'] = 'ready (REA MCP registered, jadx ready)'
    except (OSError, RuntimeError, subprocess.TimeoutExpired, ValueError, KeyError):
        rows['REA provider probe'] = 'unavailable'
    return rows


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('product', nargs='?', choices=['appautopsy'])
    parser.add_argument('--mcp-config', type=Path)
    parser.add_argument('--json', action='store_true', help='Output diagnostics as JSON')
    args = parser.parse_args()
    rows = readiness(args.mcp_config)
    if args.json:
        print(json.dumps(rows, indent=2))
        sys.exit(0)

    _banner()
    counts = {'OK  ': 0, 'WARN': 0, 'MISS': 0}
    for label, status in rows.items():
        badge, color = _classify(status)
        counts[badge] += 1
        print(f'  [{_c(badge, color)}] {label:<24} {_c(str(status), "90" if badge == "OK  " else color)}')

    print()
    print(_c('=' * 66, '90'))
    summary = (
        f"  Summary: {_c(str(counts['OK  ']) + ' ready', '1;32')}  |  "
        f"{_c(str(counts['WARN']) + ' info/warn', '33')}  |  "
        f"{_c(str(counts['MISS']) + ' missing', '31' if counts['MISS'] else '90')}"
    )
    print(summary)
    if counts['MISS']:
        print(_c('  Tip: Run "python install appautopsy" to configure missing tools or REA.', '33'))
    print(_c('=' * 66, '90'))
