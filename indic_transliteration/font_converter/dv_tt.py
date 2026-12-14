"""Thin Python wrapper over `indic_transliteration._core` (`font_converter::dv_tt`)."""

from __future__ import annotations

from indic_transliteration import _core
from indic_transliteration.font_converter import Converter
from indic_transliteration.font_converter._common import _CONSTS

DV_TT_FONT_FAMILIES = _CONSTS["DV_TT_FONT_FAMILIES"]
SD_TT_FONT_FAMILIES = _CONSTS["SD_TT_FONT_FAMILIES"]
SD_TT_CHAR_MAP = _CONSTS["SD_TT_CHAR_MAP"]
DEVA_SUPPLEMENTAL_CHAR_MAP = _CONSTS["DEVA_SUPPLEMENTAL_CHAR_MAP"]


def decode_dv_tt(text: str, *, vedic: bool = False) -> str:
  return _core.fc_decode_dv_tt(text, vedic)


def decode_sd_tt(text: str, *, full: bool = False) -> str:
  return _core.fc_decode_sd_tt(text, full)


def decode_deva_supplemental(text: str) -> str:
  return _core.fc_decode_deva_supplemental(text)


class DvTtConverter(Converter):
  def __init__(self, *, vedic: bool = False):
    self.vedic = vedic

  def convert(self, text: str) -> str:
    return _core.fc_decode_dv_tt(text, self.vedic)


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
