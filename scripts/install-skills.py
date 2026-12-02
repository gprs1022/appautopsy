#!/usr/bin/env python3
"""Copy portable AppAutopsy skills into a host's chosen skills directory."""
import argparse
import os
import platform
import shutil
import subprocess
import runpy
import tempfile
import sys
from pathlib import Path


def _enable_ansi():
    """Enable ANSI colors on Windows terminals when running interactively."""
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
    os_name = platform.system()
    py_ver = platform.python_version()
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
    print(_c('  AppAutopsy', '1;37') + _c('  |  Evidence-First App Intelligence & Reverse Engineering', '36'))
    print(_c(f'  OS: {os_name}  |  Python: {py_ver}  |  github.com/gprs1022/appautopsy', '90'))
    print(_c(line, '90'))


def _prompt_target(parser):
    """Interactive target picker when --target is omitted in a TTY."""
    home = Path.home()
    presets = [
        ('Current workspace (.agents/skills)', Path.cwd() / '.agents' / 'skills'),
        ('Antigravity global (~/.gemini/antigravity/skills)', home / '.gemini' / 'antigravity' / 'skills'),
        ('Claude Code global (~/.claude/skills)', home / '.claude' / 'skills'),
        ('Cursor global (~/.cursor/skills)', home / '.cursor' / 'skills'),
        ('Enter a custom path...', None),
    ]
    print()
    print(_c('Choose where to install the 4 AppAutopsy skills:', '1;37'))
    for idx, (label, path) in enumerate(presets, 1):
        suffix = _c(f' -> {path}', '90') if path else ''
        print(f'  {_c(str(idx), "33")}. {label}{suffix}')

    while True:
        try:
            choice = input(_c('\nSelect [1-5] (or q to cancel): ', '36')).strip()
        except (EOFError, KeyboardInterrupt):
            print('\nCancelled.')
            sys.exit(1)
        if choice.lower() in ('q', 'quit', 'exit'):
            print('Cancelled.')
            sys.exit(0)
        if choice.isdigit() and 1 <= int(choice) <= len(presets):
            _, chosen = presets[int(choice) - 1]
            if chosen is not None:
                return chosen
            raw = input(_c('Enter target directory path: ', '36')).strip().strip('"\'')
            if raw:
                return Path(raw)
        print(_c('Please enter a number from 1 to 5.', '31'))


def _confirm(prompt_text):
    try:
        ans = input(_c(f'{prompt_text} [y/N]: ', '33')).strip().lower()
    except (EOFError, KeyboardInterrupt):
        return False
    return ans in ('y', 'yes')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--target', type=Path,
                        help="IDE's skills directory; copied folders are placed directly inside it")
    parser.add_argument('--force', action='store_true', help='Overwrite bundled files, preserving other files')
    parser.add_argument('--dry-run', action='store_true', help='Preview without writing')
    args = parser.parse_args()

    interactive = sys.stdin.isatty() and sys.stdout.isatty()
    if args.target is None:
        if not interactive:
            parser.error('--target is required in non-interactive mode')
        _banner()
        args.target = _prompt_target(parser)
    elif interactive:
        _banner()

    source = Path(__file__).resolve().parent.parent / 'skills'
    target = args.target.expanduser().absolute()
    skills = sorted(p for p in source.iterdir() if (p / 'SKILL.md').is_file())
    aliases = {'ax': 'appautopsy', 'ax-d': 'appautopsy-discover',
               'ax-c': 'appautopsy-compare', 'ax-b': 'appautopsy-blueprint'}
    for alias in aliases:
        entry = target / alias
        if entry.is_symlink() or (entry.exists() and not entry.is_dir()):
            parser.error(f'Invalid alias destination: {entry}')
        if entry.exists():
            document = entry / 'SKILL.md'
            if document.is_symlink() or not document.is_file() or '<!-- AppAutopsy alias -->' not in document.read_text(encoding='utf-8'):
                parser.error(f'Alias already belongs to another skill: {entry}')
    if not skills:
        parser.error(f'No skills found in {source}')

    existing_any = False
    for skill in skills:
        destination = target / skill.name
        resolved = destination.resolve()
        if resolved == skill or source in resolved.parents or resolved in source.parents:
            parser.error('Target must be separate from the source skills directory')
        if destination.exists() and not destination.is_dir():
            parser.error(f'Not a directory: {destination}')
        if destination.exists():
            existing_any = True
        for item in [destination, *destination.parents]:
            if item.is_symlink():
                parser.error(f'Refusing symlink destination: {item}')
        if destination.exists():
            for item in destination.rglob('*'):
                if item.is_symlink():
                    parser.error(f'Refusing symlink destination: {item}')

    if existing_any and not args.force:
        if interactive and not args.dry_run:
            print(_c(f'\nExisting skill folders found in: {target}', '33'))
            if _confirm('Overwrite bundled skill files? (your local extra files will be kept)'):
                args.force = True
            else:
                parser.error(f'Already exists in {target}; re-run with --force to overwrite bundled files')
        else:
            first_existing = next(target / s.name for s in skills if (target / s.name).exists())
            parser.error(f'Already exists: {first_existing}; use --force to overwrite bundled files')

    mode_label = _c('[DRY RUN]', '33') if args.dry_run else _c('[INSTALL]', '32')
    print(f'\n{mode_label} Target: {_c(str(target), "1;37")}\n')

    for skill in skills:
        destination = target / skill.name
        tag = _c('PREVIEW', '33') if args.dry_run else (_c('UPDATE ', '36') if destination.exists() else _c('NEW    ', '32'))
        print(f'  [{tag}] {skill.name:<22} -> {destination}')

    if args.dry_run:
        print(_c('\nDry run complete. No files were modified.', '33'))
        return

    target.mkdir(parents=True, exist_ok=True)
    if interactive:
        readiness = runpy.run_path(str(Path(__file__).with_name('doctor.py')))['readiness']
        for label, status in readiness().items():
            print(f'{label}: {status}')
    for skill in skills:
        shutil.copytree(skill, target / skill.name, dirs_exist_ok=args.force)
    for alias, name in aliases.items():
        directory = target / alias
        directory.mkdir(exist_ok=True)
        (directory / 'SKILL.md').write_text(
            f'---\nname: {alias}\ndescription: Run the {name} workflow with the supplied targets.\n---\n'
            f'<!-- AppAutopsy alias -->\nRead ../{name}/SKILL.md relative to this file and apply '
            f'its instructions with all supplied arguments. Resolve resources relative to {name}.\n',
            encoding='utf-8')

    if interactive:
        if shutil.which('jadx'):
            print(_c(f'\n[OK] jadx CLI found: {shutil.which("jadx")}', '32'))
        else:
            try:
                ans = input(_c('\njadx CLI not found on PATH (needed for full APK .java export). Install jadx now? [Y/n] ', '33')).strip().lower()
                if ans in ('', 'y', 'yes'):
                    jadx_cmd = None
                    if os.name == 'nt' and shutil.which('winget'):
                        jadx_cmd = [shutil.which('winget'), 'install', 'Skylot.jadx', '--accept-package-agreements', '--accept-source-agreements']
                    elif platform.system() == 'Darwin' and shutil.which('brew'):
                        jadx_cmd = [shutil.which('brew'), 'install', 'jadx']
                    elif shutil.which('apt-get'):
                        jadx_cmd = ['sudo', 'apt-get', 'install', '-y', 'jadx']
                    if jadx_cmd:
                        res = subprocess.run(jadx_cmd)
                        print(_c('[OK] jadx installed. Reopen terminal if PATH was updated.', '32') if res.returncode == 0
                              else _c('[INFO] jadx install did not complete; install manually: winget install Skylot.jadx / brew install jadx', '33'))
                    else:
                        print(_c('[INFO] Install jadx manually: winget install Skylot.jadx (Windows) or brew install jadx (macOS).', '33'))
            except (OSError, EOFError, KeyboardInterrupt) as exc:
                print(f'jadx setup skipped or interrupted: {exc}')

    if interactive and shutil.which('npx'):
        try:
            answer = input('Install/update REA and review upstream host configuration changes? [Y/n] ').strip().lower()
            if answer in ('', 'y', 'yes'):
                command = [shutil.which('npx'), 'rea-agents@latest', 'setup']
                environment = os.environ.copy()
                jar = Path.home() / '.local/share/rea/android/jadx-headless-mcp-0.8.0-all.jar'
                if jar.is_file():
                    environment.setdefault('REA_JADX_MCP_JAR', str(jar))
                if os.name == 'nt' and os.environ.get('LOCALAPPDATA'):
                    runtime = Path(os.environ['LOCALAPPDATA']) / 'AppAutopsy/rea-runtime/node_modules/node/bin/node.exe'
                    npx_cli = Path(command[0]).parent / 'node_modules/npm/bin/npx-cli.js'
                    if runtime.is_file() and npx_cli.is_file():
                        environment['PATH'] = str(runtime.parent) + os.pathsep + environment.get('PATH', '')
                        command = [str(runtime), str(npx_cli), 'rea-agents@latest', 'setup']
                with tempfile.TemporaryDirectory(prefix='appautopsy-setup-') as directory:
                    result = subprocess.run(command, cwd=directory, env=environment)
                print('Restart the host and check REA connectivity.' if result.returncode == 0
                      else 'REA setup did not complete. Local skills are installed.')
        except (OSError, EOFError, KeyboardInterrupt) as exc:
            print(f'REA setup skipped or interrupted: {exc}')

    print()
    print(_c('=' * 66, '32'))
    print(_c('  [OK] AppAutopsy Installed Successfully!', '1;32'))
    print(_c('  Skills:   ', '1;37') + _c('appautopsy, appautopsy-discover, appautopsy-compare, appautopsy-blueprint', '36'))
    print(_c('  Commands: ', '1;37') + _c('/ax (analyze)  /ax-d (discover)  /ax-c (compare)  /ax-b (blueprint)', '35'))
    print(_c('  Doctor:   ', '1;37') + _c('python doctor appautopsy', '33'))
    print(_c('  Next:     ', '1;37') + _c('Reload your IDE agent session and ask it to list AppAutopsy skills.', '90'))
    print(_c('=' * 66, '32'))


if __name__ == '__main__':
    main()
