"""Offline unit tests for render-report.py."""
import importlib.util
import json
import tempfile
import threading
import unittest
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def _load_renderer():
    spec = importlib.util.spec_from_file_location('render_report', ROOT / 'scripts' / 'render-report.py')
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class RenderReportTests(unittest.TestCase):
    def test_render_escapes_script_tag_and_serves_localhost(self):
        mod = _load_renderer()
        with tempfile.TemporaryDirectory(prefix='appautopsy-render-') as tmp:
            tmp_dir = Path(tmp)
            ledger_path = tmp_dir / 'evidence-ledger.json'
            md_path = tmp_dir / 'report.md'
            out_dir = tmp_dir / 'out'

            ledger = {
                'schema_version': '0.2.0',
                'report_type': 'comparison',
                'title': 'Test </script> Safety',
                'authenticity': {'observed_pct': 70, 'inferred_pct': 20, 'unknown_pct': 10},
                'evidence': [{'id': 'EV-01', 'status': 'observed', 'snippet': '</script><alert>'}],
            }
            ledger_path.write_text(json.dumps(ledger), encoding='utf-8')
            md_path.write_text('# Report\n\nSafe </script> body.', encoding='utf-8')

            index_file = mod.render_dashboard(ledger_path, out_dir, md_path=md_path)
            self.assertTrue(index_file.is_file())
            html = index_file.read_text(encoding='utf-8')
            self.assertIn('<\\/script>', html)
            self.assertNotIn('Test </script> Safety', html)

            server, url = mod.start_server(out_dir, port=0)
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
                with opener.open(url, timeout=3) as resp:
                    self.assertEqual(resp.status, 200)
                    body = resp.read().decode('utf-8')
                    self.assertIn('AppAutopsy', body)
            finally:
                server.shutdown()
                server.server_close()


if __name__ == '__main__':
    unittest.main()
