"""Thin Python wrapper over `indic_transliteration._core` (`font_converter::walkman_chanakya`)."""

from __future__ import annotations

from indic_transliteration import _core
from indic_transliteration.font_converter import Converter
from indic_transliteration.font_converter._common import _CONSTS

WALKMAN_CHANAKYA_FONT_FAMILIES = _CONSTS["WALKMAN_CHANAKYA_FONT_FAMILIES"]


def decode_walkman_chanakya(text: str, *, convert_digits: bool = False) -> str:
  return _core.fc_decode_walkman_chanakya(text, convert_digits)


class WalkmanChanakyaConverter(Converter):
  def __init__(self, *, convert_digits: bool = False):
    self.convert_digits = convert_digits

  def convert(self, text: str) -> str:
    return _core.fc_decode_walkman_chanakya(text, self.convert_digits)
