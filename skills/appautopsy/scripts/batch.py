"""Create a batch, publish its report index, or compare saved evidence ledgers."""
import argparse
import datetime
import html
import json
import re
import uuid
from pathlib import Path


def begin(output, packages):
    targets = list(dict.fromkeys(packages))
    for package in targets:
        if not re.fullmatch(r'[A-Za-z][A-Za-z0-9_]*(?:\.[A-Za-z0-9_]+)*', package):
            raise ValueError(f'Invalid Android package: {package}')
    stamp = datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%SZ')
    run = output / f'{stamp}-{uuid.uuid4().hex[:12]}'
    run.mkdir(parents=True)
    for package in targets:
        (run / package).mkdir()
    (run / 'targets.json').write_text(json.dumps(targets, indent=2), encoding='utf-8')
    publish(run)
    return run


def publish(run):
    rows = []
    for package in json.loads((run / 'targets.json').read_text(encoding='utf-8')):
        folder = run / package
        if folder.resolve().parent != run.resolve():
            raise ValueError('Invalid target directory')
        complete = all((folder / name).is_file() for name in ('index.html', 'report.md', 'evidence-ledger.json'))
        reason = folder / 'unavailable.txt'
        status = 'Complete' if complete else reason.read_text(encoding='utf-8') if reason.exists() else 'Pending'
        label = html.escape(package)
        link = f'<a href="./{label}/index.html">{label}</a>' if complete else label
        rows.append(f'<li><strong>{link}</strong><p>{html.escape(status)}</p></li>')
    content = ('<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width">'
               '<title>AppAutopsy reports</title><style>body{max-width:64rem;margin:5vh auto;padding:1rem;'
               'background:#111827;color:#f1f5f9;font:1rem/1.6 system-ui}ul{padding:0}li{list-style:none;'
               'padding:1rem;margin:.6rem 0;background:#1e293b;border-radius:.6rem}a{color:#7dd3fc}</style>'
               '<h1>Application reports</h1><ul>' + ''.join(rows) + '</ul>')
    temp = run / f'.{uuid.uuid4().hex}.tmp'
    temp.write_text(content, encoding='utf-8')
    temp.replace(run / 'index.html')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    create = commands.add_parser('begin')
    create.add_argument('--out', type=Path, required=True)
    create.add_argument('packages', nargs='+')
    finish = commands.add_parser('publish')
    finish.add_argument('run', type=Path)
    args = parser.parse_args()
    if args.command == 'begin':
        print(begin(args.out, args.packages))
    else:
        publish(args.run)
