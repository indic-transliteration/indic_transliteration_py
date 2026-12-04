"""Pure-Python converter for legacy 7-bit ``Shusha`` Devanāgarī fonts.

Data tables live in ``indic_transliteration/font_converter/data/shusha.toml``.
"""

from __future__ import annotations

from typing import Dict, Tuple

from indic_transliteration.font_converter import Converter
from indic_transliteration.font_converter._common import (
  DEV_DIGITS_TRANS,
  SENTINEL_I,
  SENTINEL_REPHA,
  cleanup_devanagari_sentinels,
  load_font_data,
  reorder_devanagari_repha,
  reorder_devanagari_short_i,
)

_DATA = load_font_data("shusha")

SHUSHA_FONT_FAMILIES: Tuple[str, ...] = tuple(_DATA["shusha_font_families"])
SHUSHA_HALF_MAP: Dict[str, str] = dict(_DATA["half_map"])
SHUSHA_FULL_MAP: Dict[str, str] = dict(_DATA["full_map"])


def decode_shusha(text: str, *, devanagari_digits: bool = False) -> str:
  """Decode legacy ``Shusha`` 7-bit ASCII Devanāgarī text to Unicode Devanāgarī."""
  if not text:
    return text

  out = []
  i = 0
  n = len(text)
  while i < n:
    ch = text[i]
    if ch == "i":
      out.append(SENTINEL_I)
      i += 1
      continue
    if ch == "-":
      out.append(SENTINEL_REPHA)
      i += 1
      continue
    if ch == "." and i + 1 < n and text[i + 1] == ".":
      out.append("॥")
      i += 2
      continue
    if ch == ".":
      out.append("।")
      i += 1
      continue
    if ch in SHUSHA_HALF_MAP:
      base = SHUSHA_HALF_MAP[ch]
      if i + 1 < n and text[i + 1] == "a":
        out.append(base[:-1])
        i += 2
      else:
        out.append(base)
        i += 1
      continue
    out.append(SHUSHA_FULL_MAP.get(ch, ch))
    i += 1

  s = "".join(out)
  s = s.replace("अाे", "ओ").replace("अाै", "औ").replace("अा", "आ")
  s = s.replace("ाे", "ो").replace("ाै", "ौ")
  s = s.replace("््र", "्र")
  s = reorder_devanagari_short_i(s)
  s = cleanup_devanagari_sentinels(reorder_devanagari_repha(s))
  # Shusha represents ई as इ + reph ('[-')
  s = s.replace("इर्", "ई")
  if devanagari_digits:
    s = s.translate(DEV_DIGITS_TRANS)
  return s


class ShushaConverter(Converter):
  """Pure-Python converter for legacy ``Shusha`` Devanāgarī text."""

  def __init__(self, *, devanagari_digits: bool = False):
    self.devanagari_digits = devanagari_digits

  def convert(self, text: str) -> str:
    return decode_shusha(text, devanagari_digits=self.devanagari_digits)


__all__ = [
  "SHUSHA_FONT_FAMILIES",
  "SHUSHA_FULL_MAP",
  "SHUSHA_HALF_MAP",
  "ShushaConverter",
  "decode_shusha",
]
