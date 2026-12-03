"""Pure-Python converter for ``APS-DV-*`` legacy Devanāgarī fonts.

Data tables live in ``indic_transliteration/font_converter/data/aps_dv.toml``.
"""

from __future__ import annotations

import re
from typing import Tuple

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

_DATA = load_font_data("aps_dv")

APS_DV_FONT_FAMILIES: Tuple[str, ...] = tuple(_DATA["font_families"])
_REPLACEMENTS: Tuple[Tuple[str, str], ...] = load_pairs(_DATA, "replacements")
_CLEANUP_REPLACEMENTS: Tuple[Tuple[str, str], ...] = load_pairs(_DATA, "cleanup_replacements")


def decode_aps_dv(text: str, *, convert_digits: bool = False) -> str:
  """Convert an ``APS-DV-*`` legacy Devanāgarī string to Unicode Devanāgarī."""
  if not text:
    return text

  # Handle stray half-क/फ right-hook 'â' after any intervening matras/halant (e.g. 'kegâ', 'kedâ', 'keâ&').
  out = re.sub(r"([dgtbswW@&]+)â", r"â\1", text)
  out = apply_ordered_replacements(out, _REPLACEMENTS)
  # Convert colon ':' attached to Devanagari text into visarga 'ः'.
  out = re.sub(r"(?<=[\u0900-\u0963]):", "ः", out)
  out = apply_ordered_replacements(out, _CLEANUP_REPLACEMENTS)
  out = reorder_devanagari_short_i(out)
  out = cleanup_devanagari_sentinels(reorder_devanagari_repha(out, wide_matras=True))
  # Second cleanup pass after reordering (e.g., if 'ि' landed before 'ा' or vowel combos formed).
  out = apply_ordered_replacements(out, _CLEANUP_REPLACEMENTS)
  if convert_digits:
    out = out.translate(DEV_DIGITS_TRANS)
  return out


class ApsDvConverter(Converter):
  """Pure-Python converter for ``APS-DV-*`` legacy Devanāgarī text."""

  def __init__(self, *, convert_digits: bool = False):
    self.convert_digits = convert_digits

  def convert(self, text: str) -> str:
    return decode_aps_dv(text, convert_digits=self.convert_digits)
