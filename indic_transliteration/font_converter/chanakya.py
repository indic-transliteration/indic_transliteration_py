"""Thin Python wrapper over `indic_transliteration._core` (`font_converter::chanakya`)."""

from __future__ import annotations

from indic_transliteration import _core
from indic_transliteration.font_converter import Converter
from indic_transliteration.font_converter._common import _CONSTS

CHANAKYA_FONT_FAMILIES = _CONSTS["CHANAKYA_FONT_FAMILIES"]
CHANAKYA_CHAR_MAP = _CONSTS["CHANAKYA_CHAR_MAP"]


def decode_chanakya(text: str, *, devanagari_digits: bool = False) -> str:
  return _core.fc_decode_chanakya(text, devanagari_digits)


class ChanakyaConverter(Converter):
  def __init__(self, devanagari_digits: bool = False):
    self.devanagari_digits = devanagari_digits

  def convert(self, text: str) -> str:
    return _core.fc_decode_chanakya(text, self.devanagari_digits)
