import sys
from pathlib import Path

APP = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(APP))
from core import paths  # noqa: E402,F401  (adds src/ to sys.path)
