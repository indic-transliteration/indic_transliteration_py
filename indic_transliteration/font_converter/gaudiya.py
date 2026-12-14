"""Thin Python wrapper over `indic_transliteration._core` (`font_converter::iast_legacy`)."""

from __future__ import annotations

from indic_transliteration import _core
from indic_transliteration.font_converter.iast_legacy import (
  BALARAM_CHAR_MAP,
  GAUDIYA_WORD_FIXES,
)

WORD_FIXES = GAUDIYA_WORD_FIXES
CHAR_MAP = {k: v for k, v in BALARAM_CHAR_MAP.items() if k not in ("ñ", "Ñ", "ÿ")}


def to_iast(text: str) -> str:
  return _core.fc_gaudiya_to_iast(text)
