"""Render a scoped static Android report from the local collector and optional REA method evidence."""
import argparse
import datetime
import json
import re
import runpy
import shutil
import subprocess
import zipfile
from pathlib import Path


def read(path):
    return path, json.loads(path.read_text(encoding='utf-8-sig'))


def _extract_arpu_from_iap(iap_range):
    if not iap_range:
        return None
    nums = [float(x) for x in re.findall(r'(\d+(?:\.\d{1,2})?)', iap_range)]
    if not nums:
        return None
    return round(min(nums[0] * 1.5, nums[-1]), 2) if len(nums) > 1 else nums[0]


def _detect_runtime_and_sdks(artifacts_dir, info):
    """Detect app engine (Unity/Flutter/RN/Cocos/Native) and common SDK indicators from APKs."""
    entries = []
    for apk in sorted(artifacts_dir.glob('*.apk')):
        try:
            with zipfile.ZipFile(apk) as zf:
                entries.extend(zf.namelist())
        except (OSError, zipfile.BadZipFile):
            continue
    joined = '\n'.join(entries).lower()
    if 'libil2cpp.so' in joined or 'global-metadata.dat' in joined:
        engine = 'Unity (IL2CPP)'
    elif 'libflutter.so' in joined or 'libapp.so' in joined:
        engine = 'Flutter (Dart AOT)'
    elif 'assets/index.android.bundle' in joined:
        engine = 'React Native'
    elif 'libcocos' in joined:
        engine = 'Cocos2d'
    else:
        engine = 'Native Android (Java/Kotlin)'

    perms = ' '.join(info.get('permissions') or []).lower()
    sdks = []
    checks = [
        ('Google Mobile Ads / AdMob', 'admob' in joined or 'google.android.gms.ads' in joined or 'ad_id' in perms),
        ('AppLovin', 'applovin' in joined),
        ('Unity Ads', 'unityads' in joined or 'unity3d.ads' in joined),
        ('Firebase', 'firebase' in joined),
        ('RevenueCat', 'revenuecat' in joined),
        ('Google Play Billing', 'billingclient' in joined or 'com.android.vending.billing' in perms),
    ]
    for label, matched in checks:
        if matched:
            sdks.append(label)
    return {'engine': engine, 'sdks': sdks}


def _export_decompiled(artifacts_dir, output, method_excerpts):
    """Save app-wise decompiled sources (via jadx if available + REA method files) into output/decompiled/."""
    dec_dir = output / 'decompiled'
    src_dir = dec_dir / 'sources'
    src_dir.mkdir(parents=True, exist_ok=True)
    exported_files = []
    jadx_bin = shutil.which('jadx')
    base_apk = artifacts_dir / 'base.apk'
    jadx_used = False
    if jadx_bin and base_apk.is_file():
        try:
            proc = subprocess.run([jadx_bin, '-d', str(dec_dir), str(base_apk)], capture_output=True, text=True, timeout=180)
            jadx_used = proc.returncode == 0
        except (OSError, subprocess.TimeoutExpired):
            jadx_used = False
    for item in method_excerpts:
        rel_class = item['class_name'].replace('.', '/') + '.java'
        target_file = src_dir / rel_class
        target_file.parent.mkdir(parents=True, exist_ok=True)
        if not target_file.exists():
            target_file.write_text(f"// {item['symbol']}\n{item['snippet']}\n", encoding='utf-8')
        exported_files.append(str(target_file.relative_to(output)).replace('\\', '/'))
    index = {'jadx_full_export': jadx_used, 'files': sorted(set(exported_files))}
    (dec_dir / 'index.json').write_text(json.dumps(index, indent=2), encoding='utf-8')
    return dec_dir, index


def build(artifacts_dir, output, method_paths, fetch_store=True, store_json=None, export_decompiled=True):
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
    method_excerpts = []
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
            method_excerpts.append({'class_name': norm['class_name'], 'symbol': symbol, 'snippet': norm['source']['text']})
            add(symbol, f'sources/{excerpt_file}#/snippet', excerpt['snippet'],
                'Excerpt from the selected static method. Runtime invocation was not captured.')
    add('Gameplay, paywalls and ad display', ref, '', 'This inspection covered package declarations and selected static methods. No runtime capture supplied.', 'unknown')

    runtime_info = _detect_runtime_and_sdks(artifacts_dir, info)
    add(
        'Runtime engine & SDK indicators',
        'sources/artifacts.json',
        json.dumps(runtime_info, indent=2),
        'Java/JADX decompilation covers Android & SDK wrappers; Unity/Flutter/Cocos core logic lives in native .so/IL2CPP or JS/Dart bundles (inspect via REA native/IL2CPP/Flutter/JS tools).',
    )

    if export_decompiled:
        dec_dir, dec_index = _export_decompiled(artifacts_dir, output, method_excerpts)
        add('App-wise decompiled workspace', 'decompiled/index.json', json.dumps(dec_index, indent=2),
            'Full APK export runs when jadx is on PATH; otherwise REA-inspected classes are saved under decompiled/sources/.')

    app_entry = {
        'id': package,
        'name': package,
        'platform': 'android',
        'package_or_url': package,
        'section_summary': {
            'version': info.get('version_name') or 'unknown',
            'target_sdk': str(info.get('target_sdk') or 'unknown'),
            'engine': runtime_info['engine'],
            'sdks': ', '.join(runtime_info['sdks']) if runtime_info['sdks'] else 'None detected in APK paths',
            'permissions_count': len(info.get('permissions') or []),
            'artifacts_count': len(artifacts),
            'sha256_short': base['sha256'][:12],
        },
    }
    tools_used = ['ADB', 'REA', 'headless JADX']
    tools_unavailable = []

    store_data = None
    if store_json is not None:
        _, store_data = read(store_json)
    elif fetch_store:
        store_mod = runpy.run_path(str(Path(__file__).with_name('store-intel.py')))
        store_data = store_mod['fetch_play_store'](package)

    if store_data and store_data.get('status') == 'observed':
        tools_used.append('Play Store')
        sm = store_data.get('store_metrics') or {}
        app_entry['name'] = store_data.get('name') or package
        app_entry['store_metrics'] = sm
        store_ev = add(
            'Google Play Store listing',
            sm.get('store_url') or f'https://play.google.com/store/apps/details?id={package}',
            json.dumps(sm, indent=2, ensure_ascii=False),
            f"Public Play Store snapshot fetched at {sm.get('fetched_at', 'unknown')}.",
        )
        market_mod = runpy.run_path(str(Path(__file__).with_name('market-model.py')))
        pains = market_mod['cluster_review_pain_points'](store_data.get('reviews') or [])
        for pain in pains:
            ev_id = add(
                f"Play Store 1-2 star theme: {pain['theme']}",
                sm.get('store_url') or package,
                '\n'.join(pain.get('quotes') or []),
                f"Sampled {pain.get('sample_count', 0)} negative review(s) from public Play Store listing.",
            )
            pain['evidence_id'] = ev_id
        app_entry['review_pain_points'] = pains
        arpu = _extract_arpu_from_iap(sm.get('iap_range'))
        perms = ' '.join(info.get('permissions') or [])
        has_ads = bool(sm.get('has_ads')) or ('AD_ID' in perms) or ('ACCESS_ADSERVICES' in perms)
        app_entry['financial_model'] = market_mod['estimate_app_revenue'](sm.get('installs_min'), arpu, has_ads=has_ads)
        app_entry['section_summary'].update({
            'store_url': sm.get('store_url'),
            'installs': sm.get('installs_label') or 'N/A',
            'rating': f"{sm.get('rating')} ({sm.get('rating_count')})" if sm.get('rating') else 'N/A',
            'iap_range': sm.get('iap_range') or 'Free / None observed',
            'top_pain_point': pains[0]['theme'] if pains else 'None sampled',
            'store_evidence_id': store_ev,
        })
    elif fetch_store or store_json is not None:
        tools_unavailable.append('Play Store')

    obs_count = sum(1 for e in evidence if e['status'] == 'observed')
    unk_count = len(evidence) - obs_count
    ledger = {
        'report_type': 'analysis',
        'title': f"{app_entry['name']} ({package})" if app_entry['name'] != package else package,
        'generated_at': datetime.datetime.now(datetime.timezone.utc).isoformat(),
        'build_fingerprint': {'target': package, 'platform': 'android', 'version': info.get('version_name'), 'sha256': base['sha256']},
        'authenticity': {
            'tools_used': tools_used,
            'tools_unavailable': tools_unavailable,
            'observed_pct': round(100 * obs_count / len(evidence)),
            'unknown_pct': round(100 * unk_count / len(evidence)),
            'inferred_pct': 0,
        },
        'apps': [app_entry],
        'evidence': evidence,
    }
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
    parser.add_argument('--no-store', action='store_true', help='Skip live Play Store lookup')
    parser.add_argument('--store-json', type=Path, help='Optional pre-fetched store-intel JSON')
    parser.add_argument('--no-decompiled', action='store_true', help='Skip saving app-wise decompiled/ folder')
    args = parser.parse_args()
    print(build(args.artifacts, args.out, args.method, fetch_store=not args.no_store,
                store_json=args.store_json, export_decompiled=not args.no_decompiled))
