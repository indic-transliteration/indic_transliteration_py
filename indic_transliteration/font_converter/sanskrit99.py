"""Pure-Python converter for Omkarananda Ashram ``Sanskrit 99`` / ``Sanskrit 98`` fonts.

Covers ``Sanskrit99``, ``Sanskrit 99``, ``Sanskrit98``, ``Sanskrit 98``, and
compatible XDVNG-layout Devanāgarī fonts without requiring external tools.
"""

from __future__ import annotations

import re
from typing import Dict

from indic_transliteration.font_converter import Converter

# Substrings matching Sanskrit99 / Sanskrit98 PDF font names (case-insensitive).
SANSKRIT99_FONT_FAMILIES = ("sanskrit99", "sanskrit 99", "xdvng")
SANSKRIT98_FONT_FAMILIES = ("sanskrit98", "sanskrit 98")

_I_SENTINEL = "\ue050"          # pre-base short-i (i) before visual-to-logical shift
_REPHA = "\ue051"               # post-cluster repha (R)
_REPHA_ANUSVARA = "\ue052"      # post-cluster repha + anusvāra (¡)

_CONS = r"[\u0915-\u0939\u0958-\u095f]"
_CLUSTER = rf"(?:{_CONS}\u094d)*{_CONS}"
_MATRAS = r"[\u093e-\u094c\u0962\u0963]"

_RE_IMATRA = re.compile(rf"{_I_SENTINEL}({_CLUSTER})")
_RE_REPH = re.compile(rf"({_CLUSTER}(?:\u094d|{_MATRAS}*)){_REPHA}")
_RE_REPH_M = re.compile(rf"({_CLUSTER}(?:\u094d|{_MATRAS}*)){_REPHA_ANUSVARA}")
_DEV_DIGITS = str.maketrans("0123456789", "०१२३४५६७८९")

# Multi-character vowel / ligature sequences replaced BEFORE single characters.
_MULTI_SEQ: tuple[tuple[str, str], ...] = (
  ("Aae", "ओ"),
  ("AaE", "औ"),
  ("Aa", "आ"),
  ("@e", "ऐ"),
  ("ae", "ो"),
  ("aE", "ौ"),
  ("¬¯", "कॢ"),
  ("..", "॥"),
)

# Single-character mapping common to Sanskrit 99 and Sanskrit 98 (Windows-1252 decoded).
SANSKRIT99_CHAR_MAP: Dict[str, str] = {
  # Vowels & vocalic signs
  "A": "अ",
  "#": "इ",
  "$": "ई",
  "%": "उ",
  "^": "ऊ",
  "\\": "ऋ",
  "@": "ए",
  "a": "ा",
  "i": _I_SENTINEL,
  "I": "ी",
  "u": "ु",
  "\u201a": "ु",  # 0x82 low u-matra (द्रु, गु, कु)
  "\u2026": "ु",  # 0x85 alt u-matra (कु, फु)
  "U": "ू",
  "\u00aa": "ू",  # 0xAA alt uu-matra (डू, कू)
  "\u0192": "ू",  # 0x83 alt uu-matra (दू, द्दू)
  "&": "ृ",
  "\u00af": "ृ",  # 0xAF alt r-matra (गृ)
  "e": "े",
  "E": "ै",
  "<": "ं",
  "\u2014": "ं",  # 0x97 alt anusvāra next to tall stems/matras
  ">": "ः",
  "!": "्",
  "=": "ऽ",
  "R": _REPHA,
  "\u00a1": _REPHA_ANUSVARA,  # 0xA1 repha + anusvāra (तीर्थं, सर्वं)
  "+": "्र",
  "(": "्य",
  "\u2030": "्",  # 0x89 subjoined halant under conjuncts (बुद्ध्वा = buÏ‰va)
  # Full & half consonants
  "k": "क",
  "K": "क्",
  "o": "ख",
  "O": "ख्",
  "g": "ग",
  "G": "ग्",
  '"': "घ",
  "\u00b8": "घ्",  # 0xB8 half gha (श्लाघ्यानि)
  "'": "ङ",
  "c": "च",
  "C": "च्",
  "D": "छ",
  "j": "ज",
  "J": "ज्",
  "H": "झ",
  "q": "ट",
  "Q": "ठ",
  "f": "ड",
  "F": "ढ",
  "[": "ण",
  "{": "ण्",
  "t": "त",
  "T": "त्",
  "w": "थ",
  "W": "थ्",
  "d": "द",
  "x": "ध",
  "X": "ध्",
  "n": "न",
  "N": "न्",
  "p": "प",
  "P": "प्",
  ")": "फ",
  "b": "ब",
  "B": "ब्",
  "\u00c9": "भ",  # 0xC9 bha in Sanskrit99 (also accepted in Sanskrit98)
  "_": "भ्",
  "m": "म",
  "M": "म्",
  "y": "य",
  "Y": "य्",
  "r": "र",
  "l": "ल",
  "L": "ल्",
  "\u00a6": "ळ",  # 0xA6 la/lla (वकुळ, केळि, दळ)
  "v": "व",
  "V": "व्",
  "z": "श",
  "Z": "श्",
  ";": "ष",
  ":": "ष्",
  "s": "स",
  "S": "स्",
  "h": "ह",
  "]": "क्ष",
  "\u00fa": "क्ष्",  # 0xFA half ksha
  "}": "ज्ञ",
  # Conjunct ligatures
  "\u00a2": "ग्र",  # 0xA2
  "\u00ab": "ृ",    # 0xAB alt r-matra under क (कृत = k«t, कृष्ण = k«:[)
  "\u00ac": "क्ल",  # 0xAC (¬¯ -> कॢ handled in _MULTI_SEQ)
  "\u00ae": "क्त्",  # 0xAE (त्यक्त्वा)
  "\u00b1": "क्त्र",  # 0xB1 (परिपक्त्रिम, वक्त्रं)
  "\u00b2": "क्न",  # 0xB2 (शक्नोषि)
  "\u00b3": "क्र",  # 0xB3 (विक्रम, पराक्रम)
  "\u00b4": "क्त",  # 0xB4 (मुक्तानां, शक्ति)
  "\u2212": "क्त",  # U+2212 minus used in Sanskrit98 PDFs for क्त (भक्ति, प्रयुक्ता)
  "\u00b6": "ग्न",  # 0xB6 (अग्नीषोमीयं, स्थूलावलग्न)
  "\u00b9": "घ्न",  # 0xB9 (दयानिघ्नं, अधिकारघ्नाय)
  "\u00ba": "घ्र",  # 0xBA (नरव्याघ्रं, अङ्घ्रि)
  "\u00bb": "ङ्क",  # 0xBB (वेङ्कटेश, पङ्क)
  "\u00bc": "ङ्ग",  # 0xBC (रङ्ग, सङ्ग)
  "\u00bd": "च्च",  # 0xBD (उच्चाटन, तच्चेन्)
  "\u00be": "ज्ज",  # 0xBE (रसमज्जनं, तज्ज)
  "\u00bf": "ज्र",  # 0xBF (वज्र)
  "\u00c1": "ञ्",   # 0xC1 (पिञ्छ, लाञ्छन)
  "\u00c2": "ञ्च",  # 0xC2 (पञ्च, किञ्च)
  "\u00c3": "ञ्ज",  # 0xC3 (सञ्जीवयन्, अञ्जसा)
  "\u00c4": "त्त",  # 0xC4 (वृत्त, चित्त)
  "\u00c5": "त्त्",  # 0xC5 (सत्त्व, वृत्त्या)
  "\u00c6": "त्न",  # 0xC6 (रत्नैः)
  "\u00c7": "त्र",  # 0xC7 (त्रय, पत्र, तत्र)
  "\u00ca": "दु",   # 0xCA (तदुभय, दुरित, सुदुर्लभ)
  "\u00cb": "दू",   # 0xCB (दूरात्, दूर्वा)
  "\u00cc": "द्ग",  # 0xCC (यद्गुणान्, त्वद्गीत)
  "\u00ce": "द्द",  # 0xCE (अस्मद्देशिक, गौरवाद्दूर)
  "\u00cf": "द्ध",  # 0xCF (सिद्धान्त, शुद्ध)
  "\u00d1": "द्भ",  # 0xD1 (जलधिवद्भाति)
  "\u00d2": "द्म",  # 0xD2 (सद्मसु, पद्म)
  "\u00d3": "द्ब",  # 0xD3 (भगवद्बोधायन)
  "\u00d4": "द्र",  # 0xD4 (मुद्रा, समुद्र, यतीन्द्र)
  "\u00d6": "द्व",  # 0xD6 (द्विज, द्वन्द्व, यद्विन्यास)
  "\u00d7": "ध्न",  # 0xD7 (निबध्नन्ति)
  "\u00d8": "ध्र",  # 0xD8 (सैरिन्ध्रिकाः, रोद्ध्रे)
  "\u00d9": "न्त्र",  # 0xD9 (तन्त्र, मन्त्र)
  "\u00da": "न्न",  # 0xDA (अन्नादः, यन्नाम)
  "\u00dd": "प्त",  # 0xDD (सप्ततिः, तृप्ताः)
  "\u00e0": "प्र",  # 0xE0 (प्रपद्ये, प्रताप)
  "\u00e4": "ब्र",  # 0xE4 (ब्रह्म, परब्रह्मणे)
  "\u00e6": "भ्र",  # 0xE6 (भ्रम, उद्भ्रू)
  "\u00e7": "म्न",  # 0xE7 (धाम्नो, निम्न)
  "\u00e8": "म्र",  # 0xE8 (आम्रा)
  "\u00e9": "रु",   # 0xE9 (गुरु, करुणा)
  "\u00ea": "रू",   # 0xEA (स्वरूप, अरूपं)
  "\u00ec": "व्र",  # 0xEC (व्रज)
  "\u00ed": "श्च",  # 0xED (निश्चित, सान्दीपनेश्चिर)
  "\u00ef": "श्र",  # 0xEF (श्री, श्रुति)
  "\u00f0": "श्ल",  # 0xF0 (श्लक्ष्ण, श्लथन)
  "\u00f1": "श्व",  # 0xF1 (शाश्वत, विश्व, ईश्वर)
  "\u00f2": "ष्ट",  # 0xF2 (दृष्टि, विचेष्टितं)
  "\u00f3": "ष्ठ",  # 0xF3 (तिष्ठति, गोष्ठ्यां)
  "\u00f4": "स्त्र",  # 0xF4 (शास्त्र, त्रिवेदी)
  "\u00f5": "स्न",  # 0xF5 (परिस्नेह)
  "\u00f6": "स्र",  # 0xF6 (स्रोतस्, विस्रम्भण)
  "\u00f7": "हु",   # 0xF7 (बहुळं, मुहुः)
  "\u00f8": "हू",   # 0xF8 (बहूनां)
  "\u00f9": "हृ",   # 0xF9 (हृदयं, परिहृतः)
  "\u00fb": "ह्न",  # 0xFB (चिह्न)
  "\u00fc": "ह्म",  # 0xFC (ब्रह्म)
  "\u00fd": "ह्य",  # 0xFD (परिगृह्य, अविषह्य)
  "\u00fe": "ह्व",  # 0xFE (जिह्वा)
  "\u0152": "ङ्ख",  # 0x8C (विशृङ्खल)
  "\u0178": "ह्ण",  # 0x9F (उद्गृह्णतीम्)
  "\u2018": "ल्ल",  # 0x91 (करपल्लवं, उल्लासित)
  "\u201c": "ङ्क्त",  # 0x93 (गुरुपङ्क्ति, पदपङ्क्ति)
  "\u201d": "ट्ट",  # 0x94 (विघट्टनया)
  "\u2020": "दृ",   # 0x86 (दृष्टि, दृढ, एतादृश)
  "\u2122": "द्व्य",  # 0x99 (विश्वमेतद्व्यवस्थितम्)
  "*": "द्य",       # 0x2A (विद्या, आद्य, प्रपद्ये)
  # Punctuation
  ",": "।",
  ".": "॥",
  "\u00a3": ".",    # 0xA3 abbreviation/section dot (छा ८.१.५)
}


def decode_sanskrit99(
  text: str,
  *,
  is_sanskrit98: bool = False,
  devanagari_digits: bool = True,
) -> str:
  """Decode Omkarananda ``Sanskrit 99`` / ``Sanskrit 98`` text to Unicode Devanāgarī.

  Args:
    text: Legacy-encoded string extracted from a ``Sanskrit99`` or ``Sanskrit98`` font.
    is_sanskrit98: Set ``True`` for ``Sanskrit98`` (where ASCII ``-`` encodes ``भ``;
      in ``Sanskrit99`` ASCII ``-`` is a literal hyphen and ``É`` encodes ``भ``).
    devanagari_digits: Convert ASCII ``0-9`` to Devanāgarī ``०-९`` (default ``True``).
  """
  if not text:
    return text

  s = text
  # Multi-character sequences first (vowel composites, कॢ, double-period danda)
  for src, dst in _MULTI_SEQ:
    if src in s:
      s = s.replace(src, dst)

  # Single-character lookup
  out = []
  for ch in s:
    if ch == "-" and is_sanskrit98:
      out.append("भ")
    elif ch in SANSKRIT99_CHAR_MAP:
      out.append(SANSKRIT99_CHAR_MAP[ch])
    else:
      out.append(ch)
  s = "".join(out)

  # Reorder pre-base short-i (ि) right past its consonant cluster
  if _I_SENTINEL in s:
    s = _RE_IMATRA.sub(r"\1" + "\u093f", s)
    s = s.replace(_I_SENTINEL, "\u093f")

  # Reorder post-cluster repha (र्) and repha+anusvāra (र्...ं) left before cluster
  if _REPHA in s:
    s = _RE_REPH.sub(r"र्\1", s)
    s = s.replace(_REPHA, "र्")
  if _REPHA_ANUSVARA in s:
    s = _RE_REPH_M.sub(r"र्\1ं", s)
    s = s.replace(_REPHA_ANUSVARA, "र्ं")

  # Normalize accidental duplicate virāma
  s = s.replace("््", "्")

  if devanagari_digits:
    s = s.translate(_DEV_DIGITS)

  return s


class Sanskrit99Converter(Converter):
  """Pure-Python converter for Omkarananda ``Sanskrit 99`` encoded text."""

  def __init__(self, *, is_sanskrit98: bool = False, devanagari_digits: bool = True):
    self.is_sanskrit98 = is_sanskrit98
    self.devanagari_digits = devanagari_digits

  def convert(self, text: str) -> str:
    return decode_sanskrit99(
      text,
      is_sanskrit98=self.is_sanskrit98,
      devanagari_digits=self.devanagari_digits,
    )


class Sanskrit98Converter(Sanskrit99Converter):
  """Pure-Python converter for Omkarananda ``Sanskrit 98`` encoded text (``-`` -> ``भ``)."""

  def __init__(self, *, devanagari_digits: bool = True):
    super().__init__(is_sanskrit98=True, devanagari_digits=devanagari_digits)


__all__ = [
  "SANSKRIT98_FONT_FAMILIES",
  "SANSKRIT99_CHAR_MAP",
  "SANSKRIT99_FONT_FAMILIES",
  "Sanskrit98Converter",
  "Sanskrit99Converter",
  "decode_sanskrit99",
]
