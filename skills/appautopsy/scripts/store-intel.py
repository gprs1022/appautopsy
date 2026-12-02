#!/usr/bin/env python3
"""Fetch and parse verifiable public metadata from Google Play Store and Apple App Store."""
import argparse
import datetime as dt
import html
import json
import re
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

USER_AGENT = (
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
    '(KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36'
)


def _utc_now():
    return dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')


def _parse_installs_min(label):
    if not label:
        return None
    clean = label.replace(',', '').replace('+', '').strip().upper()
    mult = 1
    if clean.endswith('K'):
        mult = 1_000
        clean = clean[:-1]
    elif clean.endswith('M'):
        mult = 1_000_000
        clean = clean[:-1]
    elif clean.endswith('B'):
        mult = 1_000_000_000
        clean = clean[:-1]
    try:
        return int(float(clean) * mult)
    except ValueError:
        return None


def _extract_json_ld(page_html):
    for match in re.finditer(
        r'<script[^>]+type=["\']application/ld\+json["\'][^>]*>(.*?)</script>',
        page_html,
        re.DOTALL | re.IGNORECASE,
    ):
        try:
            data = json.loads(html.unescape(match.group(1).strip()))
            if isinstance(data, dict) and data.get('@type') == 'SoftwareApplication':
                return data
        except json.JSONDecodeError:
            continue
    return {}


def parse_play_store_html(page_html, package_id, fetched_at=None):
    """Parse public Google Play Store listing HTML into verifiable store_metrics."""
    fetched_at = fetched_at or _utc_now()
    store_url = f'https://play.google.com/store/apps/details?id={urllib.parse.quote(package_id)}&hl=en&gl=US'
    ld = _extract_json_ld(page_html)

    title = ld.get('name')
    if not title:
        m = re.search(r'<h1[^>]*>(.*?)</h1>', page_html, re.DOTALL | re.IGNORECASE)
        title = html.unescape(re.sub(r'<[^>]+>', '', m.group(1))).strip() if m else package_id

    developer = (ld.get('author') or {}).get('name') if isinstance(ld.get('author'), dict) else None
    category = ld.get('applicationCategory')
    icon_url = ld.get('image') if isinstance(ld.get('image'), str) else None
    if not icon_url:
        m_icon = re.search(r'<meta[^>]+property=["\']og:image["\'][^>]+content=["\']([^"\']+)["\']', page_html, re.IGNORECASE)
        if m_icon:
            icon_url = html.unescape(m_icon.group(1)).strip()
    has_ads = bool(re.search(r'Contains ads', page_html, re.IGNORECASE))
    agg = ld.get('aggregateRating') or {}
    rating = float(agg['ratingValue']) if 'ratingValue' in agg else None
    rating_count = int(agg['ratingCount']) if 'ratingCount' in agg else None

    installs_label = None
    m_inst = re.search(r'(\d[\d,]*[KMB]?\+)\s*(?:Downloads|installs)', page_html, re.IGNORECASE)
    if not m_inst:
        m_inst = re.search(r'"(\d[\d,]*[KMB]?\+)"', page_html)
    if m_inst:
        installs_label = m_inst.group(1)

    iap_match = re.search(r'([\$₹€£]\d+(?:\.\d{2})?\s*-\s*[\$₹€£]\d+(?:\.\d{2})?\s*per item)', page_html, re.IGNORECASE)
    iap_range = iap_match.group(1) if iap_match else None

    updated_match = re.search(r'Updated on</div><div[^>]*>([^<]+)<', page_html, re.IGNORECASE)
    last_updated = html.unescape(updated_match.group(1)).strip() if updated_match else None

    reviews = []
    for rm in re.finditer(r'data-review-id="[^"]+"[^>]*>.*?aria-label="Rated (\d) stars[^"]*".*?<div[^>]*class="[^"]*h3YV2d[^"]*"[^>]*>(.*?)</div>', page_html, re.DOTALL):
        text = html.unescape(re.sub(r'<[^>]+>', ' ', rm.group(2))).strip()
        if text:
            reviews.append({'rating': int(rm.group(1)), 'text': text})

    return {
        'status': 'observed',
        'platform': 'android',
        'package_id': package_id,
        'name': title,
        'store_metrics': {
            'store_url': store_url,
            'fetched_at': fetched_at,
            'installs_label': installs_label,
            'installs_min': _parse_installs_min(installs_label),
            'rating': rating,
            'rating_count': rating_count,
            'iap_range': iap_range,
            'last_updated': last_updated,
            'developer': developer,
            'category': category,
            'icon_url': icon_url,
            'has_ads': has_ads,
        },
        'reviews': reviews,
    }


def parse_app_store_json(payload, bundle_id, fetched_at=None):
    """Parse Apple iTunes Lookup API JSON into verifiable store_metrics."""
    fetched_at = fetched_at or _utc_now()
    results = payload.get('results') or []
    if not results:
        return {
            'status': 'unavailable',
            'platform': 'ios',
            'package_id': bundle_id,
            'reason': 'No matching App Store listing returned by iTunes Lookup API',
            'fetched_at': fetched_at,
        }
    item = results[0]
    return {
        'status': 'observed',
        'platform': 'ios',
        'package_id': bundle_id,
        'name': item.get('trackName') or bundle_id,
        'store_metrics': {
            'store_url': item.get('trackViewUrl'),
            'fetched_at': fetched_at,
            'installs_label': None,
            'installs_min': None,
            'rating': item.get('averageUserRating'),
            'rating_count': item.get('userRatingCount'),
            'listing_price': item.get('formattedPrice'),
            'iap_range': None,
            'last_updated': item.get('currentVersionReleaseDate'),
            'developer': item.get('sellerName'),
            'category': item.get('primaryGenreName'),
            'icon_url': item.get('artworkUrl512') or item.get('artworkUrl100'),
            'version': item.get('version'),
        },
        'reviews': [],
    }


def fetch_play_store(package_id, timeout=12):
    url = f'https://play.google.com/store/apps/details?id={urllib.parse.quote(package_id)}&hl=en&gl=US'
    req = urllib.request.Request(url, headers={'User-Agent': USER_AGENT})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return parse_play_store_html(resp.read().decode('utf-8', errors='replace'), package_id)
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        return {
            'status': 'unavailable',
            'platform': 'android',
            'package_id': package_id,
            'store_url': url,
            'fetched_at': _utc_now(),
            'reason': str(exc),
        }


def fetch_app_store(bundle_id, timeout=12):
    url = f'https://itunes.apple.com/lookup?bundleId={urllib.parse.quote(bundle_id)}'
    req = urllib.request.Request(url, headers={'User-Agent': USER_AGENT})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            payload = json.loads(resp.read().decode('utf-8', errors='replace'))
            return parse_app_store_json(payload, bundle_id)
    except (urllib.error.URLError, TimeoutError, OSError, json.JSONDecodeError) as exc:
        return {
            'status': 'unavailable',
            'platform': 'ios',
            'package_id': bundle_id,
            'store_url': url,
            'fetched_at': _utc_now(),
            'reason': str(exc),
        }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--platform', choices=['android', 'ios'], required=True)
    parser.add_argument('--id', required=True, help='Android package ID or iOS bundle ID')
    parser.add_argument('--out', type=Path, help='Optional JSON output file')
    args = parser.parse_args()

    target = args.id
    if '://' in target:
        url = urllib.parse.urlsplit(target)
        if args.platform != 'android' or (url.scheme, url.hostname, url.path) != ('https', 'play.google.com', '/store/apps/details'):
            parser.error('Expected a Google Play listing URL or a package ID')
        ids = urllib.parse.parse_qs(url.query).get('id', [])
        if len(ids) != 1 or not re.fullmatch(r'[A-Za-z][\w]*(?:\.[\w]+)+', ids[0], re.ASCII):
            parser.error('Listing URL requires one valid package ID')
        target = ids[0]
    result = fetch_play_store(target) if args.platform == 'android' else fetch_app_store(target)
    text = json.dumps(result, indent=2, ensure_ascii=False)
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(text, encoding='utf-8')
        print(f'Wrote store intelligence to {args.out}')
    else:
        print(text)


if __name__ == '__main__':
    main()
