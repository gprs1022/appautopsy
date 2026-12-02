#!/usr/bin/env python3
"""Compute review pain points, feature/logic market impact, 2-layer revenue estimates, and blueprint economics."""
import argparse
import json
import math
import runpy
from pathlib import Path

PAIN_THEMES = {
    'Billing / Aggressive Paywall': ('paywall', 'subscription', 'charge', 'refund', 'cancel', 'expensive', 'trial', 'price', 'billing'),
    'Crashes & Performance': ('crash', 'freeze', 'slow', 'lag', 'bug', 'error', 'battery', 'hang'),
    'Missing Features / Offline Sync': ('offline', 'sync', 'export', 'missing', 'dark mode', 'widget', 'backup'),
    'Ads & Spam': ('ads', 'advertisement', 'popup', 'spam', 'too many ads'),
    'Auth & Account Issues': ('login', 'sign in', 'otp', 'password', 'account', 'locked', 'verification'),
}


def cluster_review_pain_points(reviews):
    """Group 1-star and 2-star reviews into themed pain points with percentages and sample quotes."""
    negative = [r for r in reviews if (r.get('rating') or 5) <= 2 and (r.get('text') or '').strip()]
    total = len(negative)
    if total == 0:
        return []

    buckets = {}
    for rev in negative:
        text = rev['text'].strip()
        lower = text.lower()
        matched = False
        for theme, keywords in PAIN_THEMES.items():
            if any(kw in lower for kw in keywords):
                buckets.setdefault(theme, []).append(text)
                matched = True
        if not matched:
            buckets.setdefault('Other UX Friction', []).append(text)

    results = []
    for idx, (theme, quotes) in enumerate(sorted(buckets.items(), key=lambda kv: len(kv[1]), reverse=True), 1):
        results.append({
            'theme': theme,
            'share_pct': round((len(quotes) / total) * 100),
            'sample_count': len(quotes),
            'quotes': quotes[:3],
            'evidence_id': f'EV-REV-{idx:02d}',
        })
    return results


def classify_feature_impact(feature_name, category, present_count, total_apps, positive_mentions=0, negative_mentions=0, statuses=None, evidence_ids=None):
    """Classify a feature or business rule into Growth Driver, Table Stakes, High-Friction Risk, or Low Impact."""
    adoption_ratio = (present_count / total_apps) if total_apps > 0 else 0.0
    if negative_mentions >= max(3, positive_mentions * 2):
        impact_class = 'High-Friction Risk'
        impact_score = min(95, 50 + negative_mentions * 5)
        friction_score = min(95, 55 + negative_mentions * 6)
    elif positive_mentions >= 3 and adoption_ratio < 0.75:
        impact_class = 'Growth Driver'
        impact_score = min(98, 65 + positive_mentions * 5)
        friction_score = max(10, 35 - positive_mentions * 2)
    elif adoption_ratio >= 0.65:
        impact_class = 'Table Stakes'
        impact_score = min(90, 55 + int(adoption_ratio * 30))
        friction_score = min(70, 20 + negative_mentions * 4)
    else:
        impact_class = 'Low Impact'
        impact_score = max(20, 30 + positive_mentions * 4)
        friction_score = max(10, 15 + negative_mentions * 3)

    return {
        'feature': feature_name,
        'category': category,
        'impact_class': impact_class,
        'impact_score': impact_score,
        'friction_score': friction_score,
        'adoption_rate': f'{present_count}/{total_apps} apps' if total_apps else '0/0 apps',
        'review_signal': f'+{positive_mentions} positive / -{negative_mentions} negative mentions',
        'statuses': statuses or {},
        'evidence_ids': evidence_ids or [],
    }


def estimate_app_revenue(installs_min, arpu_usd, active_ratio=0.15, conversion_rate=0.02, cited_revenue_usd=None, source_ref=None, has_ads=False, ecpm_usd=3.5, impressions_per_mau=18.0):
    """Produce an honest 2-layer financial estimate (Layer A cited + Layer B modeled range)."""
    layer_a = None
    if cited_revenue_usd is not None and source_ref:
        layer_a = {'monthly_gross_usd': cited_revenue_usd, 'status': 'observed', 'source_ref': source_ref}
    if installs_min and installs_min > 0 and (not arpu_usd or arpu_usd <= 0) and has_ads:
        active_users = installs_min * active_ratio
        base = round(active_users * (impressions_per_mau / 1000.0) * ecpm_usd)
        conservative = round(base * 0.45)
        optimistic = round(base * 1.9)
        return {
            'layer_a_cited': layer_a,
            'layer_b_modeled': {
                'status': 'modeled_estimate',
                'model_type': 'ad_supported_benchmark',
                'confidence': 'low',
                'monthly_gross_conservative_usd': conservative,
                'monthly_gross_base_usd': base,
                'monthly_gross_optimistic_usd': optimistic,
                'arr_conservative_usd': conservative * 12,
                'arr_base_usd': base * 12,
                'arr_optimistic_usd': optimistic * 12,
                'formula': 'installs_min * active_ratio * (impressions_per_mau / 1000) * ecpm_usd',
                'assumptions': {
                    'installs_min': installs_min,
                    'active_ratio': active_ratio,
                    'estimated_active_users': int(active_users),
                    'impressions_per_mau': impressions_per_mau,
                    'ecpm_usd': ecpm_usd,
                    'conservative_multiplier': 0.45,
                    'optimistic_multiplier': 1.9,
                },
            },
        }
    if not installs_min or not arpu_usd or installs_min <= 0 or arpu_usd <= 0:
        return {
            'layer_a_cited': layer_a,
            'layer_b_modeled': {
                'status': 'insufficient_inputs',
                'confidence': 'low',
                'monthly_gross_conservative_usd': None,
                'monthly_gross_base_usd': None,
                'monthly_gross_optimistic_usd': None,
                'formula': 'estimated_active_users * conversion_rate * blended_arpu',
                'assumptions': {},
            },
        }

    active_users = installs_min * active_ratio
    base = round(active_users * conversion_rate * arpu_usd)
    conservative = round(base * 0.45)
    optimistic = round(base * 1.9)
    return {
        'layer_a_cited': layer_a,
        'layer_b_modeled': {
            'status': 'modeled_estimate',
            'confidence': 'low',
            'monthly_gross_conservative_usd': conservative,
            'monthly_gross_base_usd': base,
            'monthly_gross_optimistic_usd': optimistic,
            'arr_conservative_usd': conservative * 12,
            'arr_base_usd': base * 12,
            'arr_optimistic_usd': optimistic * 12,
            'formula': 'installs_min * active_ratio * conversion_rate * blended_arpu_usd',
            'assumptions': {
                'installs_min': installs_min,
                'active_ratio': active_ratio,
                'estimated_active_users': int(active_users),
                'conversion_rate': conversion_rate,
                'conservative_multiplier': 0.45,
                'optimistic_multiplier': 1.9,
                'blended_arpu_usd': arpu_usd,
            },
        },
    }


def build_blueprint_economics(fixed_cost_usd, price_usd, variable_cost_usd, cac_usd, start_paying_users=50, monthly_growth_rate=0.18):
    """Calculate break-even users, payback period, and 12-month Conservative/Base/Optimistic projections."""
    cm = price_usd - variable_cost_usd
    break_even_users = math.ceil(fixed_cost_usd / cm) if cm > 0 else None
    payback_months = round(cac_usd / cm, 2) if cm > 0 else None
    projections = []
    for month in range(1, 13):
        base_users = start_paying_users * ((1 + monthly_growth_rate) ** (month - 1))
        base_rev = round(base_users * price_usd)
        projections.append({
            'month': month,
            'conservative_usd': round(base_rev * 0.55),
            'base_usd': base_rev,
            'optimistic_usd': round(base_rev * 1.6),
        })
    return {
        'monthly_fixed_cost_usd': fixed_cost_usd,
        'price_per_user_usd': price_usd,
        'variable_cost_per_user_usd': variable_cost_usd,
        'estimated_cac_usd': cac_usd,
        'contribution_margin_usd': round(cm, 2),
        'break_even_paying_users': break_even_users,
        'cac_payback_months': payback_months,
        'projections_12m': projections,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', type=Path, required=True, help='Input JSON with reviews/store/blueprint params')
    parser.add_argument('--out', type=Path, help='Optional output JSON path')
    args = parser.parse_args()

    payload = json.loads(args.input.read_text(encoding='utf-8'))
    output = {
        'review_pain_points': cluster_review_pain_points(payload.get('reviews', [])),
        'financial_model': estimate_app_revenue(
            installs_min=payload.get('installs_min'),
            arpu_usd=payload.get('arpu_usd'),
            cited_revenue_usd=payload.get('cited_revenue_usd'),
            source_ref=payload.get('revenue_source_ref'),
            active_ratio=payload.get('active_ratio', 0.15),
            conversion_rate=payload.get('conversion_rate', 0.02),
        ),
    }
    if 'blueprint_inputs' in payload:
        bi = payload['blueprint_inputs']
        output['blueprint_economics'] = build_blueprint_economics(
            fixed_cost_usd=bi.get('fixed_cost_usd', 1500),
            price_usd=bi.get('price_usd', 12),
            variable_cost_usd=bi.get('variable_cost_usd', 1.5),
            cac_usd=bi.get('cac_usd', 18),
            start_paying_users=bi.get('start_paying_users', 50),
            monthly_growth_rate=bi.get('monthly_growth_rate', 0.18),
        )

    research = runpy.run_path(str(Path(__file__).with_name('research.py')))
    if 'listing' in payload:
        output['listing_keywords'] = research['listing_keywords'](payload['listing'])
    if 'releases' in payload:
        output['release_history'] = research['release_history'](payload['releases'])
    if 'sdks' in payload:
        output['sdk_costs'] = research['sdk_cost'](payload['sdks'])
    if 'features' in payload:
        output['feature_matrix'] = [classify_feature_impact(**row) for row in payload['features']]
    text = json.dumps(output, indent=2, ensure_ascii=False)
    if args.out:
        args.out.write_text(text, encoding='utf-8')
        print(f'Wrote market model output to {args.out}')
    else:
        print(text)


if __name__ == '__main__':
    main()
