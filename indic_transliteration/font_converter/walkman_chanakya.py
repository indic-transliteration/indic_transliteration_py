"""Pure-Python converter for ``Walkman-Chanakya-905`` (and 901/902) Devanāgarī fonts.

Data tables live in ``indic_transliteration/font_converter/data/walkman_chanakya.toml``.
"""

from __future__ import annotations

import re
from typing import Tuple

from indic_transliteration.font_converter import Converter
from indic_transliteration.font_converter._common import (
  DEV_DIGITS_TRANS,
  SENTINEL_I,
  SENTINEL_I_ANUSVARA,
  SENTINEL_REPHA,
  apply_ordered_replacements,
  cleanup_devanagari_sentinels,
  load_font_data,
  load_pairs,
  reorder_devanagari_repha,
  reorder_devanagari_short_i,
)

_DATA = load_font_data("walkman_chanakya")

WALKMAN_CHANAKYA_FONT_FAMILIES: Tuple[str, ...] = tuple(_DATA["font_families"])
_REPLACEMENTS: Tuple[Tuple[str, str], ...] = load_pairs(_DATA, "replacements")


def decode_walkman_chanakya(text: str, *, convert_digits: bool = False) -> str:
  """Convert a ``Walkman-Chanakya-901/905`` string to Unicode Devanāgarī."""
  if not text:
    return text

  out = text
  # Remove stray spaces immediately before dependent vowel signs / right-hooks.
  out = re.sub(r" ([kzsSqwWa¡`±ZQ+‚¨®©h¢ˇ%•∙·~ÈÊ›õ])", r"\1", out)
  # Pull right-hook 'Q', nukta '+', and rakāra 'ª' before intervening matras/halant.
  out = re.sub(r"([ZzsSqwa¡`~]+)Q", r"Q\1", out)
  out = re.sub(r"([ZzsSqwa¡`]+)\+", r"+\1", out)
  out = re.sub(r"([ZzsSqwa¡`]+)ª", r"्र\1", out)

  out = apply_ordered_replacements(out, _REPLACEMENTS)

  # Convert remaining short-i and repha markers into sentinels.
  out = (
    out.replace("¯", SENTINEL_I)
    .replace("f", SENTINEL_I)
    .replace("Ł", "र्" + SENTINEL_I)
    .replace("Ż", SENTINEL_I_ANUSVARA)
    .replace("Z", SENTINEL_REPHA)
  )

  out = reorder_devanagari_short_i(out)
  out = cleanup_devanagari_sentinels(reorder_devanagari_repha(out, wide_matras=True))

  # Fix misordered vowel+rakāra, anusvāra/candrabindu before vowel sign, duplicate vowel signs, decimal dots.
  out = re.sub(r"([ािीुूृेैोौ])(्र)", r"\2\1", out)
  out = re.sub(r"([ंँ॰])([ािीुूृेैोौ])", r"\2\1", out)
  out = re.sub(r"([ािीुूृेैोौंँ])([ािीुूृेैोौ])", r"\1", out)
  out = re.sub(r"([0-9])ण्", r"\1.", out)
  out = re.sub(r"ण्([0-9])", r".\1", out)

  if convert_digits:
    out = out.translate(DEV_DIGITS_TRANS)
  return out


class WalkmanChanakyaConverter(Converter):
  """Converter for ``Walkman-Chanakya-905`` (and 901/902) legacy Devanāgarī fonts."""

  def __init__(self, *, convert_digits: bool = False):
    self.convert_digits = convert_digits

  def convert(self, text: str) -> str:
    return decode_walkman_chanakya(text, convert_digits=self.convert_digits)
