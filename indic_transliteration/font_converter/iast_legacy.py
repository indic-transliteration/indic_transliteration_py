"""Thin Python wrapper over `indic_transliteration._core` (`font_converter::iast_legacy`)."""

from __future__ import annotations

from indic_transliteration import _core
from indic_transliteration.font_converter import Converter
from indic_transliteration.font_converter._common import _CONSTS

BALARAM_FONT_FAMILIES = _CONSTS["BALARAM_FONT_FAMILIES"]
TRANSINDIC_FONT_FAMILIES = _CONSTS["TRANSINDIC_FONT_FAMILIES"]
INDOLOGIST_FONT_FAMILIES = _CONSTS["INDOLOGIST_FONT_FAMILIES"]
URWPALLADIOSKT_FONT_FAMILIES = _CONSTS["URWPALLADIOSKT_FONT_FAMILIES"]
BALARAM_CHAR_MAP = _CONSTS["BALARAM_CHAR_MAP"]
URWPALLADIOSKT_CHAR_MAP = _CONSTS["URWPALLADIOSKT_CHAR_MAP"]
GAUDIYA_WORD_FIXES = _CONSTS["GAUDIYA_WORD_FIXES"]
UNDERDOT_MAP = _CONSTS["UNDERDOT_MAP"]
OVERPRINT_MACRON_MAP = _CONSTS["OVERPRINT_MACRON_MAP"]
OVERPRINT_ACUTE_MAP = _CONSTS["OVERPRINT_ACUTE_MAP"]
INDOLOGIST_GLYPH_NAME_MAP = _CONSTS["INDOLOGIST_GLYPH_NAME_MAP"]


def decode_indologist_glyph_name(glyph_name: str):
  return _core.fc_decode_indologist_glyph_name(glyph_name)


def decode_urwpalladioskt(text: str) -> str:
  return _core.fc_decode_urwpalladioskt(text)


def decode_latex_iast(text: str) -> str:
  return _core.fc_decode_latex_iast(text)


def decode_balaram_iast(text: str) -> str:
  return _core.fc_decode_balaram_iast(text)


def decode_transindic_combining(text: str) -> str:
  return _core.fc_decode_transindic_combining(text)


class BalaramConverter(Converter):
  def convert(self, text: str) -> str:
    return _core.fc_decode_balaram_iast(text)


class TransIndicConverter(Converter):
  def convert(self, text: str) -> str:
    return _core.fc_decode_transindic_combining(text)


__all__ = [
  "BALARAM_CHAR_MAP",
  "BALARAM_FONT_FAMILIES",
  "BalaramConverter",
  "GAUDIYA_WORD_FIXES",
  "INDOLOGIST_FONT_FAMILIES",
  "INDOLOGIST_GLYPH_NAME_MAP",
  "OVERPRINT_ACUTE_MAP",
  "OVERPRINT_MACRON_MAP",
  "TRANSINDIC_FONT_FAMILIES",
  "TransIndicConverter",
  "UNDERDOT_MAP",
  "URWPALLADIOSKT_CHAR_MAP",
  "URWPALLADIOSKT_FONT_FAMILIES",
  "decode_balaram_iast",
  "decode_indologist_glyph_name",
  "decode_latex_iast",
  "decode_transindic_combining",
  "decode_urwpalladioskt",
]
