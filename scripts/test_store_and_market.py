"""Offline unit tests for store-intel.py and market-model.py."""
import importlib.util
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def _load(name, rel):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class StoreAndMarketTests(unittest.TestCase):
    def test_parse_play_store_and_app_store_fixtures(self):
        store = _load('store_intel', 'scripts/store-intel.py')
        sample_html = """
        <html><head>
        <script type="application/ld+json">
        {"@type":"SoftwareApplication","name":"FocusFlow","applicationCategory":"Productivity",
         "author":{"name":"Focus Labs"},"aggregateRating":{"ratingValue":"4.4","ratingCount":"12500"}}
        </script></head><body>
        <div>1,000,000+ Downloads</div>
        <div>$4.99 - $49.99 per item</div>
        <div>Updated on</div><div>Nov 18, 2026</div>
        <div data-review-id="r1"><span aria-label="Rated 1 stars out of five stars"></span><div class="h3YV2d">Paywall charges before trial ends</div></div>
        <div data-review-id="r2"><span aria-label="Rated 2 stars out of five stars"></span><div class="h3YV2d">Missing offline sync when traveling</div></div>
        </body></html>
        """
        parsed = store.parse_play_store_html(sample_html, 'com.focus.flow', fetched_at='2026-12-02T00:00:00Z')
        self.assertEqual(parsed['status'], 'observed')
        self.assertEqual(parsed['name'], 'FocusFlow')
        self.assertEqual(parsed['store_metrics']['installs_min'], 1_000_000)
        self.assertEqual(parsed['store_metrics']['rating'], 4.4)
        self.assertEqual(parsed['store_metrics']['rating_count'], 12500)
        self.assertEqual(len(parsed['reviews']), 2)

        ios = store.parse_app_store_json({
            'results': [{
                'trackName': 'FocusFlow iOS',
                'trackViewUrl': 'https://apps.apple.com/app/id123',
                'averageUserRating': 4.6,
                'userRatingCount': 3200,
                'formattedPrice': 'Free',
                'sellerName': 'Focus Labs',
                'primaryGenreName': 'Productivity',
                'version': '3.1.0',
                'currentVersionReleaseDate': '2026-11-20T00:00:00Z',
            }]
        }, 'com.focus.flow', fetched_at='2026-12-02T00:00:00Z')
        self.assertEqual(ios['status'], 'observed')
        self.assertEqual(ios['store_metrics']['rating'], 4.6)

    def test_pain_points_feature_impact_revenue_and_blueprint(self):
        mm = _load('market_model', 'scripts/market-model.py')
        reviews = [
            {'rating': 1, 'text': 'Aggressive paywall and expensive subscription'},
            {'rating': 1, 'text': 'Billing charged me twice during trial'},
            {'rating': 2, 'text': 'No offline sync mode'},
            {'rating': 5, 'text': 'Great app!'},
        ]
        pains = mm.cluster_review_pain_points(reviews)
        self.assertEqual(pains[0]['theme'], 'Billing / Aggressive Paywall')
        self.assertEqual(pains[0]['share_pct'], 67)

        impact = mm.classify_feature_impact('Offline Sync', 'Core', present_count=1, total_apps=3, positive_mentions=5, negative_mentions=0)
        self.assertEqual(impact['impact_class'], 'Growth Driver')

        rev = mm.estimate_app_revenue(installs_min=1_000_000, arpu_usd=10.0)
        self.assertEqual(rev['layer_b_modeled']['status'], 'modeled_estimate')
        self.assertEqual(rev['layer_b_modeled']['monthly_gross_base_usd'], 30_000)

        ad_rev = mm.estimate_app_revenue(installs_min=1_000_000, arpu_usd=None, has_ads=True)
        self.assertEqual(ad_rev['layer_b_modeled']['model_type'], 'ad_supported_benchmark')
        self.assertEqual(ad_rev['layer_b_modeled']['monthly_gross_base_usd'], 9_450)

        bp = mm.build_blueprint_economics(fixed_cost_usd=1500, price_usd=12, variable_cost_usd=1.5, cac_usd=18)
        self.assertEqual(bp['break_even_paying_users'], 143)
        self.assertEqual(len(bp['projections_12m']), 12)


if __name__ == '__main__':
    unittest.main()
