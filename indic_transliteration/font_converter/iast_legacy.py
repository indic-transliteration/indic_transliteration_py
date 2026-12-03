"""Pure-Python converters for legacy IAST Roman-diacritic fonts (Balaram/Tamal/ScaGaelic & TransIndicLS).

Data tables live in ``indic_transliteration/font_converter/data/iast_legacy.toml``.
"""

from __future__ import annotations

import re
from typing import Dict, Tuple

from indic_transliteration.font_converter import Converter
from indic_transliteration.font_converter._common import load_font_data

_DATA = load_font_data("iast_legacy")

BALARAM_FONT_FAMILIES: Tuple[str, ...] = tuple(_DATA["balaram_font_families"])
TRANSINDIC_FONT_FAMILIES: Tuple[str, ...] = tuple(_DATA["transindic_font_families"])
INDOLOGIST_FONT_FAMILIES: Tuple[str, ...] = tuple(_DATA["indologist_font_families"])
BALARAM_CHAR_MAP: Dict[str, str] = dict(_DATA["balaram_char_map"])
GAUDIYA_WORD_FIXES: Dict[str, str] = dict(_DATA["gaudiya_word_fixes"])
UNDERDOT_MAP: Dict[str, str] = dict(_DATA["underdot_map"])
OVERPRINT_MACRON_MAP: Dict[str, str] = dict(_DATA["overprint_macron_map"])
OVERPRINT_ACUTE_MAP: Dict[str, str] = dict(_DATA["overprint_acute_map"])
INDOLOGIST_GLYPH_NAME_MAP: Dict[str, str] = dict(_DATA["indologist_glyph_name_map"])


def decode_indologist_glyph_name(glyph_name: str):
  """Map a ``MinionIndologist`` / ``TimesIndologist`` Type1 ``/Differences`` glyph name to Unicode IAST."""
  if not glyph_name:
    return None
  return INDOLOGIST_GLYPH_NAME_MAP.get(glyph_name)

_BALARAM_TRANS = str.maketrans(BALARAM_CHAR_MAP)

_TRANSINDIC_UNDERDOT_RE = re.compile(r"([nNrRtTdDsShHlLmM])[◊¤ﬁ»]")
_TRANSINDIC_ANUSVARA_RE = re.compile(r"([mM])≈")
_TRANSINDIC_VELAR_N_RE = re.compile(r"([nN])ƒ")
_TRANSINDIC_TAMIL_ZH_RE = re.compile(r"([lL])˜")
_TRANSINDIC_TAMIL_N_RE = re.compile(r"([nN])‰[\x04\x06]?")
_TRANSINDIC_TAMIL_R_RE = re.compile(r"([rR])\x06")


def decode_balaram_iast(text: str) -> str:
  """Decode Balaram / ``Tamal`` / ``ScaGaelic`` legacy Roman-diacritic encoding to Unicode IAST."""
  if not text:
    return text
  return text.translate(_BALARAM_TRANS)


def decode_transindic_combining(text: str) -> str:
  """Fold ``TransIndicLS`` post-base combining glyphs into Unicode IAST / Tamil Latin."""
  if not text:
    return text
  out = _TRANSINDIC_UNDERDOT_RE.sub(lambda m: UNDERDOT_MAP[m.group(1)], text)
  out = _TRANSINDIC_ANUSVARA_RE.sub(lambda m: "Ṃ" if m.group(1) == "M" else "ṃ", out)
  out = _TRANSINDIC_VELAR_N_RE.sub(lambda m: "Ṅ" if m.group(1) == "N" else "ṅ", out)
  # Swapped combinations occasionally typed in TransIndicLS (e.g. Vedārthasan≈graha, vimƒśatyabde).
  out = out.replace("n≈", "ṅ").replace("N≈", "Ṅ")
  out = out.replace("mƒ", "ṃ").replace("Mƒ", "Ṃ")
  out = _TRANSINDIC_TAMIL_ZH_RE.sub(lambda m: "Ḻ" if m.group(1) == "L" else "ḻ", out)
  out = _TRANSINDIC_TAMIL_N_RE.sub(lambda m: "Ṉ" if m.group(1) == "N" else "ṉ", out)
  out = _TRANSINDIC_TAMIL_R_RE.sub(lambda m: "Ṟ" if m.group(1) == "R" else "ṟ", out)
  out = out.replace("o¥Ô", "ō").replace("o¥", "ō").replace("e¥", "ē")
  out = out.replace("\x04", "").replace("\x06", "")
  return out


class BalaramConverter(Converter):
  """Converter for Balaram / Tamal / ScaGaelic legacy IAST text."""

  def convert(self, text: str) -> str:
    return decode_balaram_iast(text)


class TransIndicConverter(Converter):
  """Converter for ``TransIndicLS`` post-base combining-diacritic text."""

  def convert(self, text: str) -> str:
    return decode_transindic_combining(text)


__all__ = [
  "BALARAM_CHAR_MAP",
  "BALARAM_FONT_FAMILIES",
  "BalaramConverter",
  "GAUDIYA_WORD_FIXES",
  "INDOLOGIST_FONT_FAMILIES",
  "INDOLOGIST_GLYPH_NAME_MAP",
  "OVERPRINT_ACUTE_MAP",
  "OVERPRINT_MACRON_MAP",
  "TRANSINDIC_FONT_FAMILIES",
  "TransIndicConverter",
  "UNDERDOT_MAP",
  "decode_balaram_iast",
  "decode_indologist_glyph_name",
  "decode_transindic_combining",
]
