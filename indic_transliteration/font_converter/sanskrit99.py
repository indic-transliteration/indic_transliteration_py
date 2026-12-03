"""Pure-Python converter for Omkarananda Ashram ``Sanskrit 99`` / ``Sanskrit 98`` fonts.

Data tables live in ``indic_transliteration/font_converter/data/sanskrit99.toml``.
"""

from __future__ import annotations

from typing import Dict, Tuple

from indic_transliteration.font_converter import Converter
from indic_transliteration.font_converter._common import (
  DEV_DIGITS_TRANS,
  apply_ordered_replacements,
  cleanup_devanagari_sentinels,
  load_font_data,
  load_pairs,
  reorder_devanagari_repha,
  reorder_devanagari_short_i,
)

_DATA = load_font_data("sanskrit99")

SANSKRIT99_FONT_FAMILIES: Tuple[str, ...] = tuple(_DATA["sanskrit99_font_families"])
SANSKRIT98_FONT_FAMILIES: Tuple[str, ...] = tuple(_DATA["sanskrit98_font_families"])
_MULTI_SEQ: Tuple[Tuple[str, str], ...] = load_pairs(_DATA, "multi_seq")
SANSKRIT99_CHAR_MAP: Dict[str, str] = dict(_DATA["char_map"])

_TRANS_99 = str.maketrans(SANSKRIT99_CHAR_MAP)
_TRANS_98 = str.maketrans({**SANSKRIT99_CHAR_MAP, "-": "भ"})


def decode_sanskrit99(
  text: str,
  *,
  is_sanskrit98: bool = False,
  devanagari_digits: bool = True,
) -> str:
  """Decode Omkarananda ``Sanskrit 99`` / ``Sanskrit 98`` text to Unicode Devanāgarī."""
  if not text:
    return text

  s = apply_ordered_replacements(text, _MULTI_SEQ)
  s = s.translate(_TRANS_98 if is_sanskrit98 else _TRANS_99)
  s = reorder_devanagari_short_i(s)
  s = cleanup_devanagari_sentinels(reorder_devanagari_repha(s))
  s = s.replace("््", "्")
  if devanagari_digits:
    s = s.translate(DEV_DIGITS_TRANS)
  return s


class Sanskrit99Converter(Converter):
  """Pure-Python converter for Omkarananda ``Sanskrit 99`` encoded text."""

  def __init__(self, *, is_sanskrit98: bool = False, devanagari_digits: bool = True):
    self.is_sanskrit98 = is_sanskrit98
    self.devanagari_digits = devanagari_digits

  def convert(self, text: str) -> str:
    return decode_sanskrit99(
      text,
      is_sanskrit98=self.is_sanskrit98,
      devanagari_digits=self.devanagari_digits,
    )


class Sanskrit98Converter(Sanskrit99Converter):
  """Pure-Python converter for Omkarananda ``Sanskrit 98`` encoded text (``-`` -> ``भ``)."""

  def __init__(self, *, devanagari_digits: bool = True):
    super().__init__(is_sanskrit98=True, devanagari_digits=devanagari_digits)


__all__ = [
  "SANSKRIT98_FONT_FAMILIES",
  "SANSKRIT99_CHAR_MAP",
  "SANSKRIT99_FONT_FAMILIES",
  "Sanskrit98Converter",
  "Sanskrit99Converter",
  "decode_sanskrit99",
]
