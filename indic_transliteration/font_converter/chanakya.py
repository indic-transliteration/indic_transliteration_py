"""Pure-Python converter for Summit Indica ``Chanakya`` / ``Natraj`` (MacRoman) Devanāgarī fonts.

Data tables live in ``indic_transliteration/font_converter/data/chanakya.toml``.
"""

from __future__ import annotations

import re
from typing import Dict, Tuple

from indic_transliteration.font_converter import Converter
from indic_transliteration.font_converter._common import (
  DEV_DIGITS_TRANS,
  SENTINEL_REPHA,
  SENTINEL_REPHA_ANUSVARA,
  cleanup_devanagari_sentinels,
  compose_devanagari_vowels,
  load_font_data,
  reorder_devanagari_repha,
  reorder_devanagari_short_i,
)

_DATA = load_font_data("chanakya")

CHANAKYA_FONT_FAMILIES: Tuple[str, ...] = tuple(_DATA["font_families"])
CHANAKYA_CHAR_MAP: Dict[str, str] = dict(_DATA["char_map"])
_CHANAKYA_TRANS = str.maketrans(CHANAKYA_CHAR_MAP)

_RE_NUKTA_SWAP = re.compile(r"([\u093e-\u094d])\u093c")
_RE_MARK_BEFORE_MATRA = re.compile(r"([\u0901\u0902])([\u093e-\u094c\u0962\u0963])")
_RE_MATRA_BEFORE_RAKAR = re.compile(r"([\u093e-\u094c])(\u094d\u0930)")


def decode_chanakya(text: str, *, devanagari_digits: bool = False) -> str:
  """Decode Summit Indica ``Chanakya`` / ``Natraj`` (MacRoman) text to Unicode Devanāgarī."""
  if not text:
    return text

  out = text.translate(_CHANAKYA_TRANS)
  # 1. Collapse half-consonant + aa-matra BEFORE short-i reordering (e.g. ÁÉÊ -> घि).
  out = re.sub(r"्{2,}", "्", out.replace("्ा", "")).replace("ृृ", "ॄ")
  # 2. Reorder pre-base short-i / i+repha over clusters.
  out = reorder_devanagari_short_i(out)
  # 3. Fix matra-before-rakar and mark-before-matra, then compose vowels.
  out = _RE_MATRA_BEFORE_RAKAR.sub(r"\2\1", out)
  out = _RE_MARK_BEFORE_MATRA.sub(r"\2\1", out)
  out = compose_devanagari_vowels(out)
  out = out.replace(f"इ{SENTINEL_REPHA}", "ई").replace(f"इ{SENTINEL_REPHA_ANUSVARA}", "ईं")
  # 4. Fix nukta order, reorder post-cluster repha, and clean stray sentinels.
  out = _RE_NUKTA_SWAP.sub(r"़\1", out)
  out = cleanup_devanagari_sentinels(reorder_devanagari_repha(out))

  if devanagari_digits:
    out = out.translate(DEV_DIGITS_TRANS)
  return out


class ChanakyaConverter(Converter):
  """Pure-Python converter for Summit Indica ``Chanakya`` / ``Natraj`` (MacRoman) text."""

  def __init__(self, devanagari_digits: bool = False):
    self.devanagari_digits = devanagari_digits

  def convert(self, text: str) -> str:
    return decode_chanakya(text, devanagari_digits=self.devanagari_digits)
