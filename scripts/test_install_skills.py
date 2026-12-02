"""Offline installation checks; no agent configuration or devices required."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


class InstallationTests(unittest.TestCase):
    def run_installer(self, target, *options):
        return subprocess.run([sys.executable, str(ROOT / 'scripts/install-skills.py'),
                               '--target', str(target), *options], capture_output=True, text=True)

    def test_install_and_update(self):
        with tempfile.TemporaryDirectory(prefix='appautopsy-') as directory:
            target = Path(directory) / 'skills with spaces'
            self.assertEqual(self.run_installer(target, '--dry-run').returncode, 0)
            self.assertFalse(target.exists())
            self.assertEqual(self.run_installer(target).returncode, 0)
            for source in (ROOT / 'skills').rglob('*'):
                if source.is_file():
                    self.assertEqual(source.read_bytes(), (target / source.relative_to(ROOT / 'skills')).read_bytes())
            entry = target / 'appautopsy/SKILL.md'
            entry.write_text('local edit')
            extra = target / 'appautopsy/local-note.txt'
            extra.write_text('keep')
            self.assertNotEqual(self.run_installer(target).returncode, 0)
            self.assertEqual(entry.read_text(), 'local edit')
            self.assertEqual(self.run_installer(target, '--force').returncode, 0)
            self.assertEqual(entry.read_bytes(), (ROOT / 'skills/appautopsy/SKILL.md').read_bytes())
            self.assertEqual(extra.read_text(), 'keep')

    def test_source_overlap_rejected(self):
        self.assertNotEqual(self.run_installer(ROOT / 'skills', '--force').returncode, 0)

    def test_target_required(self):
        result = subprocess.run([sys.executable, str(ROOT / 'scripts/install-skills.py')],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 2)
        self.assertIn('--target', result.stderr)

    def test_file_destination_rejected(self):
        with tempfile.TemporaryDirectory(prefix='appautopsy-') as directory:
            target = Path(directory)
            (target / 'appautopsy').write_text('preserve')
            self.assertNotEqual(self.run_installer(target, '--force').returncode, 0)
            self.assertEqual((target / 'appautopsy').read_text(), 'preserve')
            self.assertFalse((target / 'appautopsy-blueprint').exists())


if __name__ == '__main__':
    unittest.main()
