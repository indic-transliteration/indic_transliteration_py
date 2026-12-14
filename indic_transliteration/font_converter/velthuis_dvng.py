"""Thin Python wrapper over `indic_transliteration._core` (`font_converter::velthuis_dvng`)."""

from __future__ import annotations

from typing import Optional, Sequence

from indic_transliteration import _core
from indic_transliteration.font_converter._common import _CONSTS

VELTHUIS_DVNG_FONT_FAMILIES = _CONSTS["VELTHUIS_DVNG_FONT_FAMILIES"]
VELTHUIS_DVNG_GLYPH_NAME_MAP = _CONSTS["VELTHUIS_DVNG_GLYPH_NAME_MAP"]


def decode_velthuis_dvng_glyph_name(glyph_name: str) -> Optional[str]:
  return _core.fc_decode_velthuis_dvng_glyph_name(glyph_name)


def finalize_velthuis_dvng_text(raw: str) -> str:
  return _core.fc_finalize_velthuis_dvng_text(raw)


def decode_velthuis_dvng_glyph_names(glyph_names: Sequence[str]) -> str:
  return _core.fc_decode_velthuis_dvng_glyph_names(list(glyph_names))


__all__ = [
  "VELTHUIS_DVNG_FONT_FAMILIES",
  "VELTHUIS_DVNG_GLYPH_NAME_MAP",
  "decode_velthuis_dvng_glyph_name",
  "decode_velthuis_dvng_glyph_names",
  "finalize_velthuis_dvng_text",
]
