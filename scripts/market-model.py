#!/usr/bin/env python3
"""Repository entry point for the bundled AppAutopsy helper."""
import runpy
from pathlib import Path

_helper = Path(__file__).resolve().parents[1] / 'skills/appautopsy/scripts' / Path(__file__).name
if __name__ == '__main__':
    runpy.run_path(str(_helper), run_name='__main__')
else:
    globals().update({name: value for name, value in runpy.run_path(str(_helper)).items()
                      if not name.startswith('__')})
