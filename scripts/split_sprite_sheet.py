#!/usr/bin/env python3
"""Compatibility wrapper forwarding to skills/game-ui-asset-pipeline/scripts/split_sprite_sheet.py."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

_CANONICAL = (
    Path(__file__).resolve().parents[1]
    / "skills"
    / "game-ui-asset-pipeline"
    / "scripts"
    / "split_sprite_sheet.py"
)
_SPEC = importlib.util.spec_from_file_location("_game_ui_asset_split_sprite_sheet", _CANONICAL)
assert _SPEC is not None and _SPEC.loader is not None
_MODULE = importlib.util.module_from_spec(_SPEC)
sys.modules[_SPEC.name] = _MODULE
_SPEC.loader.exec_module(_MODULE)

for _name in dir(_MODULE):
    if not _name.startswith("_"):
        globals()[_name] = getattr(_MODULE, _name)


if __name__ == "__main__":
    raise SystemExit(_MODULE.main())
