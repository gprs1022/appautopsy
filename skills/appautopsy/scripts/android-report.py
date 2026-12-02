"""Render a scoped static Android report from the local collector and optional REA method evidence."""
import argparse
import datetime
import json
import runpy
from pathlib import Path


def read(path):
    return path, json.loads(path.read_text(encoding='utf-8-sig'))


def build(artifacts_dir, output, method_paths):
    path, envelope = read(artifacts_dir / 'rea-package.json')
    data = envelope.get('summary', envelope)['normalized_result']
    info = data.get('summary', data)
    package = info['package_name']
    _, artifacts = read(artifacts_dir / 'artifacts.json')
    base = next(a for a in artifacts if a['file'] == 'base.apk')
    output.mkdir(parents=True, exist_ok=True)
    sources = output / 'sources'
    sources.mkdir(exist_ok=True)
    inventory = [{k: a[k] for k in ('file', 'sha256')} for a in artifacts]
    (sources / 'artifacts.json').write_text(json.dumps(inventory, indent=2), encoding='utf-8')
    summary = {k: info.get(k) for k in ('package_name', 'version_name', 'version_code', 'target_sdk', 'permissions')}
    summary['rea_evidence_id'] = envelope.get('summary', envelope).get('evidence_id')
    summary['base_sha256'] = base['sha256']
    (sources / 'package.json').write_text(json.dumps(summary, indent=2), encoding='utf-8')
    evidence = []

    def add(title, ref, snippet, limit, status='observed'):
        key = f'EV-{len(evidence) + 1:02d}'
        evidence.append(dict(id=key, title=title, status=status, confidence='high' if status == 'observed' else 'low',
                             source_ref=ref, snippet=snippet, limitation=limit))
        return key

    ref = 'sources/package.json'
    add('Package identity', ref, json.dumps({k: info.get(k) for k in ('package_name', 'version_name', 'version_code', 'target_sdk')}, indent=2),
        'Static base APK declarations.')
    add('Installed artifact coverage', 'sources/artifacts.json',
        '\n'.join(f"{a['file']}  {a['sha256']}" for a in artifacts), 'Split artifacts were fingerprinted. REA inspected the base APK.')
    if info.get('permissions') is not None:
        add('Declared permissions', ref + '#/permissions', '\n'.join(info['permissions']), 'Declarations do not establish runtime use.')
    for method_path in method_paths:
        _, method = read(method_path)
        norm = method['normalized_result']
        if Path(method['caller_input_path']).resolve() != (artifacts_dir / 'base.apk').resolve():
            raise ValueError('Method evidence belongs to a different input path')
        if norm.get('body_status') == 'available' and norm.get('source', {}).get('text'):
            symbol = norm['class_name'] + '.' + norm['method']['reported_signature']
            excerpt_file = f'method-{len(evidence) + 1}.json'
            excerpt = {'symbol': symbol, 'snippet': norm['source']['text'][:2400],
                       'base_sha256': base['sha256'], 'rea_evidence_id': method.get('evidence_id')}
            (sources / excerpt_file).write_text(json.dumps(excerpt, indent=2), encoding='utf-8')
            add(symbol, f'sources/{excerpt_file}#/snippet', excerpt['snippet'],
                'Excerpt from the selected static method. Runtime invocation was not captured.')
    add('Gameplay, paywalls and ad display', ref, '', 'This inspection covered package declarations and selected static methods. No runtime capture supplied.', 'unknown')
    ledger = {'report_type': 'analysis', 'title': package, 'generated_at': datetime.datetime.now(datetime.timezone.utc).isoformat(),
              'build_fingerprint': {'target': package, 'platform': 'android', 'version': info.get('version_name'), 'sha256': base['sha256']},
              'authenticity': {'tools_used': ['ADB', 'REA', 'headless JADX'], 'observed_pct': round(100*(len(evidence)-1)/len(evidence)),
                               'unknown_pct': round(100/len(evidence)), 'inferred_pct': 0},
              'apps': [{'id':package,'name':package,'platform':'android','package_or_url':package}], 'evidence':evidence}
    output.mkdir(parents=True, exist_ok=True)
    ledger_path = output / 'evidence-ledger.json'
    md_path = output / 'report.md'
    ledger_path.write_text(json.dumps(ledger, ensure_ascii=False, indent=2), encoding='utf-8')
    sections = [f'# {package}', 'Static Android inspection', f"Build {info.get('version_name')} · {len(artifacts)} APK artifacts."]
    for entry in evidence:
        sections.extend([f"## {entry['title']} [{entry['id']}]", entry['status'] + ' · ' + entry['confidence'],
                         '~~~\n' + entry['snippet'] + '\n~~~', entry['source_ref'], entry['limitation']])
    md_path.write_text('\n\n'.join(sections), encoding='utf-8')
    render = runpy.run_path(str(Path(__file__).with_name('render-report.py')))['render_dashboard']
    return render(ledger_path, output, md_path, strict=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--artifacts', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--method', type=Path, action='append', default=[])
    args = parser.parse_args()
    print(build(args.artifacts, args.out, args.method))
