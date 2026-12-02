"""Create evidence-linked comparison inputs or calculate a two-build evidence diff."""
import argparse
import copy
import json
from pathlib import Path


def load(path):
    path = path / 'evidence-ledger.json' if path.is_dir() else path
    return path.resolve(), json.loads(path.read_text(encoding='utf-8'))


def compose(paths):
    result = {'report_type': 'comparison', 'title': 'Application comparison',
              'apps': [], 'evidence': [], 'feature_matrix': [], 'sources': []}
    seen = set()
    for index, supplied in enumerate(paths, 1):
        path, ledger = load(supplied)
        if path in seen:
            raise ValueError(f'Repeated report: {path}')
        seen.add(path)
        if ledger.get('report_type') != 'analysis':
            raise ValueError(f'Expected individual analysis at {path}')
        fp = ledger.get('build_fingerprint', {})
        prefix = f'EV-A{index}-'
        ids = {}
        for item in ledger.get('evidence', []):
            key = item['id']
            if key in ids:
                raise ValueError(f'Duplicate evidence ID in {path}: {key}')
            ids[key] = prefix + key
            result['evidence'].append(dict(item, id=ids[key], origin={
                'ledger': str(path), 'evidence_id': key, 'build_fingerprint': fp}))
        for app in copy.deepcopy(ledger.get('apps', [])):
            app['id'] = f'app_{index}_{app.get("id", "")}'
            for pain in app.get('review_pain_points', []):
                pain['evidence_id'] = ids[pain['evidence_id']]
            result['apps'].append(app)
        for row in ledger.get('feature_matrix', []):
            result['feature_matrix'].append(dict(row, evidence_ids=[ids[key] for key in row['evidence_ids']],
                                                 source_build=fp))
        result['sources'].append({'ledger': str(path), 'build_fingerprint': fp})
    if len(seen) < 2:
        raise ValueError('Select at least two different saved analyses')
    section_rows = []
    if result['apps']:
        sections = [
            ('Identity & Build', 'Version / Target SDK', lambda a: f"{(a.get('section_summary') or {}).get('version', 'n/a')} (SDK {(a.get('section_summary') or {}).get('target_sdk', 'n/a')})"),
            ('Architecture', 'Runtime Engine', lambda a: (a.get('section_summary') or {}).get('engine') or 'N/A'),
            ('Architecture', 'Detected SDKs', lambda a: (a.get('section_summary') or {}).get('sdks') or 'N/A'),
            ('Store Traction', 'Play Store Installs', lambda a: (a.get('store_metrics') or {}).get('installs_label') or 'N/A'),
            ('Store Traction', 'Rating & Reviews', lambda a: f"{(a.get('store_metrics') or {}).get('rating')}★ ({(a.get('store_metrics') or {}).get('rating_count', 0)})" if (a.get('store_metrics') or {}).get('rating') else 'N/A'),
            ('Store Traction', 'IAP Pricing Range', lambda a: (a.get('store_metrics') or {}).get('iap_range') or 'Free / None observed'),
            ('Permissions & Surface', 'Declared Permissions', lambda a: str((a.get('section_summary') or {}).get('permissions_count', 'N/A'))),
            ('User Reviews', 'Top 1-2★ Pain Point', lambda a: (a.get('review_pain_points') or [{}])[0].get('theme') or 'None sampled'),
            ('Financials (Modeled)', 'Base Monthly Gross (USD)', lambda a: f"${(a.get('financial_model') or {}).get('layer_b_modeled', {}).get('monthly_gross_base_usd'):,}" if (a.get('financial_model') or {}).get('layer_b_modeled', {}).get('monthly_gross_base_usd') is not None else 'Insufficient inputs'),
        ]
        for sec, metric, getter in sections:
            values = {a.get('name') or a.get('package_or_url') or a.get('id'): getter(a) for a in result['apps']}
            section_rows.append({'section': sec, 'metric': metric, 'values': values})
    result['section_comparison'] = section_rows
    return result


def diff(paths):
    if len(paths) != 2:
        raise ValueError('Select exactly two builds for --diff')
    inputs = [load(p) for p in paths]
    fingerprints = [ledger['build_fingerprint'] for _, ledger in inputs]
    first, second = fingerprints
    if not first.get('target') or first['target'] != second.get('target'):
        raise ValueError('Builds must belong to the same target')
    if not all(fp.get('sha256') for fp in fingerprints) or first['sha256'] == second['sha256']:
        raise ValueError('Two distinct known build fingerprints are required')
    rules = []
    for _, ledger in inputs:
        records = {}
        for rule in ledger.get('rules', []):
            key = rule['key']
            if key in records:
                raise ValueError(f'Duplicate rule key: {key}')
            records[key] = rule
        rules.append(records)
    changes = []
    for key in sorted(set(rules[0]) | set(rules[1])):
        old, new = [items.get(key) for items in rules]
        change = 'coverage changed'
        if old and new:
            if not old.get('conditions') or old['conditions'] != new.get('conditions'):
                change = 'conditions unknown or different'
            elif old.get('status') == new.get('status') == 'observed' and old.get('outcome') and new.get('outcome'):
                change = 'observed outcome changed' if old['outcome'] != new['outcome'] else 'same observed outcome'
        changes.append({'key': key, 'classification': change, 'before': old, 'after': new})
    return {'sources': [str(path) for path, _ in inputs], 'builds': fingerprints, 'rules': changes}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('reports', nargs='+', type=Path)
    parser.add_argument('--diff', action='store_true')
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    output = diff(args.reports) if args.diff else compose(args.reports)
    args.out.write_text(json.dumps(output, indent=2, ensure_ascii=False), encoding='utf-8')
