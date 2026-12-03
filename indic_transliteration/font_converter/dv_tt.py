"""Pure-Python converter for C-DAC ISM ``DV-TT*`` / ``SD-TT*`` legacy Devanāgarī fonts.

Data tables live in ``indic_transliteration/font_converter/data/dv_tt.toml``.
"""

from __future__ import annotations

import re
from typing import Dict, Tuple

from indic_transliteration.font_converter import Converter
from indic_transliteration.font_converter._common import (
  SENTINEL_I,
  SENTINEL_I_ANUSVARA,
  SENTINEL_I_REPHA,
  SENTINEL_I_REPHA_ANUSVARA,
  SENTINEL_REPHA,
  apply_ordered_replacements,
  cleanup_devanagari_sentinels,
  load_font_data,
  load_pairs,
  reorder_devanagari_repha,
  reorder_devanagari_short_i,
)

_DATA = load_font_data("dv_tt")

DV_TT_FONT_FAMILIES: Tuple[str, ...] = tuple(_DATA["dv_tt_font_families"])
SD_TT_FONT_FAMILIES: Tuple[str, ...] = tuple(_DATA["sd_tt_font_families"])
SD_TT_CHAR_MAP: Dict[str, str] = dict(_DATA["sd_tt_char_map"])
DEVA_SUPPLEMENTAL_CHAR_MAP: Dict[str, str] = dict(_DATA["deva_supplemental_char_map"])
_SD_TT_FULL_REPLACEMENTS: Tuple[Tuple[str, str], ...] = load_pairs(_DATA, "sd_tt_full_replacements")
_REPLACEMENTS: Tuple[Tuple[str, str], ...] = load_pairs(_DATA, "replacements")


def decode_dv_tt(text: str, *, vedic: bool = False) -> str:
  """Convert C-DAC ISM ``DV-TT*`` legacy Devanāgarī text to Unicode Devanāgarī."""
  if not text:
    return ""
  s = text
  if vedic:
    s = s.replace("ÉS", "॒").replace("ÉM", "॑").replace("«", "ꣳ")

  s = apply_ordered_replacements(s, _REPLACEMENTS)
  s = reorder_devanagari_short_i(s)
  # Any remaining unattached i+repha sentinel degrades to ि + repha before repha pass.
  s = (
    s.replace(SENTINEL_I, "ि")
    .replace(SENTINEL_I_ANUSVARA, "िं")
    .replace(SENTINEL_I_REPHA, "ि" + SENTINEL_REPHA)
    .replace(SENTINEL_I_REPHA_ANUSVARA, "िं" + SENTINEL_REPHA)
  )
  s = cleanup_devanagari_sentinels(reorder_devanagari_repha(s, wide_matras=True))

  if vedic:
    s = re.sub(r"([॒॑]+)([ािीुूृेैोौंःँ]+)", r"\2\1", s)
    s = re.sub(r"([॒॑]+)(्र|्य)", r"\2\1", s)
  s = re.sub(r"([ंँ]+)([ािीुूृॄॅेैोौ]+)", r"\2\1", s)
  return s


def decode_sd_tt(text: str, *, full: bool = False) -> str:
  """Convert C-DAC ``SD-TT*`` Sanskrit Devanāgarī glyphs to Unicode Devanāgarī."""
  if not text:
    return ""
  if not full:
    return "".join(SD_TT_CHAR_MAP.get(ch, ch) for ch in text)
  return decode_dv_tt(apply_ordered_replacements(text, _SD_TT_FULL_REPLACEMENTS))


def decode_deva_supplemental(text: str) -> str:
  """Decode a short supplemental ``Deva`` conjunct span paired with ``SD-TTSurekh``."""
  if not text:
    return text
  if text in DEVA_SUPPLEMENTAL_CHAR_MAP:
    return DEVA_SUPPLEMENTAL_CHAR_MAP[text]
  st = text.strip()
  if st in DEVA_SUPPLEMENTAL_CHAR_MAP:
    return text.replace(st, DEVA_SUPPLEMENTAL_CHAR_MAP[st])
  return text


class DvTtConverter(Converter):
  """Pure-Python :class:`Converter` for C-DAC ISM ``DV-TT*`` / ``SD-TT*`` fonts."""

  def __init__(self, *, vedic: bool = False):
    self.vedic = vedic

  def convert(self, text: str) -> str:
    return decode_dv_tt(text, vedic=self.vedic)


DvTtSurekhConverter = DvTtConverter

__all__ = [
  "DEVA_SUPPLEMENTAL_CHAR_MAP",
  "DV_TT_FONT_FAMILIES",
  "DvTtConverter",
  "DvTtSurekhConverter",
  "SD_TT_CHAR_MAP",
  "SD_TT_FONT_FAMILIES",
  "decode_deva_supplemental",
  "decode_dv_tt",
  "decode_sd_tt",
]
