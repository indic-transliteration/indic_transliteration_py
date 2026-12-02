"""Pure-Python converter for ``Walkman-Chanakya-905`` (and 901/902) Devanāgarī fonts.

Handles the right-hook ``Q`` completion used for ``क`` (``oQ``) and ``फ`` (``iQ``)
alongside KrutiDev-derived consonant, conjunct, short-i, and repha mappings
without requiring Selenium or a browser.
"""

from __future__ import annotations

import re

from indic_transliteration.font_converter import Converter

# Substrings matching Walkman-Chanakya PDF font names (case-insensitive).
WALKMAN_CHANAKYA_FONT_FAMILIES = (
  "walkman-chanakya",
  "walkmanchanakya",
  "walkman_chanakya",
)

_I_SENTINEL = "\ue040"       # short-i (f, ¯)
_I_ANUSVARA = "\ue041"       # short-i + anusvāra (Ż)
_REPHA = "\ue042"            # repha (Z)
_CONS = r"[क-हक़-य़ळ]"
_DEV_DIGITS = str.maketrans("0123456789", "०१२३४५६७८९")

_REPLACEMENTS: tuple[tuple[str, str], ...] = (
  # Normalize repeated matras and ordering
  ("aa", "a"),
  ("ZZ", "Z"),
  ("sas", "sa"),
  ("as", "sa"),
  ("Q+Z", "QZ+"),
  # Quotes & nukta-ja (in Walkman-Chanakya905: ¶=“, ¸=”, ”=ज़् so ”k=ज़, ”ksa=ज़ें)
  ("‘", '"'),
  ("’", '"'),
  ("“", "'"),
  ("”k", "ज़"),
  ("”", "ज़्"),
  ("¶", "“"),
  ("¸", "”"),
  # Special Devanagari digits & conjuncts (in Walkman-Chanakya905: ˆ=द्ब, ‰=द्भ)
  ("ƒ", "१"),
  ("„", "२"),
  ("…", "३"),
  ("†", "४"),
  ("‡", "५"),
  ("ˆ", "द्ब"),
  ("‰", "द्भ"),
  ("Š", "८"),
  ("‹", "९"),
  ("Œ", "०"),
  ("å", "द्ग"),
  ("ý", "३"),
  ("œ", "द्ब्र"),
  # Independent vowels
  ("v‚", "ऑ"),
  ("vks", "ओ"),
  ("vkS", "औ"),
  ("vk", "आ"),
  ("v", "अ"),
  ("b±", "ईं"),
  ("Ã", "ई"),
  ("bZ", "ई"),
  ("b", "इ"),
  ("mQ", "ऊ"),
  ("m", "उ"),
  ("Å", "ऊ"),
  (",s", "ऐ"),
  (",", "ए"),
  ("½", "ऋ"),
  ("˝", "ऋ"),
  # Nukta forms
  ("d+", "क़"),
  ("[+", "ख़्"),
  ("x+", "ग़"),
  ("T+", "ज़्"),
  ("t+", "ज़"),
  ("M+", "ड़"),
  ("<+", "ढ़"),
  ("¶+", "फ़्"),
  ("I+kQ", "फ़"),
  ("i+Q", "फ़"),
  (";+", "य़"),
  ("j+", "ऱ"),
  ("u+", "ऩ"),
  # Consonants (including Walkman-Chanakya oQ=क, iQ=फ)
  ("d", "क"),
  ("D", "क्"),
  ("£", "र्" + _I_SENTINEL),
  ("[", "ख्"),
  ("x", "ग"),
  ("X", "ग्"),
  ("Äõ", "ङ्ग"),
  ("Äï", "ङ्क"),
  ("Ä", "ङ"),
  ("?", "घ्"),
  ("³", "ङ"),
  ("p", "च"),
  ("P", "च्"),
  ("N", "छ"),
  ("t", "ज"),
  ("T", "ज्"),
  (">", "झ"),
  ("÷", "झ्"),
  ("Ö", "झ्"),
  ("¥", "ञ"),
  ("V", "ट"),
  ("B", "ठ"),
  ("M", "ड"),
  ("<", "ढ"),
  (".", "ण्"),
  ("r", "त"),
  ("R", "त्"),
  ("F", "थ्"),
  ("n", "द"),
  ("/", "ध"),
  ("Ë", "ध्"),
  ("è", "ध्"),
  ("č", "ध्"),
  ("u", "न"),
  ("U", "न्"),
  ("IkQ", "फ"),
  ("iQ", "फ"),
  ("i", "प"),
  ("I", "प्"),
  ("c", "ब"),
  ("C", "ब्"),
  ("Ò", "भ"),
  ("H", "भ्"),
  ("e", "म"),
  ("E", "म्"),
  (";", "य"),
  ("Õ", "य्"),
  ("j", "र"),
  ("y", "ल"),
  ("Y", "ल्"),
  ("G", "ळ"),
  ("o+Q", "क़"),
  ("oQ", "क"),
  ("OkQ", "क"),
  ("OQ", "क्"),
  ("Ok", "व"),
  ("o", "व"),
  ("O", "व्"),
  ("×", "ञ्"),
  ("Â", "न्न"),
  ("Üo", "श्व"),
  ("Üz", "श्र्"),
  ("Ü", "श्"),
  ("'", "श्"),
  ('"', "ष्"),
  ("l", "स"),
  ("L", "स्"),
  ("g", "ह"),
  # Conjuncts & ligatures
  ("Ń", "कृ"),
  ("Ñ", "कृ"),
  ("—", "कृ"),
  ("ô", "क्क"),
  ("äQ", "क्त"),
  ("ä", "त्त"),
  ("{", "क्ष्"),
  ("K", "ज्ञ"),
  ("êð", "ट्ट"),
  ("ê", "ट्ट"),
  ("Í", "ट्ट"),
  ("ë", "ट्ठ"),
  ("Î", "ट्ठ"),
  ("ð", "ठ्ठ"),
  ("Ï", "ड्ड"),
  ("ì", "ड्ड"),
  ("ï", "ड्ढ"),
  ("Ô", "्य"),
  ("Ù", "त्त्"),
  ("Ú", "फ्र"),
  ("Ů", "त्त्"),
  ("=", "त्र्"),
  ("«", "त्र्"),
  ("–", "दृ"),
  ("Ì", "द्द"),
  ("í", "द्द"),
  ("Ľ", "द्ध"),
  ("¼", "द्ध"),
  ("˜", "ु"),
  ("ö", "द्भ"),
  ("|", "द्य"),
  ("}", "द्व"),
  ("é", "न्न"),
  ("™", "न्न्"),
  ("ó", "स्त्र"),
  ("â", "हृ"),
  ("à", "ह्न"),
  ("ã", "ह्म"),
  ("á", "ह्य"),
  ("º", "ह्"),
  ("J", "श्र"),
  ("Ø", "क्र"),
  ("Ř", "क्र"),
  ("Ý", "फ्र"),
  ("æ", "द्र"),
  ("ç", "प्र"),
  ("Á", "प्र"),
  ("प्रQ", "फ्र"),
  ("व्रQ", "क्र"),
  ("#", "रु"),
  (":", "रू"),
  ("Ó", "्य"),
  ("î", "्य"),
  ("z", "्र"),
  ("ª", "्र"),
  ("Ş", "्र"),
  # Composite matra + repha / anusvāra
  ("È", "ीं"),
  ("Ê", "Zी"),
  ("›", "Zैं"),
  ("õ", "Zैं"),
  ("±", "Zं"),
  ("Æ", "र्" + _I_SENTINEL),
  ("É", "र्" + _I_ANUSVARA),
  # Resolve half-consonant + aa-matra ('k') -> full consonant
  ("्k", ""),
  # Vowel signs & punctuation
  ("‚", "ॉ"),
  ("¨", "ो"),
  ("®", "ो"),
  ("ks", "ो"),
  ("©", "ौ"),
  ("kS", "ौ"),
  ("h", "ी"),
  ("q", "ु"),
  ("w", "ू"),
  ("`", "ृ"),
  ("s", "े"),
  ("¢", "े"),
  ("S", "ै"),
  ("a", "ं"),
  ("¡", "ँ"),
  ("ˇ", "ँ"),
  ("%", "ः"),
  ("W", "ॅ"),
  ("•", "ऽ"),
  ("∙", "ऽ"),
  ("·", "ऽ"),
  ("~", "्"),
  ("+", "़"),
  ("k", "ा"),
  ("A", "।"),
  ("ñ", "॰"),
  ("\\", "?"),
  ("^", "‘"),
  ("*", "’"),
  ("Þ", "“"),
  ("ß", "”"),
  ("μ", "-"),
  ("¿", "ऽ"),
  ("_", ";"),
  ("À", "}"),
  ("¾", "="),
  ("-", "."),
  ("&", "-"),
  ("]", ","),
  ("@", "/"),
  (" ः", " :"),
  ("अौ", "औ"),
  ("अो", "ओ"),
  ("आॅ", "ऑ"),
  ("आे", "ओ"),
  ("आै", "औ"),
  ("ाे", "ो"),
  ("ाॅ", "ॉ"),
  ("ाो", "ो"),
)


def decode_walkman_chanakya(text: str, *, convert_digits: bool = False) -> str:
  """Convert a ``Walkman-Chanakya-905`` string to Unicode Devanāgarī."""
  if not text:
    return text

  out = text
  # Remove stray spaces immediately before dependent vowel signs / right-hooks
  out = re.sub(r" ([kzsSqwWa¡`±ZQ+‚¨®©h¢ˇ%•∙·~ÈÊ›õ])", r"\1", out)
  # Pull right-hook 'Q', nukta '+', and rakāra 'ª' before intervening matras/halant
  # (e.g., osQ -> oQs -> के, iwQ -> iQw -> फू, o~Q -> oQ~ -> क्)
  out = re.sub(r"([ZzsSqwa¡`~]+)Q", r"Q\1", out)
  out = re.sub(r"([ZzsSqwa¡`]+)\+", r"+\1", out)
  out = re.sub(r"([ZzsSqwa¡`]+)ª", r"्र\1", out)

  # Protect short-i 'f' and repha 'Z' (and variants '¯', 'Ł', 'Ż')
  for src, dst in _REPLACEMENTS:
    if src in out:
      out = out.replace(src, dst)

  # Convert remaining short-i and repha markers into sentinels
  out = out.replace("¯", _I_SENTINEL).replace("f", _I_SENTINEL)
  out = out.replace("Ł", "र्" + _I_SENTINEL)
  out = out.replace("Ż", _I_ANUSVARA)
  out = out.replace("Z", _REPHA)

  # Move short-i / short-i+anusvāra right past consonant cluster
  out = re.sub(
    rf"([{_I_SENTINEL}{_I_ANUSVARA}])({_CONS}(?:्{_CONS})*)",
    r"\2\1",
    out,
  )
  out = out.replace(_I_SENTINEL, "ि").replace(_I_ANUSVARA, "िं")

  # Move repha left before consonant cluster + dependent vowel signs
  out = re.sub(
    rf"((?:{_CONS}्)*{_CONS}[ािीुूृेैोौंँ]*){_REPHA}",
    r"र्\1",
    out,
  )
  out = out.replace(_REPHA, "र्")

  # Fix misordered vowel+rakāra, anusvāra/candrabindu before vowel sign, duplicate vowel signs, decimal dots
  out = re.sub(r"([ािीुूृेैोौ])(्र)", r"\2\1", out)
  out = re.sub(r"([ंँ॰])([ािीुूृेैोौ])", r"\2\1", out)
  out = re.sub(r"([ािीुूृेैोौंँ])([ािीुूृेैोौ])", r"\1", out)
  out = re.sub(r"([0-9])ण्", r"\1.", out)
  out = re.sub(r"ण्([0-9])", r".\1", out)

  if convert_digits:
    out = out.translate(_DEV_DIGITS)

  return out


class WalkmanChanakyaConverter(Converter):
  """Converter for ``Walkman-Chanakya-905`` (and 901/902) legacy Devanāgarī fonts."""

  def __init__(self, *, convert_digits: bool = False):
    self.convert_digits = convert_digits

  def convert(self, text: str) -> str:
    return decode_walkman_chanakya(text, convert_digits=self.convert_digits)
