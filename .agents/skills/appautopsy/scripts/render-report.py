#!/usr/bin/env python3
"""Render an AppAutopsy evidence-ledger.json + Markdown report into an interactive localhost dashboard."""
import argparse
import functools
import http.server
import json
import re
import socketserver
import webbrowser
from pathlib import Path


def _safe_json_for_script(obj):
    return json.dumps(obj, ensure_ascii=False).replace('</', '<\\/')


def _find_template():
    root = Path(__file__).resolve().parent.parent
    candidates = [
        root / 'templates' / 'web' / 'report-dashboard.html',
        root / 'skills' / 'appautopsy' / 'templates' / 'web' / 'report-dashboard.html',
    ]
    for path in candidates:
        if path.is_file():
            return path
    raise FileNotFoundError('Could not locate report-dashboard.html template')


def validate_evidence(ledger, markdown):
    ids = set()
    for entry in ledger.get('evidence', []):
        key = entry.get('id')
        if not isinstance(key, str) or not key.strip() or key in ids:
            raise ValueError(f'Missing or duplicate evidence ID: {key}')
        if entry.get('status') not in ('observed', 'inferred', 'unknown'):
            raise ValueError(f'{key}: invalid status')
        if entry.get('confidence') not in ('high', 'medium', 'low'):
            raise ValueError(f'{key}: invalid confidence')
        if not all(isinstance(entry.get(k), str) and entry[k].strip() for k in ('source_ref', 'limitation')):
            raise ValueError(f'{key}: source_ref and limitation required')
        ids.add(key)
    refs = set(re.findall(r'\[(EV-[\w.-]+)\]', markdown + json.dumps(ledger.get('diagrams', {}))))
    rows = list(ledger.get('feature_matrix', [])) + list(ledger.get('blueprint', {}).get('mvp_items', []))
    for row in rows:
        if not row.get('evidence_ids'):
            raise ValueError('Matrix rows and MVP decisions require evidence_ids')
        refs.update(row['evidence_ids'])
    for app in ledger.get('apps', []):
        for theme in app.get('review_pain_points', []):
            refs.add(theme.get('evidence_id', ''))
    if refs - ids:
        raise ValueError(f'Unresolved evidence references: {sorted(refs - ids)}')


def render_dashboard(ledger_path, out_dir, md_path=None, template_path=None, strict=False):
    """Render index.html from evidence-ledger.json and optional report.md."""
    ledger = json.loads(Path(ledger_path).read_text(encoding='utf-8'))
    md_text = Path(md_path).read_text(encoding='utf-8') if md_path and Path(md_path).is_file() else ''
    if strict:
        validate_evidence(ledger, md_text)
    tpl = Path(template_path) if template_path else _find_template()
    html = tpl.read_text(encoding='utf-8')
    for library in ('chart', 'mermaid'):
        marker = f'<!-- offline:{library} -->'
        if marker in html:
            vendor = tpl.parent / 'vendor'
            if not vendor.is_dir():
                vendor = Path(__file__).resolve().parent.parent / 'skills/appautopsy/templates/web/vendor'
            distribution = (vendor / f'{library}.js').read_text(encoding='utf-8')
            notice = (vendor / f'{library}.LICENSE').read_text(encoding='utf-8')
            distribution = re.sub(r'</script', lambda m: r'<\/script', distribution, flags=re.I)
            html = html.replace(marker, f'<script>/*{notice}*/\n{distribution}\n</script>', 1)

    html = html.replace('/*__APPAUTOPSY_DATA__*/{}', _safe_json_for_script(ledger), 1)
    html = html.replace('/*__APPAUTOPSY_MD__*/""', _safe_json_for_script(md_text), 1)

    out_path = Path(out_dir)
    out_path.mkdir(parents=True, exist_ok=True)
    index_file = out_path / 'index.html'
    index_file.write_text(html, encoding='utf-8')

    if md_text and not (out_path / 'report.md').exists():
        (out_path / 'report.md').write_text(md_text, encoding='utf-8')
    return index_file


class _QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        pass


def start_server(directory, port=0):
    """Start a local HTTP server bound to 127.0.0.1 and return (server, url)."""
    handler = functools.partial(_QuietHandler, directory=str(directory))
    socketserver.TCPServer.allow_reuse_address = True
    server = http.server.ThreadingHTTPServer(('127.0.0.1', port), handler)
    actual_port = server.server_address[1]
    return server, f'http://127.0.0.1:{actual_port}/index.html'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--ledger', type=Path, required=True, help='Path to evidence-ledger.json')
    parser.add_argument('--md', type=Path, help='Optional companion report.md path')
    parser.add_argument('--out', type=Path, required=True, help='Output directory for index.html')
    parser.add_argument('--port', type=int, default=0, help='Localhost port (default: auto)')
    parser.add_argument('--render-only', action='store_true', help='Generate index.html without starting server')
    parser.add_argument('--strict', action='store_true', help='Require valid evidence metadata and references')
    parser.add_argument('--no-open', action='store_true', help='Start server without opening browser')
    args = parser.parse_args()

    index_file = render_dashboard(args.ledger, args.out, md_path=args.md, strict=args.strict)
    print(f'Rendered dashboard: {index_file}')
    if args.render_only:
        return

    server, url = start_server(args.out, port=args.port)
    print(f'Serving AppAutopsy dashboard at: {url}')
    print('Press Ctrl+C to stop the server.')
    if not args.no_open:
        webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print('\nServer stopped.')
    finally:
        server.server_close()


if __name__ == '__main__':
    main()
