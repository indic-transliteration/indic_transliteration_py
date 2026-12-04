"""Legacy Tamil and Grantha-Tamil font encoding converters.

Data tables live in ``indic_transliteration/font_converter/data/tamil.toml``.
Provides pure-Python :class:`~indic_transliteration.font_converter.Converter`
implementations with zero external dependencies.
"""

from __future__ import annotations

import re
from typing import Dict, Optional, Sequence, Tuple

from indic_transliteration.font_converter import Converter
from indic_transliteration.font_converter._common import (
  SENTINEL_TAM_AI,
  SENTINEL_TAM_E,
  SENTINEL_TAM_EE,
  load_font_data,
)

_DATA = load_font_data("tamil")

TAM_FONT_FAMILIES: Tuple[str, ...] = tuple(_DATA["tam_font_families"])
INAI_FONT_FAMILIES: Tuple[str, ...] = tuple(_DATA["inai_font_families"])
MYLAI_SRI_FONT_FAMILIES: Tuple[str, ...] = tuple(_DATA["mylai_sri_font_families"])
ADHAWIN_FONT_FAMILIES: Tuple[str, ...] = tuple(_DATA["adhawin_font_families"])
TM_TT_FONT_FAMILIES: Tuple[str, ...] = tuple(_DATA["tm_tt_font_families"])
BAMINI_FONT_FAMILIES: Tuple[str, ...] = tuple(_DATA["bamini_font_families"])
VANAVIL_FONT_FAMILIES: Tuple[str, ...] = tuple(_DATA["vanavil_font_families"])
SUNTOMMY_FONT_FAMILIES: Tuple[str, ...] = tuple(_DATA["suntommy_font_families"])

TAM_CHAR_MAP: Dict[str, str] = dict(_DATA["tam_char_map"])
INAI_BASE_CHAR_MAP: Dict[str, str] = dict(_DATA["inai_base_char_map"])
INAI_CID_CHAR_MAP: Dict[str, str] = {**INAI_BASE_CHAR_MAP, **_DATA["inai_cid_overrides"]}
INAI_WINANSI_CHAR_MAP: Dict[str, str] = {**INAI_BASE_CHAR_MAP, **_DATA["inai_winansi_overrides"]}
MYLAI_SRI_CHAR_MAP: Dict[str, str] = dict(_DATA["mylai_sri_char_map"])
ADHAWIN_CHAR_MAP: Dict[str, str] = dict(_DATA["adhawin_char_map"])
TM_TT_CHAR_MAP: Dict[str, str] = dict(_DATA["tm_tt_char_map"])
BAMINI_CHAR_MAP: Dict[str, str] = dict(_DATA["bamini_char_map"])
VANAVIL_CHAR_MAP: Dict[str, str] = dict(_DATA["vanavil_char_map"])
SUNTOMMY_CHAR_MAP: Dict[str, str] = dict(_DATA["suntommy_char_map"])
EGRANTAMIL_GLYPH_NAME_MAP: Dict[str, str] = dict(_DATA["egrantamil_glyph_name_map"])
LATHA_GLYPH_NAME_MAP: Dict[str, str] = dict(_DATA["latha_glyph_name_map"])
LATHA_PDF_LIGATURE_MAP: Dict[str, str] = dict(_DATA["latha_pdf_ligature_map"])
NIRMALA_TAMIL_GLYPH_MAP: Dict[str, str] = dict(_DATA["nirmala_tamil_glyph_map"])
ARIAL_UNICODE_TAMIL_GLYPH_MAP: Dict[str, str] = dict(_DATA["arial_unicode_tamil_glyph_map"])

_TAM_TRANS = str.maketrans(TAM_CHAR_MAP)
_INAI_CID_TRANS = str.maketrans(INAI_CID_CHAR_MAP)
_INAI_WINANSI_TRANS = str.maketrans(INAI_WINANSI_CHAR_MAP)
_MYLAI_SRI_TRANS = str.maketrans(MYLAI_SRI_CHAR_MAP)
_ADHAWIN_TRANS = str.maketrans(ADHAWIN_CHAR_MAP)
_TM_TT_TRANS = str.maketrans(TM_TT_CHAR_MAP)
_BAMINI_STD_TRANS = str.maketrans({**BAMINI_CHAR_MAP, "b": "டி", "n": SENTINEL_TAM_E, "N": SENTINEL_TAM_EE})
_BAMINI_DIVYA_TRANS = str.maketrans({**BAMINI_CHAR_MAP, "b": SENTINEL_TAM_E, "n": SENTINEL_TAM_EE, "N": SENTINEL_TAM_EE})
_VANAVIL_TRANS = str.maketrans(VANAVIL_CHAR_MAP)
_SUNTOMMY_TRANS = str.maketrans(SUNTOMMY_CHAR_MAP)
_LATHA_PDF_LIGATURE_TRANS = str.maketrans(LATHA_PDF_LIGATURE_MAP)
_ARIAL_UNICODE_TAMIL_TRANS = str.maketrans(ARIAL_UNICODE_TAMIL_GLYPH_MAP)

_TAMIL_BASE = r"(?:க்ஷ|ஸ்ரீ|[\u0b95-\u0bb9])"
_RE_UNI_HEX = re.compile(r"uni([0-9A-Fa-f]{4})")
_RE_INAI_UNATTACHED_E = re.compile(rf"{SENTINEL_TAM_E}(?=[\u0b80-\u0bff])")


def _build_tamil_prebase_rules(
  e_tok: str,
  ee_tok: str,
  ai_tok: str,
  *,
  au_mark: str = "\u0bd7",
  allow_space: bool = False,
  guard_marks: bool = False,
) -> Tuple[Tuple[re.Pattern, str], ...]:
  """Compile the 6 Tamil pre-base vowel reordering regexes (ொ/ோ/ௌ/ெ/ே/ை)."""
  sp = " ?" if allow_space else ""
  guard = r"(?![\u0bbe-\u0bcd])" if guard_marks else ""
  return (
    (re.compile(rf"{e_tok}{sp}({_TAMIL_BASE})\u0bbe"), "\\1\u0bca"),
    (re.compile(rf"{ee_tok}{sp}({_TAMIL_BASE})\u0bbe"), "\\1\u0bcb"),
    (re.compile(rf"{e_tok}{sp}({_TAMIL_BASE}){au_mark}"), "\\1\u0bcc"),
    (re.compile(rf"{e_tok}{sp}({_TAMIL_BASE}){guard}"), "\\1\u0bc6"),
    (re.compile(rf"{ee_tok}{sp}({_TAMIL_BASE}){guard}"), "\\1\u0bc7"),
    (re.compile(rf"{ai_tok}{sp}({_TAMIL_BASE}){guard}"), "\\1\u0bc8"),
  )


_TAM_PREBASE_RULES = _build_tamil_prebase_rules(SENTINEL_TAM_E, SENTINEL_TAM_EE, SENTINEL_TAM_AI)
_UNI_PREBASE_RULES = _build_tamil_prebase_rules("\u0bc6", "\u0bc7", "\u0bc8")
_INAI_PREBASE_RULES = _build_tamil_prebase_rules(
  SENTINEL_TAM_E,
  SENTINEL_TAM_EE,
  SENTINEL_TAM_AI,
  au_mark="ள",
  allow_space=True,
  guard_marks=True,
)


def _apply_rules(text: str, rules: Sequence[Tuple[re.Pattern, str]]) -> str:
  for pat, repl in rules:
    text = pat.sub(repl, text)
  return text


def decode_latha_glyph_name(glyph_name: str) -> Optional[str]:
  """Decode a Microsoft Latha Tamil PDF ``/Differences`` glyph name to Unicode."""
  if not glyph_name:
    return None
  if glyph_name in LATHA_GLYPH_NAME_MAP:
    return LATHA_GLYPH_NAME_MAP[glyph_name]
  base = glyph_name.split(".", 1)[0]
  chars = []
  for part in base.split("_"):
    m = _RE_UNI_HEX.fullmatch(part)
    if not m:
      return None
    chars.append(chr(int(m.group(1), 16)))
  return "".join(chars) if chars else None


def decode_tam_tamil(text: str) -> str:
  """Decode TAM (Tamil Monolingual / SaiIndira / TSCu_Paranar) text to Unicode Tamil."""
  text = text.replace("\u00a1\u00a2", "ரி").replace("\u00a1\u00a3", "ரீ")
  text = _apply_rules(text.translate(_TAM_TRANS), _TAM_PREBASE_RULES)
  return (
    text.replace(SENTINEL_TAM_E, "ெ")
    .replace(SENTINEL_TAM_EE, "ே")
    .replace(SENTINEL_TAM_AI, "ை")
  )


def reorder_tamil_visual(text: str) -> str:
  """Reorder visually placed Unicode Tamil pre-base vowel signs (ெ/ே/ை) to logical order."""
  return _apply_rules(text, _UNI_PREBASE_RULES)


def decode_arial_unicode_tamil(text: str) -> str:
  """Decode ``ArialUnicodeMS`` PDF-extracted Tamil containing unmapped ``U+1F8A..U+1FC6``
  ligature CIDs, visual ``ாி``/``ாீ`` (``ரி``/``ரீ``), and visual pre-base vowel signs."""
  if not text:
    return text
  text = text.translate(_ARIAL_UNICODE_TAMIL_TRANS)
  text = text.replace("\u0bbe\u0bbf", "ரி").replace("\u0bbe\u0bc0", "ரீ")
  return reorder_tamil_visual(text)


def decode_latha_pdf_tamil(text: str) -> str:
  """Decode ``Latha`` PDF-extracted Tamil containing ``0xA2..0xAF`` heading ligatures
  and visual pre-base vowel signs."""
  if not text:
    return text
  return reorder_tamil_visual(text.translate(_LATHA_PDF_LIGATURE_TRANS))


def decode_egrantamil(text: str, char_map: Optional[Dict[str, str]] = None) -> str:
  """Decode an ``e-Grantamil`` span to Unicode Tamil (or Devanagari for Grantha spans)."""
  if char_map:
    has_tamil = any(0x0B80 <= ord(ch) <= 0x0BFF for ch in text)
    if has_tamil:
      tamil_overrides = {
        "\u09b6": "ஶ",
        "\u09b8": "ஸ",
        "\u09b9": "ஹ",
        "\u09c1": "ு",
        "\u09be": "ா",
        "\u0982": "ம்",
      }
      text = text.translate(str.maketrans({**char_map, **tamil_overrides}))
    else:
      text = text.translate(str.maketrans(char_map))
  return reorder_tamil_visual(text)


def reorder_inai_tamil_sentinels(text: str) -> str:
  """Reorder pre-base vowel sentinels produced during InaiKathir / InaiMathi decoding."""
  text = _apply_rules(text, _INAI_PREBASE_RULES)
  # Unattached pre-base ெ before a Tamil pulli/vowel-signed cluster originates from
  # a MacRomanEncoding subset of InaiKathir where 0x65 ('e') is independent vowel எ.
  text = _RE_INAI_UNATTACHED_E.sub("எ", text)
  return (
    text.replace(SENTINEL_TAM_E, "ெ")
    .replace(SENTINEL_TAM_EE, "ே")
    .replace(SENTINEL_TAM_AI, "ை")
  )


def decode_inai_tamil(text: str, winansi_subset: bool = False, reorder: bool = True) -> str:
  """Decode InaiKathir / InaiMathi legacy Tamil text to Unicode Tamil."""
  if not text:
    return text
  mapped = text.translate(_INAI_WINANSI_TRANS if winansi_subset else _INAI_CID_TRANS)
  return reorder_inai_tamil_sentinels(mapped) if reorder else mapped


_ADHAWIN_PREBASE_RULES = _build_tamil_prebase_rules(
  SENTINEL_TAM_E,
  SENTINEL_TAM_EE,
  SENTINEL_TAM_AI,
  au_mark=r"ள(?![\u0bbe-\u0bcd])",
)
_RE_COMB_DIAERESIS = re.compile(r"(.)\u0308")
_RE_COMB_MACRON = re.compile(r"(.)\u0304")
_RE_COMB_ACUTE = re.compile(r"(.)\u0301")
_RE_COMB_CEDILLA = re.compile(r"(.)\u0327")


def decode_mylai_sri_tamil(text: str) -> str:
  """Decode ``Mylai-Sri`` legacy 7-bit ASCII Tamil text to Unicode Tamil."""
  if not text:
    return text
  # Visual ligatures: W\ -> நூ, and 'a' doubles for ர before pulli/i/ii (af/ai/aI)
  text = text.replace("W\\", "W").replace("af", "rf").replace("ai", "ri").replace("aI", "rI")
  s = text.translate(_MYLAI_SRI_TRANS)
  s = s.replace("நூூ", "நூ").replace("ுூ", "ூ").replace("வயு", "வு")
  s = _apply_rules(s, _ADHAWIN_PREBASE_RULES)
  return (
    s.replace(SENTINEL_TAM_E, "ெ")
    .replace(SENTINEL_TAM_EE, "ே")
    .replace(SENTINEL_TAM_AI, "ை")
  )


def decode_adhawin_tamil(text: str) -> str:
  """Decode ``Adhawin-Tamil-Regular`` legacy Tamil text to Unicode Tamil.

  Reverses MuPDF ``rawdict`` diacritic folding where spacing ``¨`` (0xA8 = ந),
  ``¯`` (0xAF = ழ), ``´`` (0xB4 = ஷ), and ``¸`` (0xB8 = ஸ்ரீ) attach onto the
  following character as Unicode combining marks.
  """
  if not text:
    return text
  text = _RE_COMB_DIAERESIS.sub("\u00a8\\1", text)
  text = _RE_COMB_MACRON.sub("\u00af\\1", text)
  text = _RE_COMB_ACUTE.sub("\u00b4\\1", text)
  text = _RE_COMB_CEDILLA.sub("\u00b8\\1", text)
  text = (
    text.replace("\u0308", "\u00a8")
    .replace("\u0304", "\u00af")
    .replace("\u0301", "\u00b4")
    .replace("\u0327", "\u00b8")
  )
  s = text.translate(_ADHAWIN_TRANS)
  s = s.replace("ுூ", "ூ").replace("வவூ", "வூ")
  s = _apply_rules(s, _ADHAWIN_PREBASE_RULES)
  return (
    s.replace(SENTINEL_TAM_E, "ெ")
    .replace(SENTINEL_TAM_EE, "ே")
    .replace(SENTINEL_TAM_AI, "ை")
  )


def decode_inai_tamil_runs(runs: Sequence[Tuple[str, bool]]) -> str:
  """Decode contiguous ``(raw_text, is_winansi_subset)`` InaiKathir/InaiMathi runs."""
  if not runs:
    return ""
  mapped = "".join(
    decode_inai_tamil(raw, winansi_subset=is_winansi, reorder=False)
    for raw, is_winansi in runs
  )
  return reorder_inai_tamil_sentinels(mapped)


class TamConverter(Converter):
  """Converter for TAM (Tamil Monolingual / SaiIndira / TSCu_Paranar) encoded Tamil text."""

  def convert(self, text: str) -> str:
    return decode_tam_tamil(text)


class InaiTamilConverter(Converter):
  """Converter for InaiKathir / InaiMathi legacy Tamil font encoding."""

  def __init__(self, winansi_subset: bool = False):
    self.winansi_subset = winansi_subset

  def convert(self, text: str) -> str:
    return decode_inai_tamil(text, winansi_subset=self.winansi_subset)


class EGrantamilConverter(Converter):
  """Converter for ``e-Grantamil`` spans with an optional PUA char map."""

  def __init__(self, char_map: Optional[Dict[str, str]] = None):
    self.char_map = dict(char_map) if char_map else None

  def convert(self, text: str) -> str:
    return decode_egrantamil(text, self.char_map)


class MylaiSriConverter(Converter):
  """Converter for ``Mylai-Sri`` legacy 7-bit ASCII Tamil font encoding."""

  def convert(self, text: str) -> str:
    return decode_mylai_sri_tamil(text)


def decode_tscii_tamil(text: str) -> str:
  """Alias for :func:`decode_tam_tamil` (TSCII 1.7 / TAM legacy Tamil encoding)."""
  return decode_tam_tamil(text)


def decode_tm_tt_tamil(text: str) -> str:
  """Decode C-DAC ISM ``TM-TT*`` (e.g. ``TM-TTValluvar``) legacy Tamil text to Unicode Tamil.

  Reverses MuPDF ``rawdict`` diacritic folding on spacing ``¨`` (0xA8 = நி),
  ``¯`` (0xAF = ழி), ``´`` (0xB4 = ஷி), and ``¸`` (0xB8 = கீ).
  """
  if not text:
    return text
  text = _RE_COMB_DIAERESIS.sub("\u00a8\\1", text)
  text = _RE_COMB_MACRON.sub("\u00af\\1", text)
  text = _RE_COMB_ACUTE.sub("\u00b4\\1", text)
  text = _RE_COMB_CEDILLA.sub("\u00b8\\1", text)
  text = (
    text.replace("\u0308", "\u00a8")
    .replace("\u0304", "\u00af")
    .replace("\u0301", "\u00b4")
    .replace("\u0327", "\u00b8")
  )
  s = _apply_rules(text.translate(_TM_TT_TRANS), _ADHAWIN_PREBASE_RULES)
  return (
    s.replace(SENTINEL_TAM_E, "ெ")
    .replace(SENTINEL_TAM_EE, "ே")
    .replace(SENTINEL_TAM_AI, "ை")
  )


def decode_bamini_tamil(text: str, *, divya_variant: bool = False) -> str:
  """Decode ``Bamini`` (including ``divya`` / ``Akarathi`` / ``SVK-*``) legacy Tamil text to Unicode Tamil."""
  if not text:
    return text
  for src, dst in (
    ("xs", "ஔ"),
    ("h;", "ர்"),
    ("sp", "ளி"),
    ("sP", "ளீ"),
    ("hp", "ரி"),
    ("hP", "ரீ"),
  ):
    text = text.replace(src, dst)
  trans = _BAMINI_DIVYA_TRANS if divya_variant else _BAMINI_STD_TRANS
  s = _apply_rules(text.translate(trans), _ADHAWIN_PREBASE_RULES)
  return (
    s.replace(SENTINEL_TAM_E, "ெ")
    .replace(SENTINEL_TAM_EE, "ே")
    .replace(SENTINEL_TAM_AI, "ை")
  )


def decode_vanavil_tamil(text: str) -> str:
  """Decode ``Vanavil-Avvaiyar`` / Shree-Lipi ``LT-TM-*`` legacy Tamil text to Unicode Tamil."""
  if not text:
    return text
  text = text.replace("xs", "ஔ")
  s = _apply_rules(text.translate(_VANAVIL_TRANS), _ADHAWIN_PREBASE_RULES)
  return (
    s.replace(SENTINEL_TAM_E, "ெ")
    .replace(SENTINEL_TAM_EE, "ே")
    .replace(SENTINEL_TAM_AI, "ை")
  )


def decode_suntommy_tamil(text: str) -> str:
  """Decode ``SunTommy`` / ``STMZH`` / ``TAB``-family legacy Tamil text to Unicode Tamil."""
  if not text:
    return text
  # In SunTommy/STMZH, visual 'àø' represents Grantha 'ஹ' while standalone 'à' is 'உ'.
  text = text.replace("àø", "ஹ")
  s = _apply_rules(text.translate(_SUNTOMMY_TRANS), _ADHAWIN_PREBASE_RULES)
  return (
    s.replace(SENTINEL_TAM_E, "ெ")
    .replace(SENTINEL_TAM_EE, "ே")
    .replace(SENTINEL_TAM_AI, "ை")
  )


class AdhawinTamilConverter(Converter):
  """Converter for ``Adhawin-Tamil-Regular`` legacy Tamil font encoding."""

  def convert(self, text: str) -> str:
    return decode_adhawin_tamil(text)


class TsciiConverter(TamConverter):
  """Converter for TSCII 1.7 / TAM legacy Tamil font encoding."""


class TmTtTamilConverter(Converter):
  """Converter for C-DAC ISM ``TM-TT*`` (e.g. ``TM-TTValluvar``) legacy Tamil font encoding."""

  def convert(self, text: str) -> str:
    return decode_tm_tt_tamil(text)


class BaminiTamilConverter(Converter):
  """Converter for ``Bamini`` (and ``divya`` variant) legacy Tamil font encoding."""

  def __init__(self, divya_variant: bool = False):
    self.divya_variant = divya_variant

  def convert(self, text: str) -> str:
    return decode_bamini_tamil(text, divya_variant=self.divya_variant)


class VanavilTamilConverter(Converter):
  """Converter for ``Vanavil-Avvaiyar`` / ``LT-TM-*`` legacy Tamil font encoding."""

  def convert(self, text: str) -> str:
    return decode_vanavil_tamil(text)


class SunTommyTamilConverter(Converter):
  """Converter for ``SunTommy`` / ``STMZH`` / ``TAB``-family legacy Tamil font encoding."""

  def convert(self, text: str) -> str:
    return decode_suntommy_tamil(text)
