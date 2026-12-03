"""Pure-Python decoder for TeX Velthuis ``dvng`` (``Velthuis-dvng10`` etc.) Type1 Devanāgarī fonts.

Data tables live in ``indic_transliteration/font_converter/data/velthuis_dvng.toml``.
"""

from __future__ import annotations

import re
from typing import Dict, Optional, Sequence, Tuple

from indic_transliteration.font_converter._common import (
  cleanup_devanagari_sentinels,
  compose_devanagari_vowels,
  load_font_data,
  reorder_devanagari_repha,
  reorder_devanagari_short_i,
)

_DATA = load_font_data("velthuis_dvng")

VELTHUIS_DVNG_FONT_FAMILIES: Tuple[str, ...] = tuple(_DATA["font_families"])
VELTHUIS_DVNG_GLYPH_NAME_MAP: Dict[str, str] = dict(_DATA["glyph_name_map"])


def decode_velthuis_dvng_glyph_name(glyph_name: str) -> Optional[str]:
  """Map a single TeX Velthuis ``dvng`` Type1 glyph name to Unicode (or sentinel)."""
  if not glyph_name:
    return None
  return VELTHUIS_DVNG_GLYPH_NAME_MAP.get(glyph_name)


def finalize_velthuis_dvng_text(raw: str) -> str:
  """Reorder visual short-i, repha, and decomposed vowels from mapped Velthuis ``dvng`` glyphs."""
  if not raw:
    return ""
  out = raw
  # Collapse stray spaces introduced around subr1/subr2/umatra/virama positioning adjustments.
  out = re.sub(r" +([ाीुूृॄेैोौंँः्]|्र)", r"\1", out)
  out = compose_devanagari_vowels(out)
  out = reorder_devanagari_short_i(out)
  out = cleanup_devanagari_sentinels(reorder_devanagari_repha(out, wide_matras=True))
  # Fix any vowel-sign + rakāra inversion (e.g. from positioned subr1/subr2).
  out = re.sub(r"([ािीुूृेैोौ])(्र)", r"\2\1", out)
  return out


def decode_velthuis_dvng_glyph_names(glyph_names: Sequence[str]) -> str:
  """Convert a sequence of Velthuis ``dvng`` glyph names (with ``" "`` spaces) to Unicode Devanāgarī."""
  parts = []
  for gn in glyph_names:
    if gn == " ":
      parts.append(" ")
    else:
      mapped = VELTHUIS_DVNG_GLYPH_NAME_MAP.get(gn)
      parts.append(mapped if mapped is not None else gn)
  return finalize_velthuis_dvng_text("".join(parts))


__all__ = [
  "VELTHUIS_DVNG_FONT_FAMILIES",
  "VELTHUIS_DVNG_GLYPH_NAME_MAP",
  "decode_velthuis_dvng_glyph_name",
  "decode_velthuis_dvng_glyph_names",
  "finalize_velthuis_dvng_text",
]
