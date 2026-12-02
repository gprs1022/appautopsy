"""Tests for portable reports, batch isolation and evidence provenance."""
import json
import runpy
import tempfile
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CORE = ROOT / 'skills/appautopsy/scripts'


class WorkflowTests(unittest.TestCase):
    def test_batch_and_comparison_provenance(self):
        batch = runpy.run_path(str(CORE / 'batch.py'))
        saved = runpy.run_path(str(CORE / 'saved-reports.py'))
        with tempfile.TemporaryDirectory() as tmp:
            run = batch['begin'](Path(tmp), ['a.demo', 'b.demo', 'a.demo'])
            self.assertEqual(json.loads((run / 'targets.json').read_text()), ['a.demo', 'b.demo'])
            ledger = {'report_type': 'analysis', 'evidence': [{'id': 'EV-1'}],
                      'feature_matrix': [{'evidence_ids': ['EV-1']}], 'apps': []}
            for name in ('a.demo', 'b.demo'):
                ledger['build_fingerprint'] = {'target': name}
                (run / name / 'evidence-ledger.json').write_text(json.dumps(ledger))
            merged = saved['compose']([run / 'a.demo', run / 'b.demo'])
            refs = [row['evidence_ids'][0] for row in merged['feature_matrix']]
            self.assertEqual(len(set(refs)), 2)
            self.assertEqual(merged['evidence'][0]['origin']['evidence_id'], 'EV-1')
            (run / 'a.demo/unavailable.txt').write_text('Not accessible')
            batch['publish'](run)
            self.assertIn('Not accessible', (run / 'index.html').read_text())

    def test_standalone_packages(self):
        for name in ('appautopsy', 'appautopsy-compare', 'appautopsy-blueprint'):
            with self.subTest(name=name), tempfile.TemporaryDirectory() as tmp:
                folder = Path(tmp)
                with zipfile.ZipFile(ROOT / 'dist/agensi' / (name + '.zip')) as archive:
                    archive.extractall(folder)
                ledger = folder / 'evidence-ledger.json'
                ledger.write_text('{"report_type":"analysis","evidence":[]}')
                render = runpy.run_path(str(folder / 'scripts/render-report.py'))
                page = render['render_dashboard'](ledger, folder, strict=True).read_text(encoding='utf8')
                self.assertNotIn('src="https://cdn.jsdelivr.net', page)
                self.assertNotIn('<!-- offline:chart -->', page)
                with self.assertRaises(ValueError):
                    render['validate_evidence']({}, '[EV-missing]')

    def test_unknown_revenue(self):
        model = runpy.run_path(str(CORE / 'market-model.py'))
        value = model['estimate_app_revenue'](None, None, cited_revenue_usd=99)
        self.assertIsNone(value['layer_a_cited'])
        self.assertIsNone(value['layer_b_modeled']['monthly_gross_base_usd'])
