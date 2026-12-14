"""Thin Python wrapper over `indic_transliteration._core` (`font_converter::anu_telugu`)."""

from __future__ import annotations

from indic_transliteration import _core
from indic_transliteration.font_converter import Converter
from indic_transliteration.font_converter._common import _CONSTS

ANU_TELUGU_FONT_FAMILIES = _CONSTS["ANU_TELUGU_FONT_FAMILIES"]


def decode_anu_telugu(text: str) -> str:
  return _core.fc_decode_anu_telugu(text)


class AnuTeluguConverter(Converter):
  def convert(self, text: str) -> str:
    return _core.fc_decode_anu_telugu(text)


def is_anu_telugu_font(font_name: str) -> bool:
  return _core.fc_is_anu_telugu_font(font_name)
