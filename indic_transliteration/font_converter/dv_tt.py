"""Pure-Python converter for C-DAC ISM ``DV-TT*`` legacy Devanāgarī fonts.

Covers ``DV-TTSurekh``, ``DV-TTSurekhEN``, ``DV1-TTSurekh``, ``DV-TTYogesh``,
``DV-TTAakash``, ``DV-TTVedicNormal``, ``SD-TTSurekh``, and related ISM fonts
without requiring Selenium or a browser.
"""

from __future__ import annotations

import re

from indic_transliteration.font_converter import Converter

# Substrings matching C-DAC ISM DV-TT Devanāgarī PDF font names (case-insensitive).
DV_TT_FONT_FAMILIES = (
  "dv-tt",
  "dv1-tt",
  "dvtt",
)

# Substrings matching C-DAC ISM SD-TT supplemental conjunct fonts (paired with DV-TT).
SD_TT_FONT_FAMILIES = (
  "sd-tt",
  "sd1-tt",
  "sdtt",
)

# Character map for C-DAC SD-TT supplemental conjunct spans (e.g. SD-TTSurekh-Normal).
SD_TT_CHAR_MAP = {
  "ˆ": "ञ्च्",   # U+02C6 (completed by following DV-TT 'É' -> ञ्च, e.g. कथञ्चित्)
  "Ÿ": "ष्ट",    # U+0178 (e.g. विशिष्ट, स्पष्ट, द्रष्टृत्वेन)
  "”": "प्त्",   # U+201D (e.g. सुषुप्त्युत्क्रान्त्योः, सुषुप्तौ)
  "™": "ल",     # U+2122 (Vedic/South-Indian ल, e.g. भूतपाल, स्पष्टलिङ्गता)
  "‰": "ञ्ज्",   # U+2030 (e.g. परिष्वञ्जकः)
  "o": "द्ध",    # U+006F (supplemental 1-char SD-TTSurekh-Normal span, e.g. राद्धान्त)
}

# Full-body SD-TTSurekh conjunct overrides (applied BEFORE DV-TT replacements when
# decoding standalone SD-TTSurekh body text; keeps 'o' -> दृ as in DV-TT).
_SD_TT_FULL_REPLACEMENTS = (
  ("\n~", "ङ्कृ"),  # byte 0x0A + ~ (e.g. हुङ्कृतश्च)
  ("Y~", "ङ्कृ"),   # variant seen in अलङ्कृता
  ("\nó", "ङ्क"),   # byte 0x0A + spacer (e.g. वेङ्कटनाथार्यः, अलङ्कारः, शङ्का)
  ("ZÝó", "ङ्कु"),  # variant seen in अङ्कुरान् (distinct from ZÉ = झ)
  ("Zó", "ङ्क"),    # variant seen in द्विजराजाङ्क, अकळङ्कताम्
  ("5É", "श्च"),    # variant seen in कश्चित्, नीलकण्ठाश्च (keeps standalone digit 5 intact)
  ("C›", "क्लृ"),   # e.g. अनवक्लृप्त
  ("×", "स्न्"),    # e.g. स्नेह, स्नान (distinct from DV-TT ु)
  ("«", "ष्ट्व"),   # e.g. स्पृष्ट्वा, दृष्ट्वा
  ("ˆ", "ञ्च्"),
  ("Ÿ", "ष्ट"),
  ("”", "प्त्"),
  ("™", "ल"),
  ("‰", "ञ्ज्"),
  ("ƒ", "ङ्ग"),
  ("‚", "ङ्ख"),
  ("„", "ङ्घ"),
  ("‘", "द्भ"),
  ("’", "द्ग"),
  ("˜", "ङ्क्त"),
  ("•", "ङ्क्त"),
  ("ā", "श्ल"),
  ("š", "ल्ल"),
  ("à", "ह्ण"),
  ("á", "ह्न"),
  ("â", "ह्व"),
  ("í", "्न"),
  ("î", "्न"),
  ("ï", "्न"),
  ("›", "ऌ"),
  ("$", "ॐ"),
  ("(", "श्च्"),
  ("‹", "त्न्"),
  ("D", "क्क"),
  ("F", "क्व"),
  ("K", "क्ल"),
  ("W", "ज्ज्"),
  ("c", "च्च्"),
  ("g", "द्ग"),
  ("¢", "ष्ठ"),
  ("Û", "स्त्र्"),
  ("~", "ृ"),
)

# Private sentinels for visual-to-logical reordering (never appear in real input).
_I_MATRA = "\ue010"         # short-i (moves right across consonant cluster)
_I_ANUSVARA = "\ue011"      # short-i + anusvāra (moves right as िं)
_I_REPHA = "\ue012"         # short-i + repha (moves right as ि, then र् before cluster)
_I_REPHA_ANUSVARA = "\ue013"  # short-i + repha + anusvāra (िं + र् before cluster)
_REPHA = "\ue014"           # repha (moves left before consonant cluster)
_REPHA_ANUSVARA = "\ue015"  # repha + anusvāra (ं stays, र् moves left)

_CONS = r"[क-हक़-य़ळ]"
_MATRAS = r"[ािीुूृॄॅेैोौंँः़्]*"

# Ordered multi-char and single-char replacements for DV-TT legacy encoding.
_REPLACEMENTS = (
  # Normalize Greek mu (U+03BC, often emitted by PDF extractors for Win1252 0xB5) to µ
  ("μ", "µ"),
  # Strip DV-TT zero-width connector/spacer glyphs (0xF0..0xFE and 0xC3 spacer)
  ("ð", ""),
  ("ñ", ""),
  ("ò", ""),
  ("ó", ""),
  ("ô", ""),
  ("õ", ""),
  ("ö", ""),
  ("÷", ""),
  ("ø", ""),
  ("ù", ""),
  ("ú", ""),
  ("û", ""),
  ("ü", ""),
  ("ý", ""),
  ("þ", ""),
  ("Ã", ""),
  # Compound punctuation & vowel signs
  ("**", "॥"),
  ("*", "।"),
  ("%", "ऽ"),
  ("&", "ः"),
  ("7$", "ष्ट"),
  ("£Ã", "फ़्र"),
  ("+Éä", "ओ"),
  ("+Éè", "औ"),
  ("+Éå", "ओं"),
  ("+Éé", "औं"),
  ("+Éæ", "ओ" + _REPHA),
  ("+Éê", "औ" + _REPHA),
  ("+É", "आ"),
  ("+", "अ"),
  ("<È", "ईं"),
  ("<Ç", "ई"),
  ("<", "इ"),
  (">", "ऊ"),
  ("=", "उ"),
  ("@", "ऋ"),
  ("A", "ॠ"),
  ("Bå", "ऐं"),
  ("Bä", "ऐ"),
  ("‹ä", "ऐ"),
  ("B", "ए"),
  ("‹", "ए"),
  # Consonants & conjuncts
  ("C", "क्"),
  ("D", "क़्"),
  ("E", "क"),
  ("F", "क़"),
  ("G", "क्र"),
  ("H", "क्त"),
  ("I", "क्ष्"),
  ("J", "ख्"),
  ("K", "ख़्"),
  ("L", "ख्र्"),
  ("M", "ग्"),
  ("N", "ग़्"),
  ("O", "ग्र्"),
  ("P", "घ्"),
  ("Q", "घ्र्"),
  ("R", "ङ"),
  ("S", "च्"),
  ("T", "च्र्"),
  ("U", "छ"),
  ("V", "ज्"),
  ("W", "ज़्"),
  ("X", "ज्र्"),
  ("Y", "ज्ञ्"),
  ("Z", "झ्"),
  ("[", "झ्र्"),
  ("\\", "ञ्"),
  ("]", "ट"),
  ("^", "ट्ट"),
  ("_", "ट्ठ"),
  ("`", "ठ"),
  ("a", "ठ्ठ"),
  ("b", "ड"),
  ("c", "ड़"),
  ("d", "ड्ड"),
  ("e", "ड्ढ"),
  ("f", "ढ"),
  ("g", "ढ़"),
  ("h", "ण्"),
  ("i", "त्"),
  ("j", "त्र्"),
  ("k", "त्त्"),
  ("l", "थ्"),
  ("m", "थ्र्"),
  ("n", "द"),
  ("o", "दृ"),
  ("p", "द्र"),
  ("q", "द्द"),
  ("r", "द्ध"),
  ("s", "द्म"),
  ("t", "द्य"),
  ("u", "द्व"),
  ("v", "ध्"),
  ("w", "ध्र्"),
  ("x", "न्"),
  ("y", "न्र्"),
  ("z", "न्न्"),
  ("{", "प्"),
  ("|", "प्र्"),
  ("}", "फ्"),
  ("~", "फ़्"),
  ("¡", "फ"),
  ("¢", "फ़"),
  ("£", "फ्र"),
  ("¤", "ब्"),
  ("¥", "ब्र्"),
  ("¦", "भ्"),
  ("§", "भ्र्"),
  ("¨", "म्"),
  ("©", "म्र्"),
  ("ª", "य्"),
  ("«", "य्र्"),
  ("¬", "्य"),
  ("®", "र"),
  ("¯", "रु"),
  ("°", "रू"),
  ("±", "ल्"),
  ("²", "ळ्"),
  ("³", "ळ"),
  ("´", "व्"),
  ("µ", "व्र्"),
  ("¶", "श्"),
  ("•", "श्व्"),
  ("·", "श्व्"),
  ("¸", "श्र्"),
  ("¹", "ष्"),
  ("º", "स्"),
  ("»", "स्र्"),
  ("¼", "ह्"),
  ("½", "ह"),
  ("¾", "हृ"),
  ("¿", "ह्र"),
  ("À", "ह्म"),
  ("Á", "ह्य"),
  # Combining marks & vowel signs: emit single matras FIRST, then collapse '्ा' -> '',
  # and ONLY AFTER that combine 'ाे' -> 'ो' / 'ाै' -> 'ौ' so half-cons + 'É' + 'ä'
  # (e.g. '¨Éä' = म् + ा + े) becomes 'मे' rather than 'म्ो'!
  ("É", "ा"),
  ("Â", "्"),
  ("Ä", "ँ"),
  ("Å", "्र"),
  ("Æ", "ं"),
  ("Ç", _REPHA),
  ("È", _REPHA_ANUSVARA),
  ("Ê", _I_MATRA),
  ("Ë", _I_ANUSVARA),
  ("Ì", _I_REPHA),
  ("Í", _I_REPHA_ANUSVARA),
  ("Î", _I_MATRA),
  ("Ï", _I_ANUSVARA),
  ("Ð", _I_REPHA),
  ("Ñ", _I_REPHA_ANUSVARA),
  ("Ò", "ी"),
  ("Ó", "ीं"),
  ("Ô", "ी" + _REPHA),
  ("Õ", "ी" + _REPHA_ANUSVARA),
  ("Ö", "ु"),
  ("×", "ु"),
  ("Ø", "्रु"),
  ("Ù", "ु"),
  ("Ú", "ू"),
  ("Û", "ू"),
  ("Ü", "ू"),
  ("Ý", "ू"),
  ("Þ", "ृ"),
  ("ß", "ॄ"),
  ("ä", "े"),
  ("å", "ें"),
  ("æ", "े" + _REPHA),
  ("ç", "े" + _REPHA_ANUSVARA),
  ("è", "ै"),
  ("é", "ैं"),
  ("ê", "ै" + _REPHA),
  ("ë", "ै" + _REPHA_ANUSVARA),
  ("ì", "ॅ"),
  # Collapse halant + aa-matra (completing half-consonants into full consonants)
  ("्ा", ""),
  # Combine aa-matra + e/ai/candra matras into o/au/o-repha/au-repha/aa-candra
  ("ाे", "ो"),
  ("ाै", "ौ"),
  ("ाें", "ों"),
  ("ाैं", "ौं"),
  ("ाॅ", "ॉ"),
  ("आे", "ओ"),
  ("आै", "औ"),
  ("आें", "ओं"),
  ("आैं", "औं"),
  ("आॅ", "ऑ"),
)

_I_SENTINEL_RE = re.compile(
  rf"([{_I_MATRA}{_I_ANUSVARA}{_I_REPHA}{_I_REPHA_ANUSVARA}])"
  rf"((?:{_CONS}्)*{_CONS}(?:्र|्य)?)"
)
_REPHA_RE = re.compile(
  rf"((?:{_CONS}्)*{_CONS}(?:[ािीुूृॄॅेैोौ़]|्र|्य)*[ंँ]?)"
  rf"([{_REPHA}{_REPHA_ANUSVARA}])"
)


def decode_dv_tt(text: str, *, vedic: bool = False) -> str:
  """Convert C-DAC ISM ``DV-TT*`` legacy Devanāgarī text to Unicode Devanāgarī.

  Args:
    text: Raw text extracted from a ``DV-TTSurekh`` / ``DV-TTYogesh`` /
      ``DV-TTVedicNormal`` / ``SD-TTSurekh`` font span.
    vedic: When True, also convert ``DV-TTVedicNormal`` accent codes
      (``ÉS`` -> ``॒``, ``ÉM`` -> ``॑``, ``«`` -> ``ꣳ``).
  """
  if not text:
    return ""
  s = text
  if vedic:
    s = s.replace("ÉS", "॒").replace("ÉM", "॑").replace("«", "ꣳ")

  for old, new in _REPLACEMENTS:
    if old in s:
      s = s.replace(old, new)

  # 1. Move visual short-i sentinels right across their consonant cluster
  def _place_i(m: re.Match) -> str:
    mark, cluster = m.group(1), m.group(2)
    if mark == _I_MATRA:
      return f"{cluster}ि"
    if mark == _I_ANUSVARA:
      return f"{cluster}िं"
    if mark == _I_REPHA:
      return f"र्{cluster}ि"
    return f"र्{cluster}िं"

  s = _I_SENTINEL_RE.sub(_place_i, s)
  # Clean any dangling short-i sentinels (e.g. before space/punctuation)
  s = (
    s.replace(_I_MATRA, "ि")
    .replace(_I_ANUSVARA, "िं")
    .replace(_I_REPHA, "ि" + _REPHA)
    .replace(_I_REPHA_ANUSVARA, "िं" + _REPHA)
  )

  # 2. Move repha sentinels left before the preceding syllable cluster
  def _place_repha(m: re.Match) -> str:
    syl, mark = m.group(1), m.group(2)
    if mark == _REPHA_ANUSVARA:
      return f"र्{syl}ं"
    return f"र्{syl}"

  s = _REPHA_RE.sub(_place_repha, s)
  s = s.replace(_REPHA, "र्").replace(_REPHA_ANUSVARA, "र्ं")

  # 3. Clean post-processing for Vedic accents if present
  if vedic:
    s = re.sub(r"([॒॑]+)([ािीुूृेैोौंःँ]+)", r"\2\1", s)
    s = re.sub(r"([॒॑]+)(्र|्य)", r"\2\1", s)

  # Ensure anusvāra / chandrabindu never precedes a vowel sign
  s = re.sub(r"([ंँ]+)([ािीुूृॄॅेैोौ]+)", r"\2\1", s)
  return s


def decode_sd_tt(text: str, *, full: bool = False) -> str:
  """Convert C-DAC ``SD-TT*`` Sanskrit Devanāgarī glyphs to Unicode Devanāgarī.

  Args:
    text: Raw text from an ``SD-TT*`` font span.
    full: When False (default), applies :data:`SD_TT_CHAR_MAP` for short supplemental
      conjunct spans paired with ``DV-TT*`` (preserving ``o`` -> ``द्ध``). When True,
      decodes full-body ``SD-TTSurekh`` text (including its Sanskrit conjunct slots
      and full ``DV-TT`` vowel/repha reordering, keeping ``o`` -> ``दृ``).
  """
  if not text:
    return ""
  if not full:
    return "".join(SD_TT_CHAR_MAP.get(ch, ch) for ch in text)
  s = text
  for old, new in _SD_TT_FULL_REPLACEMENTS:
    if old in s:
      s = s.replace(old, new)
  return decode_dv_tt(s)


class DvTtConverter(Converter):
  """Pure-Python :class:`Converter` for C-DAC ISM ``DV-TT*`` / ``SD-TT*`` fonts."""

  def __init__(self, *, vedic: bool = False):
    self.vedic = vedic

  def convert(self, text: str) -> str:
    return decode_dv_tt(text, vedic=self.vedic)


# Convenient alias matching common font name
DvTtSurekhConverter = DvTtConverter

__all__ = [
  "DV_TT_FONT_FAMILIES",
  "DvTtConverter",
  "DvTtSurekhConverter",
  "SD_TT_CHAR_MAP",
  "SD_TT_FONT_FAMILIES",
  "decode_dv_tt",
  "decode_sd_tt",
]
