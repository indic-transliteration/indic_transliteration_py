"""Thin Python wrapper over `indic_transliteration._core` (`font_converter::shusha`)."""

from __future__ import annotations

from indic_transliteration import _core
from indic_transliteration.font_converter import Converter
from indic_transliteration.font_converter._common import _CONSTS

SHUSHA_FONT_FAMILIES = _CONSTS["SHUSHA_FONT_FAMILIES"]
SHUSHA_HALF_MAP = _CONSTS["SHUSHA_HALF_MAP"]
SHUSHA_FULL_MAP = _CONSTS["SHUSHA_FULL_MAP"]


def decode_shusha(text: str, *, devanagari_digits: bool = False) -> str:
  return _core.fc_decode_shusha(text, devanagari_digits)


class ShushaConverter(Converter):
  def __init__(self, *, devanagari_digits: bool = False):
    self.devanagari_digits = devanagari_digits

  def convert(self, text: str) -> str:
    return _core.fc_decode_shusha(text, self.devanagari_digits)


__all__ = [
  "SHUSHA_FONT_FAMILIES",
  "SHUSHA_FULL_MAP",
  "SHUSHA_HALF_MAP",
  "ShushaConverter",
  "decode_shusha",
]
