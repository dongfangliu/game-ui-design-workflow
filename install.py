#!/usr/bin/env python3
"""Root entrypoint for installing Game UI Design & Asset Pipeline skills."""

from __future__ import annotations

import sys
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from install_skills import main  # noqa: E402


if __name__ == "__main__":
    raise SystemExit(main())
