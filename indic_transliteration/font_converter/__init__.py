"""Legacy font converters backed by the `font_converter` Rust crate (`_core`)."""

from __future__ import annotations

import logging
from typing import Dict, Optional, Sequence, Tuple

from indic_transliteration import _core

_CONSTS = _core.fc_constants()

# Font-family tuples & char/glyph maps (from font_converter Rust crate TOML tables)
ANU_TELUGU_FONT_FAMILIES = _CONSTS["ANU_TELUGU_FONT_FAMILIES"]
APS_DV_FONT_FAMILIES = _CONSTS["APS_DV_FONT_FAMILIES"]
CHANAKYA_FONT_FAMILIES = _CONSTS["CHANAKYA_FONT_FAMILIES"]
CHANAKYA_CHAR_MAP = _CONSTS["CHANAKYA_CHAR_MAP"]
DV_TT_FONT_FAMILIES = _CONSTS["DV_TT_FONT_FAMILIES"]
SD_TT_FONT_FAMILIES = _CONSTS["SD_TT_FONT_FAMILIES"]
SD_TT_CHAR_MAP = _CONSTS["SD_TT_CHAR_MAP"]
DEVA_SUPPLEMENTAL_CHAR_MAP = _CONSTS["DEVA_SUPPLEMENTAL_CHAR_MAP"]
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
KRUTIDEV_FONT_FAMILIES = _CONSTS["KRUTIDEV_FONT_FAMILIES"]
NEONATRAJ_FONT_FAMILIES = _CONSTS["NEONATRAJ_FONT_FAMILIES"]
ARIAL_UNICODE_DEVANAGARI_GLYPH_MAP: Dict[str, str] = dict(_CONSTS["ARIAL_UNICODE_DEVANAGARI_GLYPH_MAP"])
SANSKRIT99_FONT_FAMILIES = _CONSTS["SANSKRIT99_FONT_FAMILIES"]
SANSKRIT98_FONT_FAMILIES = _CONSTS["SANSKRIT98_FONT_FAMILIES"]
SANSKRIT99_CHAR_MAP = _CONSTS["SANSKRIT99_CHAR_MAP"]
SHREE_DEV7_FONT_FAMILIES = _CONSTS["SHREE_DEV7_FONT_FAMILIES"]
SHUSHA_FONT_FAMILIES = _CONSTS["SHUSHA_FONT_FAMILIES"]
SHUSHA_HALF_MAP = _CONSTS["SHUSHA_HALF_MAP"]
SHUSHA_FULL_MAP = _CONSTS["SHUSHA_FULL_MAP"]
VELTHUIS_DVNG_FONT_FAMILIES = _CONSTS["VELTHUIS_DVNG_FONT_FAMILIES"]
VELTHUIS_DVNG_GLYPH_NAME_MAP = _CONSTS["VELTHUIS_DVNG_GLYPH_NAME_MAP"]
WALKMAN_CHANAKYA_FONT_FAMILIES = _CONSTS["WALKMAN_CHANAKYA_FONT_FAMILIES"]
TAM_FONT_FAMILIES = _CONSTS["TAM_FONT_FAMILIES"]
INAI_FONT_FAMILIES = _CONSTS["INAI_FONT_FAMILIES"]
MYLAI_SRI_FONT_FAMILIES = _CONSTS["MYLAI_SRI_FONT_FAMILIES"]
ADHAWIN_FONT_FAMILIES = _CONSTS["ADHAWIN_FONT_FAMILIES"]
TM_TT_FONT_FAMILIES = _CONSTS["TM_TT_FONT_FAMILIES"]
BAMINI_FONT_FAMILIES = _CONSTS["BAMINI_FONT_FAMILIES"]
VANAVIL_FONT_FAMILIES = _CONSTS["VANAVIL_FONT_FAMILIES"]
SUNTOMMY_FONT_FAMILIES = _CONSTS["SUNTOMMY_FONT_FAMILIES"]
SHREE_TAM_FONT_FAMILIES = _CONSTS["SHREE_TAM_FONT_FAMILIES"]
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
SHREE_TAM_CHAR_MAP = _CONSTS["SHREE_TAM_CHAR_MAP"]
EGRANTAMIL_GLYPH_NAME_MAP = _CONSTS["EGRANTAMIL_GLYPH_NAME_MAP"]
LATHA_GLYPH_NAME_MAP = _CONSTS["LATHA_GLYPH_NAME_MAP"]
LATHA_PDF_LIGATURE_MAP = _CONSTS["LATHA_PDF_LIGATURE_MAP"]
NIRMALA_TAMIL_GLYPH_MAP = _CONSTS["NIRMALA_TAMIL_GLYPH_MAP"]
ARIAL_UNICODE_TAMIL_GLYPH_MAP = _CONSTS["ARIAL_UNICODE_TAMIL_GLYPH_MAP"]


def is_ascii(word):
  count_ascii = sum(1 if ord(c) < 128 else 0 for c in word)
  return count_ascii > 0.7 * len(word)


class Converter(object):

  def _replace_line(self, line):
    if line.strip() == "":
      return line
    words = line.split(' ')
    line = ' '.join(self.convert(w) if not is_ascii(w) else w for w in words)
    return line.strip() + "  \n"

  def convert(self, text):
    pass

  def convert_mixed(self, input_file, out_file):
    with open(input_file, 'r', encoding='utf-8') as f:
      with open(out_file, 'w', encoding='utf-8') as of:
        for line in f.readlines():
          outline = self._replace_line(line=line)
          logging.debug(outline)
          of.write(outline)


def matches_font_family(font_name: str, families, *, exclude=()) -> bool:
  return _core.fc_matches_font_family(font_name, list(families), list(exclude))


# Decode functions
def decode_anu_telugu(text: str) -> str:
  return _core.fc_decode_anu_telugu(text)


def is_anu_telugu_font(font_name: str) -> bool:
  return _core.fc_is_anu_telugu_font(font_name)


def decode_aps_dv(text: str, *, convert_digits: bool = False) -> str:
  return _core.fc_decode_aps_dv(text, convert_digits)


def decode_chanakya(text: str, *, devanagari_digits: bool = False) -> str:
  return _core.fc_decode_chanakya(text, devanagari_digits)


def decode_neonatraj(text: str) -> str:
  return _core.fc_decode_neonatraj(text)


def decode_known_font_text(font_name: str, text: str, flags: int = 0) -> Optional[str]:
  return _core.fc_decode_known_font_text(font_name, text, flags)


def decode_dv_tt(text: str, *, vedic: bool = False) -> str:
  return _core.fc_decode_dv_tt(text, vedic)


def decode_sd_tt(text: str, *, full: bool = False) -> str:
  return _core.fc_decode_sd_tt(text, full)


def decode_deva_supplemental(text: str) -> str:
  return _core.fc_decode_deva_supplemental(text)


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


def to_iast(text: str) -> str:
  return _core.fc_gaudiya_to_iast(text)


def kru2uni(kru_text):
  if isinstance(kru_text, bytes):
    try:
      kru_text = kru_text.decode("utf-8")
    except UnicodeDecodeError:
      kru_text = kru_text.decode("unicode_escape")
  return _core.fc_kru2uni(kru_text)


def decode_sanskrit99(text: str, *, is_sanskrit98: bool = False, devanagari_digits: bool = True) -> str:
  return _core.fc_decode_sanskrit99(text, is_sanskrit98, devanagari_digits)


def decode_shree_dev7(text: str, *, convert_digits: bool = False) -> str:
  return _core.fc_decode_shree_dev7(text, convert_digits)


def decode_shusha(text: str, *, devanagari_digits: bool = False) -> str:
  return _core.fc_decode_shusha(text, devanagari_digits)


def decode_velthuis_dvng_glyph_name(glyph_name: str) -> Optional[str]:
  return _core.fc_decode_velthuis_dvng_glyph_name(glyph_name)


def finalize_velthuis_dvng_text(raw: str) -> str:
  return _core.fc_finalize_velthuis_dvng_text(raw)


def decode_velthuis_dvng_glyph_names(glyph_names: Sequence[str]) -> str:
  return _core.fc_decode_velthuis_dvng_glyph_names(list(glyph_names))


def decode_walkman_chanakya(text: str, *, convert_digits: bool = False) -> str:
  return _core.fc_decode_walkman_chanakya(text, convert_digits)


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


def decode_shree_tam_tamil(text: str) -> str:
  return _core.fc_decode_shree_tam_tamil(text)


def strip_subset_prefix(font_name: str) -> str:
  return _core.fc_strip_subset_prefix(font_name)


def normalize_font_family(font_name: str) -> str:
  return _core.fc_normalize_font_family(font_name)


def find_system_font(font_name: str, extra_dirs: Tuple[str, ...] = ()) -> Optional[str]:
  return _core.fc_find_system_font(font_name, list(extra_dirs))


def decode_devanagari_visual(text: str, pua_map: Optional[Dict[str, str]] = None) -> str:
  return _core.fc_decode_devanagari_visual(text, pua_map)


def decode_arial_unicode_devanagari(text: str) -> str:
  return _core.fc_decode_arial_unicode_devanagari(text)


# Converter classes
class AnuTeluguConverter(Converter):
  def convert(self, text: str) -> str:
    return decode_anu_telugu(text)


class ApsDvConverter(Converter):
  def __init__(self, *, convert_digits: bool = False):
    self.convert_digits = convert_digits

  def convert(self, text: str) -> str:
    return decode_aps_dv(text, convert_digits=self.convert_digits)


class ChanakyaConverter(Converter):
  def __init__(self, devanagari_digits: bool = False):
    self.devanagari_digits = devanagari_digits

  def convert(self, text: str) -> str:
    return decode_chanakya(text, devanagari_digits=self.devanagari_digits)


class DvTtConverter(Converter):
  def __init__(self, *, vedic: bool = False):
    self.vedic = vedic

  def convert(self, text: str) -> str:
    return decode_dv_tt(text, vedic=self.vedic)


DvTtSurekhConverter = DvTtConverter


class BalaramConverter(Converter):
  def convert(self, text: str) -> str:
    return decode_balaram_iast(text)


class TransIndicConverter(Converter):
  def convert(self, text: str) -> str:
    return decode_transindic_combining(text)


class KrutiDevConverter(Converter):
  def convert(self, text):
    return kru2uni(text)


class NeoNatrajConverter(Converter):
  def convert(self, text: str) -> str:
    return decode_neonatraj(text)


class Sanskrit99Converter(Converter):
  def __init__(self, *, is_sanskrit98: bool = False, devanagari_digits: bool = True):
    self.is_sanskrit98 = is_sanskrit98
    self.devanagari_digits = devanagari_digits

  def convert(self, text: str) -> str:
    return decode_sanskrit99(text, is_sanskrit98=self.is_sanskrit98, devanagari_digits=self.devanagari_digits)


class Sanskrit98Converter(Sanskrit99Converter):
  def __init__(self, *, devanagari_digits: bool = True):
    super().__init__(is_sanskrit98=True, devanagari_digits=devanagari_digits)


class ShreeDev7Converter(Converter):
  def __init__(self, *, convert_digits: bool = False):
    self.convert_digits = convert_digits

  def convert(self, text: str) -> str:
    return decode_shree_dev7(text, convert_digits=self.convert_digits)


class ShushaConverter(Converter):
  def __init__(self, *, devanagari_digits: bool = False):
    self.devanagari_digits = devanagari_digits

  def convert(self, text: str) -> str:
    return decode_shusha(text, devanagari_digits=self.devanagari_digits)


class WalkmanChanakyaConverter(Converter):
  def __init__(self, *, convert_digits: bool = False):
    self.convert_digits = convert_digits

  def convert(self, text: str) -> str:
    return decode_walkman_chanakya(text, convert_digits=self.convert_digits)


class TamConverter(Converter):
  def convert(self, text: str) -> str:
    return decode_tam_tamil(text)


class InaiTamilConverter(Converter):
  def __init__(self, winansi_subset: bool = False):
    self.winansi_subset = winansi_subset

  def convert(self, text: str) -> str:
    return decode_inai_tamil(text, winansi_subset=self.winansi_subset)


class EGrantamilConverter(Converter):
  def __init__(self, char_map: Optional[Dict[str, str]] = None):
    self.char_map = dict(char_map) if char_map else None

  def convert(self, text: str) -> str:
    return decode_egrantamil(text, self.char_map)


class MylaiSriConverter(Converter):
  def convert(self, text: str) -> str:
    return decode_mylai_sri_tamil(text)


class AdhawinTamilConverter(Converter):
  def convert(self, text: str) -> str:
    return decode_adhawin_tamil(text)


class TsciiConverter(TamConverter):
  pass


class TmTtTamilConverter(Converter):
  def convert(self, text: str) -> str:
    return decode_tm_tt_tamil(text)


class BaminiTamilConverter(Converter):
  def __init__(self, divya_variant: bool = False):
    self.divya_variant = divya_variant

  def convert(self, text: str) -> str:
    return decode_bamini_tamil(text, divya_variant=self.divya_variant)


class VanavilTamilConverter(Converter):
  def convert(self, text: str) -> str:
    return decode_vanavil_tamil(text)


class SunTommyTamilConverter(Converter):
  def convert(self, text: str) -> str:
    return decode_suntommy_tamil(text)


class ShreeTamTamilConverter(Converter):
  def convert(self, text: str) -> str:
    return decode_shree_tam_tamil(text)
