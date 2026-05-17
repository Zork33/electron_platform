from __future__ import annotations

import sys
from pathlib import Path


BACK_DIR = Path(__file__).resolve().parents[1]
SRC_DIR = BACK_DIR / "src"
ROOT_DIR = BACK_DIR.parents[0]

for path in (str(SRC_DIR), str(ROOT_DIR)):
    if path not in sys.path:
        sys.path.insert(0, path)
