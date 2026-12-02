#!/usr/bin/env python3
"""Universal cross-platform AppAutopsy skill installer (Windows, macOS, Linux)."""
import runpy
from pathlib import Path


if __name__ == '__main__':
    installer = Path(__file__).resolve().parent / 'scripts' / 'install-skills.py'
    runpy.run_path(str(installer), run_name='__main__')
