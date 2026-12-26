#!/usr/bin/env python3
"""Compatibility entry point. The application implementation lives in src/."""
from pathlib import Path
import sys
REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "src"))
from make_it_to_3d.cli import main
if __name__ == "__main__":
    raise SystemExit(main())
