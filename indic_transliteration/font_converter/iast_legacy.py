"""Pure-Python converters for legacy IAST Roman-diacritic fonts (Balaram/Tamal/ScaGaelic & TransIndicLS).

Data tables live in ``indic_transliteration/font_converter/data/iast_legacy.toml``.
"""

from __future__ import annotations

import re
import unicodedata
from typing import Dict, Tuple

from indic_transliteration.font_converter import Converter
from indic_transliteration.font_converter._common import load_font_data

_DATA = load_font_data("iast_legacy")

BALARAM_FONT_FAMILIES: Tuple[str, ...] = tuple(_DATA["balaram_font_families"])
TRANSINDIC_FONT_FAMILIES: Tuple[str, ...] = tuple(_DATA["transindic_font_families"])
INDOLOGIST_FONT_FAMILIES: Tuple[str, ...] = tuple(_DATA["indologist_font_families"])
URWPALLADIOSKT_FONT_FAMILIES: Tuple[str, ...] = tuple(_DATA["urwpalladioskt_font_families"])
BALARAM_CHAR_MAP: Dict[str, str] = dict(_DATA["balaram_char_map"])
URWPALLADIOSKT_CHAR_MAP: Dict[str, str] = dict(_DATA["urwpalladioskt_char_map"])
_URWPALLADIOSKT_TRANS = str.maketrans(URWPALLADIOSKT_CHAR_MAP)
GAUDIYA_WORD_FIXES: Dict[str, str] = dict(_DATA["gaudiya_word_fixes"])
UNDERDOT_MAP: Dict[str, str] = dict(_DATA["underdot_map"])
OVERPRINT_MACRON_MAP: Dict[str, str] = dict(_DATA["overprint_macron_map"])
OVERPRINT_ACUTE_MAP: Dict[str, str] = dict(_DATA["overprint_acute_map"])
INDOLOGIST_GLYPH_NAME_MAP: Dict[str, str] = dict(_DATA["indologist_glyph_name_map"])
_LATEX_MACRON_MAP: Dict[str, str] = dict(_DATA["latex_macron_map"])
_LATEX_OVERDOT_MAP: Dict[str, str] = dict(_DATA["latex_overdot_map"])
_LATEX_ACUTE_MAP: Dict[str, str] = dict(_DATA["latex_acute_map"])


def decode_indologist_glyph_name(glyph_name: str):
  """Map a ``MinionIndologist`` / ``TimesIndologist`` Type1 ``/Differences`` glyph name to Unicode IAST."""
  if not glyph_name:
    return None
  return INDOLOGIST_GLYPH_NAME_MAP.get(glyph_name)


def decode_urwpalladioskt(text: str) -> str:
  """Convert ``URWPalladioSKT`` legacy IAST + Tamil transliteration text to Unicode."""
  if not text:
    return ""
  return text.translate(_URWPALLADIOSKT_TRANS)


def decode_latex_iast(text: str) -> str:
  """Fold LaTeX/dvips extracted IAST accent sequences (``¯a``, ``˙m``, ``´s``, ``r˚``, ``s.``) and Adobe Expert PUA digits/small-caps."""
  if not text:
    return ""
  s = "".join(
    chr(ord(c) - 0xF700) if (0xF730 <= ord(c) <= 0xF739 or 0xF761 <= ord(c) <= 0xF77A) else c
    for c in text
  )
  s = re.sub(r"¯\s*([aAiIıuUeEoO])", lambda m: _LATEX_MACRON_MAP[m.group(1)], s)
  s = re.sub(r"˙\s*([mMnN])", lambda m: _LATEX_OVERDOT_MAP[m.group(1)], s)
  s = re.sub(r"´\s*([sSaAeEiIoOuU])", lambda m: _LATEX_ACUTE_MAP.get(m.group(1), m.group(0)), s)
  s = re.sub(r"¨\s*([aAoOuUeEiI])", lambda m: unicodedata.normalize("NFC", m.group(1) + "\u0308"), s)
  s = re.sub(r"˜\s*([nNaAoO])", lambda m: unicodedata.normalize("NFC", m.group(1) + "\u0303"), s)
  s = re.sub(r"([rRlL])\s*˚", lambda m: UNDERDOT_MAP[m.group(1)], s)
  s = re.sub(r"˚\s*([rRlL])", lambda m: UNDERDOT_MAP[m.group(1)], s)
  # Lowercase or uppercase-followed-by-lowercase underdot (avoids English initials like D.C., H.P., M.B.)
  # Handle word-final h. / m. first so their trailing space is preserved cleanly.
  s = re.sub(r"(?<=[aāiīuūeēoō])([hm])\.(?=\s|$|[,;:)\]’”\|∥])", lambda m: UNDERDOT_MAP[m.group(1)], s)
  s = re.sub(r"([stdnrl])\.\s*(?=[a-zāīūṛḷṅñṭḍṇśṣḥ])", lambda m: UNDERDOT_MAP[m.group(1)], s)
  s = re.sub(r"([STDNRLHM])\.(?=[a-zāīūṛḷṅñṭḍṇśṣḥ])", lambda m: UNDERDOT_MAP[m.group(1)], s)
  s = re.sub(r"\s+(?=[ṃṅ])", "", s)
  return unicodedata.normalize("NFC", s)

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
  "URWPALLADIOSKT_CHAR_MAP",
  "URWPALLADIOSKT_FONT_FAMILIES",
  "decode_balaram_iast",
  "decode_indologist_glyph_name",
  "decode_latex_iast",
  "decode_transindic_combining",
  "decode_urwpalladioskt",
]
