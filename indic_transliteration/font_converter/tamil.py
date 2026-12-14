"""Thin Python wrapper over `indic_transliteration._core` (`font_converter::tamil`)."""

from __future__ import annotations

from typing import Dict, Optional, Sequence, Tuple

from indic_transliteration import _core
from indic_transliteration.font_converter import Converter
from indic_transliteration.font_converter._common import _CONSTS

TAM_FONT_FAMILIES = _CONSTS["TAM_FONT_FAMILIES"]
INAI_FONT_FAMILIES = _CONSTS["INAI_FONT_FAMILIES"]
MYLAI_SRI_FONT_FAMILIES = _CONSTS["MYLAI_SRI_FONT_FAMILIES"]
ADHAWIN_FONT_FAMILIES = _CONSTS["ADHAWIN_FONT_FAMILIES"]
TM_TT_FONT_FAMILIES = _CONSTS["TM_TT_FONT_FAMILIES"]
BAMINI_FONT_FAMILIES = _CONSTS["BAMINI_FONT_FAMILIES"]
VANAVIL_FONT_FAMILIES = _CONSTS["VANAVIL_FONT_FAMILIES"]
SUNTOMMY_FONT_FAMILIES = _CONSTS["SUNTOMMY_FONT_FAMILIES"]

TAM_CHAR_MAP = _CONSTS["TAM_CHAR_MAP"]
INAI_BASE_CHAR_MAP = _CONSTS["INAI_BASE_CHAR_MAP"]
INAI_CID_CHAR_MAP = _CONSTS["INAI_CID_CHAR_MAP"]
INAI_WINANSI_CHAR_MAP = _CONSTS["INAI_WINANSI_CHAR_MAP"]
MYLAI_SRI_CHAR_MAP = _CONSTS["MYLAI_SRI_CHAR_MAP"]
ADHAWIN_CHAR_MAP = _CONSTS["ADHAWIN_CHAR_MAP"]
TM_TT_CHAR_MAP = _CONSTS["TM_TT_CHAR_MAP"]
BAMINI_CHAR_MAP = _CONSTS["BAMINI_CHAR_MAP"]
VANAVIL_CHAR_MAP = _CONSTS["VANAVIL_CHAR_MAP"]
SUNTOMMY_CHAR_MAP = _CONSTS["SUNTOMMY_CHAR_MAP"]
EGRANTAMIL_GLYPH_NAME_MAP = _CONSTS["EGRANTAMIL_GLYPH_NAME_MAP"]
LATHA_GLYPH_NAME_MAP = _CONSTS["LATHA_GLYPH_NAME_MAP"]
LATHA_PDF_LIGATURE_MAP = _CONSTS["LATHA_PDF_LIGATURE_MAP"]
NIRMALA_TAMIL_GLYPH_MAP = _CONSTS["NIRMALA_TAMIL_GLYPH_MAP"]
ARIAL_UNICODE_TAMIL_GLYPH_MAP = _CONSTS["ARIAL_UNICODE_TAMIL_GLYPH_MAP"]


def decode_latha_glyph_name(glyph_name: str) -> Optional[str]:
  return _core.fc_decode_latha_glyph_name(glyph_name)


def decode_tam_tamil(text: str) -> str:
  return _core.fc_decode_tam_tamil(text)


def reorder_tamil_visual(text: str) -> str:
  return _core.fc_reorder_tamil_visual(text)


def decode_arial_unicode_tamil(text: str) -> str:
  return _core.fc_decode_arial_unicode_tamil(text)


def decode_latha_pdf_tamil(text: str) -> str:
  return _core.fc_decode_latha_pdf_tamil(text)


def decode_egrantamil(text: str, char_map: Optional[Dict[str, str]] = None) -> str:
  return _core.fc_decode_egrantamil(text, char_map)


def reorder_inai_tamil_sentinels(text: str) -> str:
  return _core.fc_reorder_inai_tamil_sentinels(text)


def decode_inai_tamil(text: str, winansi_subset: bool = False, reorder: bool = True) -> str:
  return _core.fc_decode_inai_tamil(text, winansi_subset, reorder)


def decode_mylai_sri_tamil(text: str) -> str:
  return _core.fc_decode_mylai_sri_tamil(text)


def decode_adhawin_tamil(text: str) -> str:
  return _core.fc_decode_adhawin_tamil(text)


def decode_inai_tamil_runs(runs: Sequence[Tuple[str, bool]]) -> str:
  return _core.fc_decode_inai_tamil_runs(list(runs))


def decode_tscii_tamil(text: str) -> str:
  return _core.fc_decode_tscii_tamil(text)


def decode_tm_tt_tamil(text: str) -> str:
  return _core.fc_decode_tm_tt_tamil(text)


def decode_bamini_tamil(text: str, *, divya_variant: bool = False) -> str:
  return _core.fc_decode_bamini_tamil(text, divya_variant)


def decode_vanavil_tamil(text: str) -> str:
  return _core.fc_decode_vanavil_tamil(text)


def decode_suntommy_tamil(text: str) -> str:
  return _core.fc_decode_suntommy_tamil(text)


class TamConverter(Converter):
  def convert(self, text: str) -> str:
    return _core.fc_decode_tam_tamil(text)


class InaiTamilConverter(Converter):
  def __init__(self, winansi_subset: bool = False):
    self.winansi_subset = winansi_subset

  def convert(self, text: str) -> str:
    return _core.fc_decode_inai_tamil(text, self.winansi_subset, True)


class EGrantamilConverter(Converter):
  def __init__(self, char_map: Optional[Dict[str, str]] = None):
    self.char_map = dict(char_map) if char_map else None

  def convert(self, text: str) -> str:
    return _core.fc_decode_egrantamil(text, self.char_map)


class MylaiSriConverter(Converter):
  def convert(self, text: str) -> str:
    return _core.fc_decode_mylai_sri_tamil(text)


class AdhawinTamilConverter(Converter):
  def convert(self, text: str) -> str:
    return _core.fc_decode_adhawin_tamil(text)


class TsciiConverter(TamConverter):
  pass


class TmTtTamilConverter(Converter):
  def convert(self, text: str) -> str:
    return _core.fc_decode_tm_tt_tamil(text)


class BaminiTamilConverter(Converter):
  def __init__(self, divya_variant: bool = False):
    self.divya_variant = divya_variant

  def convert(self, text: str) -> str:
    return _core.fc_decode_bamini_tamil(text, self.divya_variant)


class VanavilTamilConverter(Converter):
  def convert(self, text: str) -> str:
    return _core.fc_decode_vanavil_tamil(text)


class SunTommyTamilConverter(Converter):
  def convert(self, text: str) -> str:
    return _core.fc_decode_suntommy_tamil(text)
