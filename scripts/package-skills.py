"""Bundle the canonical skills and refresh their standalone analysis dependencies."""
import shutil
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS = ROOT / 'skills'
CORE = SKILLS / 'appautopsy'


def build():
    output = ROOT / 'dist/agensi'
    output.mkdir(parents=True, exist_ok=True)
    for skill in sorted(SKILLS.iterdir()):
        if not (skill / 'SKILL.md').is_file():
            continue
        if skill != CORE and skill.name != 'appautopsy-discover':
            (skill / 'scripts').mkdir(exist_ok=True)
            (skill / 'references').mkdir(exist_ok=True)
            shutil.copytree(CORE / 'templates/web', skill / 'templates/web', dirs_exist_ok=True)
            shutil.copy2(CORE / 'references/evidence-ledger-schema.md', skill / 'references')
            for helper in ('market-model.py', 'store-intel.py', 'render-report.py', 'research.py'):
                shutil.copy2(CORE / 'scripts' / helper, skill / 'scripts')
            if skill.name == 'appautopsy-compare':
                shutil.copy2(CORE / 'scripts/saved-reports.py', skill / 'scripts')
        dest = output / (skill.name + '.zip')
        staging = dest.with_suffix('.tmp')
        with zipfile.ZipFile(staging, 'w', zipfile.ZIP_DEFLATED) as archive:
            for path in sorted(skill.rglob('*')):
                if path.is_file() and '__pycache__' not in path.parts and path.suffix != '.pyc':
                    archive.write(path, path.relative_to(skill))
        if staging.stat().st_size > 50_000_000:
            raise ValueError(f'Archive exceeds 50 MB: {skill.name}')
        staging.replace(dest)


if __name__ == '__main__':
    build()
