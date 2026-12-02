"""Legacy Tamil and Grantha-Tamil font encoding converters (TAM / SaiIndira, e-Grantamil).

Provides pure-Python :class:`~indic_transliteration.font_converter.Converter`
implementations with zero external dependencies.
"""

from __future__ import annotations

import re
from typing import Dict, Optional, Sequence, Tuple

from indic_transliteration.font_converter import Converter

# Internal sentinels for Tamil pre-base vowel signs during TAM decoding.
_TAM_E = "\ue101"   # ெ (U+0BC6)
_TAM_EE = "\ue102"  # ே (U+0BC7)
_TAM_AI = "\ue103"  # ை (U+0BC8)

# Internal sentinels for InaiKathir / InaiMathi pre-base vowel signs.
_INAI_E = "\ue201"   # pre-base ெ (or MacRoman எ when unattached)
_INAI_EE = "\ue202"  # pre-base ே
_INAI_AI = "\ue203"  # pre-base ை

# Standard Tamil Monolingual (TAM / SaiIndira / Mylai) Windows-1252 -> Unicode map.
TAM_CHAR_MAP: Dict[str, str] = {
  "\u201a": "ஸ்ரீ",  # 0x82
  "\u0192": "ஜ",    # 0x83
  "\u201e": "ஷ",    # 0x84
  "\u2026": "ஸ",    # 0x85
  "\u2020": "ஹ",    # 0x86
  "\u2021": "க்ஷ",  # 0x87
  "\u02c6": "ஜ்",   # 0x88
  "\u2030": "ஷ்",   # 0x89
  "\u0160": "ஸ்",   # 0x8A
  "\u2039": "ஹ்",   # 0x8B
  "\u0152": "க்ஷ்", # 0x8C
  "\u2018": "‘",    # 0x91
  "\u2019": "’",    # 0x92
  "\u201c": "“",    # 0x93
  "\u201d": "”",    # 0x94
  "\u00a1": "ா",    # 0xA1
  "\u00a2": "ி",    # 0xA2
  "\u00a3": "ீ",    # 0xA3
  "\u00a4": "ு",    # 0xA4
  "\u00a5": "ூ",    # 0xA5
  "\u00a6": _TAM_E, # 0xA6 pre-base ெ
  "\u00a7": _TAM_EE,# 0xA7 pre-base ே
  "\u00a8": _TAM_AI,# 0xA8 pre-base ை
  "\u00aa": "ௗ",   # 0xAA au-length mark
  "\u00ab": "அ",    # 0xAB
  "\u00ac": "ஆ",    # 0xAC
  "\u00ad": "இ",    # 0xAD
  "\u00ae": "ஈ",    # 0xAE
  "\u00af": "உ",    # 0xAF
  "\u00b0": "ஊ",    # 0xB0
  "\u00b1": "எ",    # 0xB1
  "\u00b2": "ஏ",    # 0xB2
  "\u00b3": "ஐ",    # 0xB3
  "\u00b4": "ஒ",    # 0xB4
  "\u00b5": "ஓ",    # 0xB5
  "\u00b6": "ஔ",    # 0xB6
  "\u00b7": "ஃ",    # 0xB7
  "\u00b8": "க",    # 0xB8
  "\u00b9": "ங",    # 0xB9
  "\u00ba": "ச",    # 0xBA
  "\u00bb": "ஞ",    # 0xBB
  "\u00bc": "ட",    # 0xBC
  "\u00bd": "ண",    # 0xBD
  "\u00be": "த",    # 0xBE
  "\u00bf": "ந",    # 0xBF
  "\u00c0": "ப",    # 0xC0
  "\u00c1": "ம",    # 0xC1
  "\u00c2": "ய",    # 0xC2
  "\u00c3": "ர",    # 0xC3
  "\u00c4": "ல",    # 0xC4
  "\u00c5": "வ",    # 0xC5
  "\u00c6": "ழ",    # 0xC6
  "\u00c7": "ள",    # 0xC7
  "\u00c8": "ற",    # 0xC8
  "\u00c9": "ன",    # 0xC9
  "\u00ca": "டி",   # 0xCA
  "\u00cb": "டீ",   # 0xCB
  "\u00cc": "கு",   # 0xCC
  "\u00cd": "சு",   # 0xCD
  "\u00ce": "டு",   # 0xCE
  "\u00cf": "ணு",   # 0xCF
  "\u00d0": "து",   # 0xD0
  "\u00d1": "நு",   # 0xD1
  "\u00d2": "பு",   # 0xD2
  "\u00d3": "மு",   # 0xD3
  "\u00d4": "யு",   # 0xD4
  "\u00d5": "ரு",   # 0xD5
  "\u00d6": "லு",   # 0xD6
  "\u00d7": "வு",   # 0xD7
  "\u00d8": "ழு",   # 0xD8
  "\u00d9": "ளு",   # 0xD9
  "\u00da": "று",   # 0xDA
  "\u00db": "னு",   # 0xDB
  "\u00dc": "கூ",   # 0xDC
  "\u00dd": "சூ",   # 0xDD
  "\u00de": "டூ",   # 0xDE
  "\u00df": "ணூ",   # 0xDF
  "\u00e0": "தூ",   # 0xE0
  "\u00e1": "நூ",   # 0xE1
  "\u00e2": "பூ",   # 0xE2
  "\u00e3": "மூ",   # 0xE3
  "\u00e4": "யூ",   # 0xE4
  "\u00e5": "ரூ",   # 0xE5
  "\u00e6": "லூ",   # 0xE6
  "\u00e7": "வூ",   # 0xE7
  "\u00e8": "ழூ",   # 0xE8
  "\u00e9": "ளூ",   # 0xE9
  "\u00ea": "றூ",   # 0xEA
  "\u00eb": "னூ",   # 0xEB
  "\u00ec": "க்",   # 0xEC
  "\u00ed": "ங்",   # 0xED
  "\u00ee": "ச்",   # 0xEE
  "\u00ef": "ஞ்",   # 0xEF
  "\u00f0": "ட்",   # 0xF0
  "\u00f1": "ண்",   # 0xF1
  "\u00f2": "த்",   # 0xF2
  "\u00f3": "ந்",   # 0xF3
  "\u00f4": "ப்",   # 0xF4
  "\u00f5": "ம்",   # 0xF5
  "\u00f6": "ய்",   # 0xF6
  "\u00f7": "ர்",   # 0xF7
  "\u00f8": "ல்",   # 0xF8
  "\u00f9": "வ்",   # 0xF9
  "\u00fa": "ழ்",   # 0xFA
  "\u00fb": "ள்",   # 0xFB
  "\u00fc": "ற்",   # 0xFC
  "\u00fd": "ன்",   # 0xFD
  "\u00fe": "இ",    # 0xFE (TAM uses 0xFE for இ to avoid Windows soft-hyphen 0xAD)
}

_TAM_TRANS = str.maketrans(TAM_CHAR_MAP)

_TAMIL_BASE = r"(?:க்ஷ|ஸ்ரீ|[\u0b95-\u0bb9])"
_RE_TAM_O = re.compile(rf"{_TAM_E}({_TAMIL_BASE})ா")
_RE_TAM_OO = re.compile(rf"{_TAM_EE}({_TAMIL_BASE})ா")
_RE_TAM_AU = re.compile(rf"{_TAM_E}({_TAMIL_BASE})ௗ")
_RE_TAM_E = re.compile(rf"{_TAM_E}({_TAMIL_BASE})")
_RE_TAM_EE = re.compile(rf"{_TAM_EE}({_TAMIL_BASE})")
_RE_TAM_AI = re.compile(rf"{_TAM_AI}({_TAMIL_BASE})")

_RE_UNI_TAM_O = re.compile(rf"\u0bc6({_TAMIL_BASE})\u0bbe")
_RE_UNI_TAM_OO = re.compile(rf"\u0bc7({_TAMIL_BASE})\u0bbe")
_RE_UNI_TAM_AU = re.compile(rf"\u0bc6({_TAMIL_BASE})\u0bd7")
_RE_UNI_TAM_PRE = re.compile(rf"([\u0bc6\u0bc7\u0bc8])({_TAMIL_BASE})")

# Known TAM-encoded Tamil font family substrings (case-insensitive).
TAM_FONT_FAMILIES = ("saiindira", "mylai", "tam_", "tam-", "tmnews", "tmmadurai", "tamkadambri", "tscu")

# Known InaiKathir / InaiMathi legacy Tamil font family substrings (case-insensitive).
INAI_FONT_FAMILIES = ("inaikathir", "inaimathi")

# Known Mylai-Sri legacy Tamil font family substrings (case-insensitive).
MYLAI_SRI_FONT_FAMILIES = ("mylai-sri", "mylaisri")

# Shared glyph map for InaiKathir / InaiMathi legacy Tamil subsets (visually verified).
INAI_BASE_CHAR_MAP: Dict[str, str] = {
  "L": "ள்", "N": "ண்", "R": "ற்", "S": "ஸ்",
  "a": "அ", "b": "ா", "c": "ஈ", "d": "ட்",
  "f": "ஆ", "g": "இ", "j": _INAI_AI,
  "k": "க்", "l": "ல்", "n": "ன்",
  "o": "ஒ", "p": "ப்", "r": "ர்", "u": "உ",
  "{": "கீ", "|": "கு", "}": "கூ",
  "\x84": "ங்", "\x85": "ச", "\x87": "சீ", "\x88": "சு", "\x8a": "ச்", "\x8b": "ஞ",
  "\x91": "ட", "\x92": "டி", "\x93": "டீ", "\x94": "டு",
  "\x97": "ண", "\x98": "ணி", "\x9d": "த", "\x9e": "தி", "\x9f": "தீ", "\xa0": "து",
  "\xa2": "த்", "\xa3": "ந", "\xa4": "நி", "\xa5": "நீ", "\xa6": "நு", "\xa8": "ந்",
  "\xa9": "ப", "\xab": "பீ", "\xac": "பு", "\xad": "பூ",
  "\xaf": "ம", "\xb0": "மி", "\xb3": "மூ",
  "\xb5": "ய", "\xb6": "யி", "\xb8": "யு", "\xb9": "யூ",
  "\xbb": "ர", "\xbc": "ரி", "\xbd": "ரீ", "\xbe": "ரு",
  "\xc1": "ல", "\xc2": "லி", "\xc4": "லு",
  "\xc7": "வ", "\xc8": "வி", "\xc9": "வீ", "\xca": "வு",
  "\xcd": "ழ", "\xce": "ழி", "\xd0": "ழு",
  "\xd3": "ள", "\xd4": "ளி", "\xd6": "ளு",
  "\xd9": "ற", "\xda": "றி", "\xdc": "று",
  "\xdf": "ன", "\xe0": "னி",
  "\xe5": "ஜ", "\xed": "ஸ", "\xf1": "ஹ", "\xf5": "க்ஷ", "\xf9": "ஸ்ரீ",
  "\u01cc": "ஞ்", "\u039d": "ணு", "\u03bc": "மு", "\u03bd": "னு", "\u03c0": "பி", "\u03c7": "சி",
}

# Type0 / Identity-H subset (PyMuPDF span flags & 4 == 0).
INAI_CID_CHAR_MAP: Dict[str, str] = {
  **INAI_BASE_CHAR_MAP,
  "e": "எ",
  "i": _INAI_EE,
  "m": "ஆ",
  "v": "ஓ",
  "y": "க",
  "z": "கி",
}

# TrueType / WinAnsi subset (PyMuPDF span flags & 4 != 0).
INAI_WINANSI_CHAR_MAP: Dict[str, str] = {
  **INAI_BASE_CHAR_MAP,
  "e": _INAI_E,
  "i": "இ",
  "m": "ம்",
  "v": "வ்",
  "y": "ய்",
  "z": "ழ்",
}

_INAI_CID_TRANS = str.maketrans(INAI_CID_CHAR_MAP)
_INAI_WINANSI_TRANS = str.maketrans(INAI_WINANSI_CHAR_MAP)

_INAI_CONS = r"(?:க்ஷ|[\u0b95-\u0bb9])"
_RE_INAI_O = re.compile(rf"{_INAI_E} ?({_INAI_CONS})ா")
_RE_INAI_OO = re.compile(rf"{_INAI_EE} ?({_INAI_CONS})ா")
_RE_INAI_AU = re.compile(rf"{_INAI_E} ?({_INAI_CONS})ள")
_RE_INAI_E = re.compile(rf"{_INAI_E} ?({_INAI_CONS})(?![\u0bbe-\u0bcd])")
_RE_INAI_EE = re.compile(rf"{_INAI_EE} ?({_INAI_CONS})(?![\u0bbe-\u0bcd])")
_RE_INAI_AI = re.compile(rf"{_INAI_AI} ?({_INAI_CONS})(?![\u0bbe-\u0bcd])")
_RE_INAI_UNATTACHED_E = re.compile(rf"{_INAI_E}(?=[\u0b80-\u0bff])")

# Mylai-Sri legacy Tamil fragments encountered alongside InaiKathir / InaiMathi.
MYLAI_SRI_CHAR_MAP: Dict[str, str] = {
  "'": "எ",
  "ki": "கி",
  "cI": "சீ",
}

# Mapping from e-Grantamil post-table glyph names to Tamil/Grantha Unicode.
EGRANTAMIL_GLYPH_NAME_MAP: Dict[str, str] = {
  "k_h": "க்",
  "ng_h": "ங்",
  "c_h": "ச்",
  "j_h": "ஜ்",
  "ny_h": "ஞ்",
  "T_h": "ட்",
  "N_h": "ண்",
  "t_h": "த்",
  "n_h": "ந்",
  "n_alv_h": "ன்",
  "p_h": "ப்",
  "m_h": "ம்",
  "y_h": "ய்",
  "r_h": "ர்",
  "l_h": "ல்",
  "v_h": "வ்",
  "sh_h": "ஶ்",
  "S_h": "ஷ்",
  "s_h": "ஸ்",
  "h_hal": "ஹ்",
  "L_h": "ள்",
  "zh_h": "ழ்",
  "R_h": "ற்",
  "i_kS": "க்ஷ",
  "i_shrii": "ஸ்ரீ",
  "i_ku": "கு",
  "i_kuu": "கூ",
  "i_ji": "ஜி",
  "i_jii": "ஜீ",
  "i_Ti": "டி",
  "i_Tii": "டீ",
  "i_Tu": "டு",
  "i_Naa": "ணா",
  "i_Nu": "ணு",
  "i_tu": "து",
  "i_tuu": "தூ",
  "i_nu": "நு",
  "i_naa_alv": "னா",
  "i_pu": "பு",
  "i_puu": "பூ",
  "i_mi": "மி",
  "i_mii": "மீ",
  "i_mu": "மு",
  "i_muu": "மூ",
  "i_yu": "யு",
  "i_yuu": "யூ",
  "i_ri": "ரி",
  "i_rii": "ரீ",
  "i_ru": "ரு",
  "i_ruu": "ரூ",
  "i_lu": "லு",
  "i_vu": "வு",
  "i_Si": "ஷி",
  "i_Sii": "ஷீ",
  "i_si": "ஸி",
  "i_sii": "ஸீ",
  "i_hi": "ஹி",
  "i_hii": "ஹீ",
  "shrii": "श्री ",
  "g_b": "ब",
  "g_r_s": "ृ",
  "g_h": "ह",
  "g_s": "स",
  "g_sh": "श",
  "g_t": "त",
  "g_aa": "ा",
  "g_u": "ु",
  "g_anusvara": "ं",
  "d_N": "द्",
  "v_b": "ब",
  "hm": "ह्म",
  "hi": "हि",
}

# Microsoft Latha Tamil OpenType glyph-name overrides used in PDF /Encoding /Differences
# when Distiller / Acrobat subsets Latha (433 glyphs, upem=2048, desc=-1352) without full ToUnicode.
LATHA_GLYPH_NAME_MAP: Dict[str, str] = {
  "tm_r_ikaar": "ரி",
  "tm_r_iikaar": "ரீ",
  "tm_ra_halant": "ர்",
  "tm_l_iikaar": "லீ",
  "tm_s_iikaar": "ஸீ",
  "uni0BB60BCD": "ஶ்",
  "glyph189": "\u0bc0",  # ீ vowel sign ī variant (e.g. வீ)
}

# Microsoft Latha Tamil bold/heading ligatures emitted as Latin-1 bytes 0xA2..0xAF when
# Adobe Distiller/Word omits them from ToUnicode (common in Sadagopan.org Tamil PDFs).
LATHA_PDF_LIGATURE_MAP: Dict[str, str] = {
  "\u00a2": "து",
  "\u00a5": "நூ",
  "\u00a9": "பு",
  "\u00ab": "மு",
  "\u00ac": "மூ",
  "\u00ad": "யு",
  "\u00af": "ரு",
}
_LATHA_PDF_LIGATURE_TRANS = str.maketrans(LATHA_PDF_LIGATURE_MAP)

# Microsoft Nirmala UI (4658 glyphs, upem=2048, asc=2210, desc=-514) Tamil shaped-ligature
# glyph-ID names (/gNNNN) omitted from PDF ToUnicode CMaps by Adobe Distiller.
NIRMALA_TAMIL_GLYPH_MAP: Dict[str, str] = {
  "g2963": "\u0bc1",  # ு (Grantha u-sign, e.g. ஜு / ஶு)
  "g2996": "கி",
  "g2998": "கு",
  "g2999": "கூ",
  "g3004": "சி",
  "g3006": "சு",
  "g3010": "டி",
  "g3018": "தி",
  "g3019": "தீ",
  "g3020": "து",
  "g3023": "நூ",
  "g3028": "பி",
  "g3031": "பூ",
  "g3032": "மி",
  "g3034": "மு",
  "g3035": "மூ",
  "g3036": "யி",
  "g3038": "யு",
  "g3039": "யூ",
  "g3040": "ரு",
  "g3045": "று",
  "g3047": "லி",
  "g3055": "ழி",
  "g3059": "வி",
  "g3061": "வு",
  "g3065": "ஷி",
  "g3067": "ஸி",
  "g3071": "க்ஷி",
  "g3073": "ஸ்ரீ",
}

# Microsoft Arial Unicode MS Tamil shaped-ligature GIDs (0x1F8A..0x1FC6) that appear as
# Greek Extended Unicode characters when PDF ToUnicode CMaps omit those CIDs.
ARIAL_UNICODE_TAMIL_GLYPH_MAP: Dict[str, str] = {
  "\u1f8a": "டி",
  "\u1f8c": "டு",
  "\u1f8d": "டூ",
  "\u1f8e": "ணு",
  "\u1f8f": "ணூ",
  "\u1f90": "து",
  "\u1f91": "தூ",
  "\u1f92": "நு",
  "\u1f93": "நூ",
  "\u1f94": "னு",
  "\u1f95": "னூ",
  "\u1f97": "பு",
  "\u1f98": "பூ",
  "\u1f99": "மு",
  "\u1f9a": "மூ",
  "\u1f9c": "யு",
  "\u1f9d": "யூ",
  "\u1f9e": "ரு",
  "\u1f9f": "ரூ",
  "\u1fa0": "று",
  "\u1fa1": "றூ",
  "\u1fa2": "லி",
  "\u1fa4": "லு",
  "\u1fa5": "லூ",
  "\u1fa6": "ளு",
  "\u1fa7": "ளூ",
  "\u1fa8": "ழு",
  "\u1faa": "வீ",
  "\u1fab": "வு",
  "\u1fac": "வூ",
  "\u1fad": "ஸி",
  "\u1fc6": "க்ஷ்",
}
_ARIAL_UNICODE_TAMIL_TRANS = str.maketrans(ARIAL_UNICODE_TAMIL_GLYPH_MAP)

_RE_UNI_HEX = re.compile(r"uni([0-9A-Fa-f]{4})")


def decode_latha_glyph_name(glyph_name: str) -> Optional[str]:
  """Decode a Microsoft Latha Tamil PDF ``/Differences`` glyph name to Unicode.

  Handles ``uniXXXX``, ligature chains like ``uni0B95_uni0BCD_uni0BB7_uni0BCD`` (க்ஷ்),
  OpenType feature suffixes (``.abvs``, ``.psts``, ``.zz10``), and Latha-specific
  names in :data:`LATHA_GLYPH_NAME_MAP`. Returns ``None`` if unrecognized.
  """
  if not glyph_name:
    return None
  if glyph_name in LATHA_GLYPH_NAME_MAP:
    return LATHA_GLYPH_NAME_MAP[glyph_name]
  base = glyph_name.split(".", 1)[0]
  parts = base.split("_")
  chars = []
  for part in parts:
    m = _RE_UNI_HEX.fullmatch(part)
    if not m:
      return None
    chars.append(chr(int(m.group(1), 16)))
  return "".join(chars) if chars else None


def decode_tam_tamil(text: str) -> str:
  """Decode TAM (Tamil Monolingual / SaiIndira / Mylai) text to Unicode Tamil."""
  text = text.replace("\u00a1\u00a2", "ரி").replace("\u00a1\u00a3", "ரீ")
  text = text.translate(_TAM_TRANS)
  text = _RE_TAM_O.sub(r"\1ொ", text)
  text = _RE_TAM_OO.sub(r"\1ோ", text)
  text = _RE_TAM_AU.sub(r"\1ௌ", text)
  text = _RE_TAM_E.sub(r"\1ெ", text)
  text = _RE_TAM_EE.sub(r"\1ே", text)
  text = _RE_TAM_AI.sub(r"\1ை", text)
  text = text.replace(_TAM_E, "ெ").replace(_TAM_EE, "ே").replace(_TAM_AI, "ை")
  return text


def reorder_tamil_visual(text: str) -> str:
  """Reorder visually placed Unicode Tamil pre-base vowel signs (ெ/ே/ை) to logical order."""
  text = _RE_UNI_TAM_O.sub(r"\1ொ", text)
  text = _RE_UNI_TAM_OO.sub(r"\1ோ", text)
  text = _RE_UNI_TAM_AU.sub(r"\1ௌ", text)
  text = _RE_UNI_TAM_PRE.sub(r"\2\1", text)
  return text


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
      merged_map = {**char_map, **tamil_overrides}
      text = text.translate(str.maketrans(merged_map))
    else:
      text = text.translate(str.maketrans(char_map))
  return reorder_tamil_visual(text)


def reorder_inai_tamil_sentinels(text: str) -> str:
  """Reorder pre-base vowel sentinels produced during InaiKathir / InaiMathi decoding."""
  text = _RE_INAI_O.sub(r"\1ொ", text)
  text = _RE_INAI_OO.sub(r"\1ோ", text)
  text = _RE_INAI_AU.sub(r"\1ௌ", text)
  text = _RE_INAI_E.sub(r"\1ெ", text)
  text = _RE_INAI_EE.sub(r"\1ே", text)
  text = _RE_INAI_AI.sub(r"\1ை", text)
  # Unattached _INAI_E before a Tamil pulli/vowel-signed cluster (e.g. எத்தை, எங்கே, என்)
  # originates from a MacRomanEncoding subset of InaiKathir where 0x65 ('e') is எ.
  text = _RE_INAI_UNATTACHED_E.sub("எ", text)
  return text.replace(_INAI_E, "ெ").replace(_INAI_EE, "ே").replace(_INAI_AI, "ை")


def decode_inai_tamil(text: str, winansi_subset: bool = False, reorder: bool = True) -> str:
  """Decode InaiKathir / InaiMathi legacy Tamil text to Unicode Tamil.

  PDF writers (e.g. Adobe Distiller) frequently split InaiKathir/InaiMathi into a
  Type0 Identity-H subset (``winansi_subset=False``, PyMuPDF ``flags & 4 == 0``) and
  a TrueType WinAnsiEncoding subset (``winansi_subset=True``, ``flags & 4 != 0``)
  which map ASCII ``e, i, m, v, y, z`` to different glyphs.
  """
  if not text:
    return text
  mapped = text.translate(_INAI_WINANSI_TRANS if winansi_subset else _INAI_CID_TRANS)
  return reorder_inai_tamil_sentinels(mapped) if reorder else mapped


def decode_mylai_sri_tamil(text: str) -> str:
  """Decode ``Mylai-Sri`` legacy Tamil span fragments to Unicode Tamil."""
  if not text:
    return text
  out = text
  for k, v in MYLAI_SRI_CHAR_MAP.items():
    out = out.replace(k, v)
  return out


def decode_inai_tamil_runs(runs: Sequence[Tuple[str, bool]]) -> str:
  """Decode contiguous ``(raw_text, is_winansi_subset)`` InaiKathir/InaiMathi runs.

  Maps each sub-run with its corresponding table first, then reorders pre-base vowel
  signs across the joined string so cross-span ``e`` (``ெ``) + consonant pairs combine.
  """
  if not runs:
    return ""
  mapped = "".join(
    decode_inai_tamil(raw, winansi_subset=is_winansi, reorder=False)
    for raw, is_winansi in runs
  )
  return reorder_inai_tamil_sentinels(mapped)


class TamConverter(Converter):
  """Converter for TAM (Tamil Monolingual / SaiIndira / Mylai) encoded Tamil text."""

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
