"""Pure-Python converter for Modular Infotech ``SHREE-DEV7`` legacy Devanāgarī fonts.

Data tables live in ``indic_transliteration/font_converter/data/shree_dev7.toml``.
"""

from __future__ import annotations

import re
from typing import Dict, Tuple

from indic_transliteration.font_converter import Converter
from indic_transliteration.font_converter._common import (
  DEV_CONS,
  DEV_DIGITS_TRANS,
  SENTINEL_DOLLAR_STEM,
  SENTINEL_REPHA,
  SENTINEL_REPHA_ANUSVARA,
  apply_ordered_replacements,
  cleanup_devanagari_sentinels,
  load_font_data,
  load_pairs,
  reorder_devanagari_repha,
  reorder_devanagari_short_i,
)

_DATA = load_font_data("shree_dev7")

SHREE_DEV7_FONT_FAMILIES: Tuple[str, ...] = tuple(_DATA["font_families"])
_MULTI_REPLACEMENTS: Tuple[Tuple[str, str], ...] = load_pairs(_DATA, "multi_replacements")
_SINGLE_REPLACEMENTS: Tuple[Tuple[str, str], ...] = load_pairs(_DATA, "single_replacements")
_SINGLE_MAP: Dict[str, str] = dict(_SINGLE_REPLACEMENTS)

_DOLLAR_STEM_RE = re.compile(
  rf"([कफ]्|क्त्|क्व्|क्क्)"
  rf"([ुूृॄेैोौंँ्र{SENTINEL_REPHA}{SENTINEL_REPHA_ANUSVARA}]*)"
  rf"{SENTINEL_DOLLAR_STEM}"
)
_NUKTA_BEFORE_CONS_RE = re.compile(rf"़({DEV_CONS})")


def decode_shree_dev7(text: str, *, convert_digits: bool = False) -> str:
  """Convert Modular Infotech ``SHREE-DEV7-*`` legacy text to Unicode Devanāgarī."""
  if not text:
    return ""
  s = apply_ordered_replacements(text, _MULTI_REPLACEMENTS)
  s = "".join(_SINGLE_MAP.get(ch, ch) for ch in s)

  # Resolve '$' right-stem completions for क्/फ्/क्त्/क्व्/क्क् across medial matras/marks.
  s = _DOLLAR_STEM_RE.sub(lambda m: m.group(1)[:-1] + m.group(2), s)
  s = s.replace(SENTINEL_DOLLAR_STEM, "")
  s = re.sub(r"([कफ]्|क्त्|क्व्|क्क्)(?=[ुूृॄेैोौ])", lambda m: m.group(1)[:-1], s)

  s = _NUKTA_BEFORE_CONS_RE.sub(r"\1़", s)
  s = s.replace("्ा", "")
  s = (
    s.replace("ाॅ", "ॉ")
    .replace("ांे", "ों")
    .replace("ांै", "ौं")
    .replace("ाे", "ो")
    .replace("ाै", "ौ")
    .replace("ाें", "ों")
    .replace("ाैं", "ौं")
    .replace("््", "्")
  )

  s = reorder_devanagari_short_i(s)
  s = cleanup_devanagari_sentinels(reorder_devanagari_repha(s, wide_matras=True))
  s = re.sub(r"([ंँ]+)([ािीुूृॄॅेैोौ]+)", r"\2\1", s)
  if convert_digits:
    s = s.translate(DEV_DIGITS_TRANS)
  return s


class ShreeDev7Converter(Converter):
  """Pure-Python :class:`Converter` for Modular Infotech ``SHREE-DEV7`` fonts."""

  def __init__(self, *, convert_digits: bool = False):
    self.convert_digits = convert_digits

  def convert(self, text: str) -> str:
    return decode_shree_dev7(text, convert_digits=self.convert_digits)


__all__ = [
  "SHREE_DEV7_FONT_FAMILIES",
  "ShreeDev7Converter",
  "decode_shree_dev7",
]
