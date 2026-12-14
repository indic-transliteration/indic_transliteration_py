"""Thin Python wrapper over `indic_transliteration._core` (`font_converter::shree_dev7`)."""

from __future__ import annotations

from indic_transliteration import _core
from indic_transliteration.font_converter import Converter
from indic_transliteration.font_converter._common import _CONSTS

SHREE_DEV7_FONT_FAMILIES = _CONSTS["SHREE_DEV7_FONT_FAMILIES"]


def decode_shree_dev7(text: str, *, convert_digits: bool = False) -> str:
  return _core.fc_decode_shree_dev7(text, convert_digits)


class ShreeDev7Converter(Converter):
  def __init__(self, *, convert_digits: bool = False):
    self.convert_digits = convert_digits

  def convert(self, text: str) -> str:
    return _core.fc_decode_shree_dev7(text, self.convert_digits)


__all__ = [
  "SHREE_DEV7_FONT_FAMILIES",
  "ShreeDev7Converter",
  "decode_shree_dev7",
]
