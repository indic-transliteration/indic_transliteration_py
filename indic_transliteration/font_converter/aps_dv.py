"""Pure-Python converter for APS-DV legacy Devanāgarī fonts.

Covers ``APS-DV-Prakash``, ``APS-DV-Priyanka``, ``APS-DV-Stardust``,
``APS-DV-Tulsi``, ``APS-DV-Vedic``, and related APS Devanāgarī fonts without
requiring Selenium or a browser.
"""

from __future__ import annotations

import re

from indic_transliteration.font_converter import Converter

# Substrings matching APS-DV PDF font names (case-insensitive).
APS_DV_FONT_FAMILIES = (
  "aps-dv",
  "apsdv",
  "aps_dv",
  "aps-c-dv",
  "apscdv",
)

_I_SENTINEL = "\ue030"      # short-i (ef, eq) before visual-to-logical shift
_I_ANUSVARA = "\ue032"      # short-i + anusvāra (eE, eé) before visual-to-logical shift
_REPHA = "\ue031"           # repha (&)
_CONS = r"[क-हक़-य़ळ]"
_MATRAS = "ािीुूृॄॢेैोौंःँॅ"
_DEV_DIGITS = str.maketrans("0123456789", "०१२३४५६७८९")

# Ordered replacement pairs derived from the canonical APS-DV-PRAKASH layout.
# Multi-character sequences MUST precede their single-character prefixes.
_REPLACEMENTS: tuple[tuple[str, str], ...] = (
  # Normalize doubled / visual sequences
  ("FË", "ईं"),
  ("eq", _I_SENTINEL),
  ("ef", _I_SENTINEL),
  ("ss", "s"),
  ("Rb", "R"),
  ("==", "="),
  # Reorder right-hook 'â' (used for क / फ / क्र / क्त) past matras/halant
  ("gâ", "âg"),
  ("gbâ", "âgb"),
  ("bâ", "âb"),
  ("sâ", "âs"),
  ("tâ", "ât"),
  ("dâ", "âd"),
  ("&s", "s&"),
  ("e&â", "eâ&"),
  ("e@â", "eâ@"),
  ("eWâ", "eâW"),
  # Composite glyphs with matra + repha / anusvāra
  ("òeâ", "क्त"),
  ("òeä", "क्त्"),
  ("käeâd", "क्"),
  ("GBâ", "ऊँ"),
  ("heBâ", "फँ"),
  ("HeBâ", "फँ"),
  ("Yeâ", "झ"),
  ("eR", "ीं"),
  ("Dee@", "ऑ"),
  ("X", "ें" + _REPHA),
  ("x", "े" + _REPHA),
  ("Z", "ैं" + _REPHA),
  ("z", "ै" + _REPHA),
  ("eA", "ीं" + _REPHA),
  ("ea", "ी" + _REPHA),
  ("Ë", "ं" + _REPHA),
  ("e|", "र्" + _I_SENTINEL),
  ("eE", _I_ANUSVARA),
  ("eé", _I_ANUSVARA),
  # क/फ/नukta clusters (both 'k' and 'J' carry the 'व' base for 'क' across APS-DV fonts)
  ("›eâ", "क्र"),
  ("kesâ", "के"),
  ("ke=â", "कृ"),
  ("kegâ", "कु"),
  ("ketâ", "कू"),
  ("keâ", "क"),
  ("keä", "क्"),
  ("Jesâ", "के"),
  ("Je=â", "कृ"),
  ("Jegâ", "कु"),
  ("Jetâ", "कू"),
  ("Jeâ", "क"),
  ("Jeä", "क्"),
  ("Ìkeâ", "क़"),
  ("ÌJeâ", "क़"),
  ("ÌHeâ", "फ़"),
  ("Ìheâ", "फ़"),
  ("Ìpe", "ज़"),
  ("ÌKe", "ख़"),
  ("ÌÙe", "य़"),
  ("Ìie", "ग़"),
  ("Heâ", "फ"),
  ("heâ", "फ"),
  ("Heä", "फ्"),
  ("heä", "फ्"),
  ("Ìkeä", "क़्"),
  ("ÌK", "ख़्"),
  # Double danda before single danda; om / ṛ
  ("~~", "॥"),
  ("Ô", "ॐ"),
  ("~", "।"),
  ("$e+", "ऋ"),
  ("Í", "्रू"),
  ("Î", "्रु"),
  ("Œe", "स्त्र"),
  ("Œ", "स्त्र्"),
  ("œe", "स्र"),
  ("œ", "स्र्"),
  ("®", "रु"),
  ("™", "रू"),
  ("¤", "रू"),
  # Multi-char conjuncts with ya-phala
  ("°Ÿe", "ष्ट्य"),
  ("óŸe", "ट्ट्य"),
  ("šŸe", "ट्य"),
  ('"Ÿe', "ठ्य"),
  ("[Ÿe", "ड्य"),
  ("{Ÿe", "ढ्य"),
  # Half-consonants & conjunct ligatures
  ("ß", "श्र्"),
  ("$", "त्र्"),
  ("«", "ग्र्"),
  ("›", "व्र्"),
  ("¿", "ङ्क"),
  ("¼", "ल्ल"),
  ("÷", "ङ्क्ष"),
  ("Ý", "ङ्क्त"),
  ("²", "×"),
  ("Ö", "ह्न"),
  ("Ø", "प्र्"),
  ("Ü", "ह्र"),
  ("ã", "झ्र्"),
  ("ø", "प्र्"),
  ("õ", "द्र"),
  ("#", "क्ष्"),
  ("%", "ज्ञ्"),
  ("V", "न्न्"),
  ("„", "ष्ट"),
  ("…", "ष्ठ"),
  ("‰", "ष्ठ"),
  ("‹", "ङ्घ"),
  ("“", "ङ्ख"),
  ("”", "ङ्ग"),
  ("¢", "ह्य्"),
  ("£", "ह्व"),
  ("¥", "ह्ल"),
  ("©", "द्म्"),
  ("ª", "ट्ठ"),
  ("§", "श्च्"),
  ("°", "ष्ट"),
  ("º", "ड्ढ"),
  ("»", "ङ्क"),
  ("À", "ञ्ज्"),
  ("Á", "ङ्ग"),
  ("Â", "दृ"),
  ("Ã", "ञ्च्"),
  ("Ä", "व्न्"),
  ("Å", "द्य्"),
  ("Æ", "द्भ"),
  ("È", "ङ्ख"),
  ("É", "द्व"),
  ("Ñ", "ढ्ढ"),
  ("Õ", "श्व्"),
  ("æ", "द्ध"),
  ("ñ", "ड्ड"),
  ("ò", "त्त्"),
  ("ó", "ट्ट"),
  ("ô", "द्ब"),
  ("ö", "द्द"),
  ("ù", "हृ"),
  ("ú", "ठ्ठ"),
  ("û", "द्ग"),
  ("þ", "ह्ण"),
  ("ÿ", "ह्म्"),
  ("Ì[", "ड़"),
  ("Ì{", "ढ़"),
  # Subjoined consonant forms
  (">", "्न"),
  ("Ÿ", "्य्"),
  ("^", "्र"),
  ("Ç", "्र"),
  ("ü", "्र"),
  ("ê", "्ल"),
  # Independent vowels
  ("De", "अ"),
  ("F&", "ई"),
  ("F", "इ"),
  ("Gâ", "ऊ"),
  ("G", "उ"),
  ("è", "ऌ"),
  ("S", "ए"),
  ("T", "ऊ"),
  # Consonants (half-forms take 'e' = 'ा' to become full consonants via '्ा' -> '')
  ("¡", "ख्र्"),
  ("K", "ख्"),
  ("i", "ग्"),
  ("I", "घ्"),
  ("*", "ङ"),
  ("Û", "च्"),
  ("Ú", "छ"),
  ("p", "ज्"),
  ("P", "झ्"),
  ("_", "ञ्"),
  ("š", "ट"),
  ('"', "ठ"),
  ("[", "ड"),
  ("{", "ढ"),
  ("C", "ण्"),
  ("l", "त्"),
  ("L", "थ्"),
  ("o", "द"),
  ("O", "ध्"),
  ("v", "न्"),
  ("h", "प्"),
  ("H", "प्"),
  ("y", "ब्"),
  ("Y", "भ्"),
  ("c", "म्"),
  ("Ù", "य्"),
  ("j", "र"),
  ("u", "ल्"),
  ("}", "ल"),
  ("à", "ळ्"),
  ("k", "व्"),
  ("J", "व्"),
  ("U", "ळ"),
  ("M", "श्"),
  ("ç", "श्"),
  ("ë", "श्"),
  ("<", "ष्"),
  ("m", "स्"),
  ("å", "ह्"),
  ("n", "ह"),
  ("N", "र्\u200d"),
  # Dependent vowel signs & modifiers
  ("er", "ी"),
  ("e", "ा"),
  ("¦", "ा"),
  ("¶", "ा"),
  ("ƒ", "ा"),
  ("†", "ा"),
  ("‡", "ा"),
  ("á", "ा"),
  ("ì", "ा"),
  ("í", "ा"),
  ("î", "ा"),
  ("g", "ु"),
  ("Ï", "ु"),
  ("t", "ू"),
  ("Ò", "ू"),
  ("=", "ृ"),
  ("¸", "ॄ"),
  ("ï", "ॢ"),
  ("s", "े"),
  ("w", "ै"),
  ("b", "ं"),
  ("B", "ँ"),
  ("Š", "ः"),
  ("d", "्"),
  ("]", "़"),
  ("Ì", "़"),
  ("@", "ॅ"),
  ("Ó", "ऽ"),
  ("Ê", "॰"),
  ("Q", "ैं"),
  ("W", "ें"),
  ("·", "="),
  ("&", _REPHA),
)

_CLEANUP_REPLACEMENTS: tuple[tuple[str, str], ...] = (
  ("्ा", ""),
  ("्ो", "े"),
  ("्ौ", "ै"),
  ("अो", "ओ"),
  ("अा", "आ"),
  ("आै", "औ"),
  ("आे", "ओ"),
  ("ाो", "ो"),
  ("ाॅ", "ॉ"),
  ("ॅा", "ॉ"),
  ("ाे", "ो"),
  ("एे", "ऐ"),
  ("ंु", "ुं"),
  ("ेे", "े"),
  ("अै", "ऐ"),
  ("अे", "ए"),
  ("ंा", "ां"),
  ("अॅ", "ॲ"),
  ("ाै", "ौ"),
  ("ैा", "ौ"),
  ("ंृ", "ृं"),
  ("ँा", "ाँ"),
  ("ँू", "ूँ"),
  ("ेा", "ो"),
  ("ंे", "ें"),
  ("ाें", "ों"),
  ("ॅं", "ँ"),
  ("ंॅ", "ँ"),
  ("ंू", "ूं"),
  (" ः", " :"),
)


def _reorder_short_i(text: str) -> str:
  # Move pre-base short-i / short-i+anusvāra sentinels right past consonant cluster
  text = re.sub(
    rf"([{_I_SENTINEL}{_I_ANUSVARA}])({_CONS}(?:्{_CONS})*)",
    r"\2\1",
    text,
  )
  text = text.replace(_I_SENTINEL, "ि").replace(_I_ANUSVARA, "िं")
  # Shift ि / िं past any trailing halant+consonant cluster
  text = re.sub(rf"ि((?:्{_CONS})+)", r"\1ि", text)
  text = re.sub(rf"िं((?:्{_CONS})+)", r"\1िं", text)
  return text


def _reorder_repha(text: str) -> str:
  while _REPHA in text:
    pos = text.find(_REPHA)
    if pos == 0:
      text = "र्" + text[1:]
      continue
    # Walk backwards over dependent vowel signs / modifiers
    i = pos - 1
    while i >= 0 and text[i] in _MATRAS:
      i -= 1
    # Walk backwards over preceding conjunct half-consonants (C + ्)
    while i >= 2 and text[i - 1] == "्":
      i -= 2
    if i < 0:
      i = 0
    cluster = text[i:pos]
    text = text[:i] + "र्" + cluster + text[pos + 1:]
  return text


def decode_aps_dv(text: str, *, convert_digits: bool = False) -> str:
  """Convert an ``APS-DV`` (Prakash/Priyanka/Stardust/Tulsi) string to Unicode Devanāgarī."""
  if not text:
    return text

  out = text
  # Handle stray half-क/फ right-hook 'â' after any intervening matras/halant (e.g. 'kegâ', 'kedâ', 'keâ&')
  out = re.sub(r"([dgtbswW@&]+)â", r"â\1", out)
  # Also handle visarga ':' when immediately following a Devanagari letter/matra
  for src, dst in _REPLACEMENTS:
    if src in out:
      out = out.replace(src, dst)

  # Convert colon ':' attached to Devanagari text into visarga 'ः'
  out = re.sub(r"(?<=[\u0900-\u0963]):", "ः", out)

  for src, dst in _CLEANUP_REPLACEMENTS:
    if src in out:
      out = out.replace(src, dst)

  out = _reorder_short_i(out)
  out = _reorder_repha(out)

  # Second cleanup pass after reordering (e.g., if 'ि' landed before 'ा' or vowel combos formed)
  for src, dst in _CLEANUP_REPLACEMENTS:
    if src in out:
      out = out.replace(src, dst)

  if convert_digits:
    out = out.translate(_DEV_DIGITS)

  return out


class ApsDvConverter(Converter):
  """Converter for ``APS-DV-*`` (Prakash, Priyanka, Stardust, Tulsi) legacy fonts."""

  def __init__(self, *, convert_digits: bool = False):
    self.convert_digits = convert_digits

  def convert(self, text: str) -> str:
    return decode_aps_dv(text, convert_digits=self.convert_digits)
