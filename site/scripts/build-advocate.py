"""Render the advocate as a child of Research with standard site chrome."""
from pathlib import Path
import runpy

root = Path(__file__).resolve().parent.parent
runpy.run_path(str(root / 'scripts' / 'build-da.py'))['build']('Advocate')
