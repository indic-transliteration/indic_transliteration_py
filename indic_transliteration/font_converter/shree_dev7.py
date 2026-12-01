"""Pure-Python converter for Modular Infotech ``SHREE-DEV7`` legacy Devanāgarī fonts.

Covers ``SHREE-DEV7-0706``, ``SHREE-DEV7-0707``, ``SHREE-DEV7-0708``,
``SHREE-DEV7-0709``, and related Shree-Lipi 7 Devanāgarī fonts without
requiring Selenium or a browser.
"""

from __future__ import annotations

import re

from indic_transliteration.font_converter import Converter

# Substrings matching Shree-Lipi 7 Devanāgarī PDF font names (case-insensitive).
SHREE_DEV7_FONT_FAMILIES = (
  "shree-dev7",
  "shreedev7",
  "shree_dev7",
  "shree-dev-07",
  "shreedev07",
)

# Private sentinels for visual-to-logical reordering.
_I_MATRA = "\ue020"         # short-i ({, [, p)
_I_ANUSVARA = "\ue021"      # short-i + anusvāra (q)
_REPHA = "\ue022"           # repha (©)
_REPHA_ANUSVARA = "\ue023"  # repha + anusvāra (ª)
_DOLLAR_STEM = "\ue024"     # right-stem completion '$' for क/फ/क्त/क्व/क्क

_CONS = r"[क-हक़-य़ळ]"
_DEV_DIGITS = str.maketrans("0123456789", "०१२३४५६७८९")

# Multi-char ligatures and combinations MUST precede single-char mappings.
_MULTI_REPLACEMENTS = (
  # Strip Shree-Lipi thin kerning spacer (U+0178 'Ÿ')
  ("Ÿ", ""),
  # Double danda before single danda
  ("&&", "॥"),
  ("&", "।"),
  # Explicit halant before '$' preserves halant instead of stripping it
  ("H²$", "क्"),
  ("’²$", "फ्"),
  ("\\²$", "फ्"),
  ("º²$", "क्त्"),
  ("D$", "ऊ"),
  ("F$", "ऋ"),
  ("ê$", "रू"),
  # Multi-glyph vowel forms
  ("Am°", "ऑ"),
  ("Am¡", "औ"),
  ("Am¢", "औं"),
  ("Am£", "औ" + _REPHA),
  ("Am}", "ओ" + _REPHA),
  ("Am]", "ओ" + _REPHA_ANUSVARA),
  ("Am|", "ओं"),
  ("Amo", "ओ"),
  ("Am", "आ"),
  ("B©", "ई"),
  ("B¨", "इं"),
  ("Eo", "ऐ"),
  ("E|", "ऐं"),
  ("E}", "ऐ" + _REPHA),
  # Nukta before ड/ढ (‹S> -> ड़, ‹T> -> ढ़)
  ("‹S>", "ड़"),
  ("‹S", "ड़"),
  ("‹T>", "ढ़"),
  ("‹T", "ढ़"),
  # Half-श + rakaar (ûŒ -> श्र्) and special conjuncts with '>'
  ("ûŒ", "श्र्"),
  ("N®>", "छ्रु"),
  ("N®", "छ्रु"),
  ("ï´>", "ष्ट्र"),
  ("Q´>", "ट्र"),
  ("R´>", "ठ्र"),
  ("S´>", "ड्र"),
  ("T´>", "ढ्र"),
  ("N´>", "छ्र"),
  ("Q¥>", "टृ"),
  ("Q²>", "ट्"),
  ("R²>", "ठ्"),
  ("S²>", "ड्"),
  ("T²>", "ढ्"),
  ("L²>", "ङ्"),
  ("N²>", "छ्"),
  # Composite vowel + repha / anusvāra matras preceded by 'm' (ा)
  # Note: wait until AFTER '्ा' -> '' so half-forms like 'Î' (त्त्) + 'm' + 'o' = 'त्ते'
  # do NOT collapse 'mo' into 'ो' prematurely!
)

_SINGLE_REPLACEMENTS = (
  ("#", "ञ्च्"),
  ("@", "ऽ"),
  ("A", "अ"),
  ("B", "इ"),
  ("C", "उ"),
  ("D", "ऊ"),
  ("E", "ए"),
  ("F", "ऋ"),
  ("H", "क्"),
  ("I", "ख"),
  ("J", "ग"),
  ("K", "घ"),
  ("L", "ङ"),
  ("M", "च"),
  ("N", "छ"),
  ("O", "ज"),
  ("P", "झ"),
  ("Q", "ट"),
  ("R", "ठ"),
  ("S", "ड"),
  ("T", "ढ"),
  ("U", "ण"),
  ("V", "त"),
  ("W", "थ"),
  ("X", "द"),
  ("Y", "ध"),
  ("Z", "न"),
  ("[", _I_MATRA),
  ("\\", "फ्"),
  ("]", "े" + _REPHA_ANUSVARA),
  ("^", "भ"),
  ("_", "म"),
  ("`", "य"),
  ("a", "र"),
  ("b", "ल"),
  ("c", "ल"),
  ("d", "व"),
  ("e", "श"),
  ("f", "ष"),
  ("g", "स"),
  ("h", "ह"),
  ("i", "ळ"),
  ("j", "क्ष"),
  ("k", "ज्ञ"),
  ("l", "श्र"),
  ("m", "ा"),
  ("n", "प"),
  ("o", "े"),
  ("p", _I_MATRA),
  ("q", _I_ANUSVARA),
  ("r", "ी"),
  ("s", "ी"),
  ("t", "ीं"),
  ("u", "ी" + _REPHA),
  ("v", "ी" + _REPHA_ANUSVARA),
  ("w", "ु"),
  ("x", "ु"),
  ("y", "ू"),
  ("z", "शृ"),
  ("{", _I_MATRA),
  ("|", "ें"),
  ("}", "े" + _REPHA),
  ("~", "ब"),
  # Upper Latin-1 & Win1252 slots
  ("¡", "ै"),
  ("¢", "ैं"),
  ("£", "ै" + _REPHA),
  ("¥", "ृ"),
  ("¦", "ॄ"),
  ("§", "ं"),
  ("¨", "ं"),
  ("©", _REPHA),
  ("ª", _REPHA_ANUSVARA),
  ("«", "्र"),
  ("¬", "ङ्क्ष"),
  ("®", "्रु"),
  ("°", "ॅ"),
  ("±", "ँ"),
  ("²", "्"),
  ("³", "न्"),
  ("´", "्र"),
  ("µ", "़"),
  ("¶", "य"),
  ("¸", "क्क्"),
  ("¹", "क्व्"),
  ("º", "क्त्"),
  ("»", "ख्"),
  ("½", "ग्"),
  ("¾", "ग्न"),
  ("¿", "घ्"),
  ("À", "च्"),
  ("Á", "ज्"),
  ("Ä", "ञ्"),
  ("Å", "ट्ट"),
  ("Æ", "ट्ठ"),
  ("Ç", "ठ्ठ"),
  ("Ê", "ण्"),
  ("Ë", "त्"),
  ("Ì", "त्र"),
  ("Í", "त्र्"),
  ("Î", "त्त्"),
  ("Ï", "थ्"),
  ("Ð", "द्र"),
  ("Ñ", "दृ"),
  ("Ò", "द्ग"),
  ("Ó", "द्घ"),
  ("Ô", "द्द"),
  ("Õ", "द्ध"),
  ("×", "द्ब"),
  ("Ø", "द्भ"),
  ("Ù", "द्म"),
  ("Ú", "द्य"),
  ("Û", "द्व"),
  ("Ü", "ध्"),
  ("Ý", "न्"),
  ("Þ", "न्न"),
  ("ß", "प्"),
  ("à", "प्र"),
  ("á", "प्त"),
  ("ã", "ब्"),
  ("ä", "भ्"),
  ("å", "म्"),
  ("æ", "य्"),
  ("ç", "्य"),
  ("é", "रु"),
  ("ê", "रू"),
  ("ë", "ल्"),
  ("ì", "व्"),
  ("í", "श्"),
  ("î", "ष्"),
  ("ï", "ष्ट"),
  ("ð", "ष्ठ"),
  ("ñ", "स्"),
  ("ò", "स्र"),
  ("ó", "स्त्र"),
  ("ô", "ह्"),
  ("õ", "ह्र"),
  ("ö", "हृ"),
  ("÷", "ह्म"),
  ("ø", "ह्य"),
  ("ú", "क्ष्"),
  ("û", "श्"),
  ("ü", "श्च"),
  ("ý", "श्न"),
  ("þ", "ु"),
  ("ÿ", "ू"),
  ("Œ", "्र"),
  ("œ", "श्व"),
  ("Š", "क्"),
  ("ƒ", "च्च"),
  ("ˆ", "ह्व"),
  ("‘", "म"),
  ("’", "फ्"),
  ("‚", "ज्ज्"),
  ("“", "ङ्ग"),
  ("”", "ङ्घ"),
  ("„", "ल्ल"),
  ("†", "ह्ण"),
  ("‡", "ह्ल"),
  ("•", "ह्न"),
  ("…", "ः"),
  ("‰", "्व"),
  ("‹", "़"),
  ("›", "ॐ"),
  # Strip right-side matra adjuster '>', keep '$' as stem-completion sentinel
  (">", ""),
  ("$", _DOLLAR_STEM),
)

_DOLLAR_STEM_RE = re.compile(
  rf"([कफ]्|क्त्|क्व्|क्क्)"
  rf"([ुूृॄेैोौंँ्र{_REPHA}{_REPHA_ANUSVARA}]*)"
  rf"{_DOLLAR_STEM}"
)
_I_SENTINEL_RE = re.compile(
  rf"([{_I_MATRA}{_I_ANUSVARA}])"
  rf"((?:{_CONS}्)*{_CONS}(?:्र|्य|्व)?)"
)
_REPHA_RE = re.compile(
  rf"((?:{_CONS}्)*{_CONS}(?:[ािीुूृॄॅेैोौ़]|्र|्य|्व)*[ंँ]?)"
  rf"([{_REPHA}{_REPHA_ANUSVARA}])"
)


def decode_shree_dev7(text: str, *, convert_digits: bool = False) -> str:
  """Convert Modular Infotech ``SHREE-DEV7-*`` legacy text to Unicode Devanāgarī.

  Args:
    text: Raw text extracted from a ``SHREE-DEV7-0706``/``0707``/``0708``/``0709``
      font span.
    convert_digits: If True, also transliterate ASCII ``0-9`` to Devanāgarī
      digits ``०-९`` (default False so callers can preserve ASCII numbers when
      desired).
  """
  if not text:
    return ""
  s = text
  for old, new in _MULTI_REPLACEMENTS:
    if old in s:
      s = s.replace(old, new)

  # Handle remaining single characters (preserve ASCII quotes/parens/digits/punctuation)
  single_map = dict(_SINGLE_REPLACEMENTS)
  s = "".join(single_map.get(ch, ch) for ch in s)

  # Resolve '$' right-stem completions for क्/फ्/क्त्/क्व्/क्क् even across medial
  # matras/marks (e.g. Ho$ -> के, º§$ -> क्तं, Hw$ -> कु, H«$ -> क्र, ¸$ -> क्क).
  s = _DOLLAR_STEM_RE.sub(lambda m: m.group(1)[:-1] + m.group(2), s)
  s = s.replace(_DOLLAR_STEM, "")
  # When a typesetter omits '$' directly before a dependent vowel matra (e.g.
  # ñ\wQ> = स्फुट, nL²ºo = पङ्क्ते), the half-form before a vowel sign is full.
  s = re.sub(r"([कफ]्|क्त्|क्व्|क्क्)(?=[ुूृॄेैोौ])", lambda m: m.group(1)[:-1], s)

  # Post-fix nukta before consonant (e.g. µOo -> ज़े)
  s = re.sub(rf"़({_CONS})", r"\1़", s)
  # Collapse halant + aa-matra (completes half-forms like Îm -> त्त, ‚m -> ज्ज, #m -> ञ्च)
  s = s.replace("्ा", "")
  # NOW combine remaining aa-matra + e/ai/candra into o/au/aa-candra
  # (including when anusvāra sat between 'm' and 'o'/'¡', e.g. m§o -> ों)
  s = (
    s.replace("ाॅ", "ॉ")
    .replace("ांे", "ों")
    .replace("ांै", "ौं")
    .replace("ाे", "ो")
    .replace("ाै", "ौ")
    .replace("ाें", "ों")
    .replace("ाैं", "ौं")
  )
  # Collapse accidental double-halant before ्य/्व
  s = s.replace("््", "्")

  # 1. Move visual short-i sentinels right across their consonant cluster
  def _place_i(m: re.Match) -> str:
    mark, cluster = m.group(1), m.group(2)
    return f"{cluster}िं" if mark == _I_ANUSVARA else f"{cluster}ि"

  s = _I_SENTINEL_RE.sub(_place_i, s)
  s = s.replace(_I_MATRA, "ि").replace(_I_ANUSVARA, "िं")

  # 2. Move repha sentinels left before the preceding syllable cluster
  def _place_repha(m: re.Match) -> str:
    syl, mark = m.group(1), m.group(2)
    return f"र्{syl}ं" if mark == _REPHA_ANUSVARA else f"र्{syl}"

  s = _REPHA_RE.sub(_place_repha, s)
  s = s.replace(_REPHA, "र्").replace(_REPHA_ANUSVARA, "र्ं")

  # Fix vowel sign order if anusvāra preceded a vowel sign
  s = re.sub(r"([ंँ]+)([ािीुूृॄॅेैोौ]+)", r"\2\1", s)
  if convert_digits:
    s = s.translate(_DEV_DIGITS)
  return s


class ShreeDev7Converter(Converter):
  """Pure-Python :class:`Converter` for Modular Infotech ``SHREE-DEV7`` fonts."""

  def __init__(self, *, convert_digits: bool = False):
    self.convert_digits = convert_digits

  def convert(self, text: str) -> str:
    return decode_shree_dev7(text, convert_digits=self.convert_digits)


__all__ = [
  "SHREE_DEV7_FONT_FAMILIES",
  "ShreeDev7Converter",
  "decode_shree_dev7",
]
