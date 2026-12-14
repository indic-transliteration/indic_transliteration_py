"""Thin Python wrapper over `indic_transliteration._core` (`font_converter::sanskrit99`)."""

from __future__ import annotations

from indic_transliteration import _core
from indic_transliteration.font_converter import Converter
from indic_transliteration.font_converter._common import _CONSTS

SANSKRIT99_FONT_FAMILIES = _CONSTS["SANSKRIT99_FONT_FAMILIES"]
SANSKRIT98_FONT_FAMILIES = _CONSTS["SANSKRIT98_FONT_FAMILIES"]
SANSKRIT99_CHAR_MAP = _CONSTS["SANSKRIT99_CHAR_MAP"]


def decode_sanskrit99(
  text: str,
  *,
  is_sanskrit98: bool = False,
  devanagari_digits: bool = True,
) -> str:
  return _core.fc_decode_sanskrit99(text, is_sanskrit98, devanagari_digits)


class Sanskrit99Converter(Converter):
  def __init__(self, *, is_sanskrit98: bool = False, devanagari_digits: bool = True):
    self.is_sanskrit98 = is_sanskrit98
    self.devanagari_digits = devanagari_digits

  def convert(self, text: str) -> str:
    return _core.fc_decode_sanskrit99(text, self.is_sanskrit98, self.devanagari_digits)


class Sanskrit98Converter(Sanskrit99Converter):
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
