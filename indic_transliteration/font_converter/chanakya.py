"""Pure-Python converter for Summit Indica ``Chanakya`` / ``Natraj`` (MacRoman) Devanāgarī fonts.

Covers ``Chanakya``, ``ChanakyaBold``, ``ChanakyaThin``, ``NatrajMedium``,
``NatrajBold``, and compatible MacRoman-encoded Summit Indica Devanāgarī PDF fonts
(distinct from ``Walkman-Chanakya`` and Unicode ``ChanakyaBBTUni``).
"""

from __future__ import annotations

import re
from typing import Dict

from indic_transliteration.font_converter import Converter

# Substrings matching Summit Indica Chanakya / Natraj PDF font names (case-insensitive).
# Callers should exclude "walkman" and "bbtuni" (which use separate encodings).
CHANAKYA_FONT_FAMILIES = ("chanakya", "natraj")

_I_SENTINEL = "\ue060"          # pre-base short-i (Á)
_I_REPHA_SENTINEL = "\ue061"    # pre-base short-i + repha (Ì)
_REPHA = "\ue062"               # post-cluster repha (¸)
_REPHA_ANUSVARA = "\ue063"      # post-cluster repha + anusvāra (Z)

_CONS = r"[\u0915-\u0939\u0958-\u095f]"
_CLUSTER = rf"(?:{_CONS}\u094d)*{_CONS}"
_MATRAS = r"[\u093e-\u094c\u0962\u0963]"

_RE_IMATRA = re.compile(rf"{_I_SENTINEL}({_CLUSTER})")
_RE_IMATRA_REPH = re.compile(rf"{_I_REPHA_SENTINEL}({_CLUSTER})")
_RE_REPH = re.compile(rf"({_CLUSTER}(?:\u094d|{_MATRAS}*)){_REPHA}")
_RE_REPH_M = re.compile(rf"({_CLUSTER}(?:\u094d|{_MATRAS}*)){_REPHA_ANUSVARA}")
_RE_NUKTA_SWAP = re.compile(r"([\u093e-\u094d])\u093c")
_RE_MARK_BEFORE_MATRA = re.compile(r"([\u0901\u0902])([\u093e-\u094c\u0962\u0963])")
_RE_MATRA_BEFORE_RAKAR = re.compile(r"([\u093e-\u094c])(\u094d\u0930)")
_DEV_DIGITS = str.maketrans("0123456789", "०१२३४५६७८९")

# Single-character mapping for Summit Indica Chanakya / Natraj (MacRoman decoded).
# Zero-width kerning shims ('U', 'Ô') and right-hook tail ('§') are stripped before/during mapping.
CHANAKYA_CHAR_MAP: Dict[str, str] = {
  # Strip kerning shims & right-hook tail
  "U": "",
  "\u00d4": "",  # Ô kerning shim
  "\u00a7": "",  # § right hook of क/फ/क्त/ऋ/ऊ/रु/रू (matras can sit before §)
  # Punctuation & symbols
  "H": "॥",
  "\u2013": "।",     # – danda
  "\u2014": "ः",     # — visarga
  "\u00f3": "—",     # ó em-dash
  "\u02d9": "ॐ",     # ˙ om
  "\u02d8": "ऽ",     # ˘ avagraha
  # Vowels & vowel signs
  "\u2022": "अ",     # • a
  "\u00df": "इ",     # ß i (ß¸ -> ई handled via repha on इ)
  "\u00a9": "उ",     # © u
  "\u2122": "ऊ",     # ™ (™§ -> ऊ)
  "\u00b4": "ऋ",     # ´ (´§ -> ऋ)
  "\u221e": "ए",     # ∞ e
  "\u00ca": "ा",     # Ê aa-matra (also completes half-consonants)
  "\u00c1": _I_SENTINEL,        # Á pre-base short-i
  "\u00cc": _I_REPHA_SENTINEL,  # Ì pre-base short-i + repha
  "\u00cb": "ी",     # Ë ii-matra
  "\u00c8": "ु",     # È u-matra
  "\u2030": "ु",     # ‰ low u-matra (e.g. सङ्कुलां)
  "\u00cd": "ू",     # Í uu-matra
  "\u00ce": "ृ",     # Î r-matra
  "\uf8ff": "े",     # Apple PUA 0xF8FF (MacRoman 0xF0) e-matra
  "\u00d2": "ै",     # Ò ai-matra
  "\u00d9": "ो",     # Ù o-matra
  "\u0131": "ौ",     # ı au-matra
  "\u00a2": "ं",     # ¢ anusvara
  "\u00a5": "ं",     # ¥ anusvara (on top-matras e.g. में, हैं)
  "\u00f6": "ं",     # ö anusvara variant (e.g. वेदांश्च, तं)
  "\u00b0": "ँ",     # ° candrabindu
  "\u02dc": "्",     # ˜ halant / virama
  "\u00b8": _REPHA,             # ¸ repha
  "Z": _REPHA_ANUSVARA,         # Z repha + anusvara
  "\u02dd": "्र",    # ˝ r-kar (subjoined ra)
  "A": "्न",         # subjoined na (आप्नोति, अग्निरूप)
  "K": "्य",         # subjoined ya (निपीड्य, सामग्र्य)
  "\u220f": "़",     # ∏ nukta (e.g. ड़ = ड + ़)
  # Full & half consonants
  "\u2211": "क",     # ∑ (∑§ -> क)
  "\u00c4": "क्",    # Ä
  "\u03c0": "ख",     # π
  "\u00c5": "ख्",    # Å
  "\u00aa": "ग",     # ª
  "\u00c7": "ग्",    # Ç
  "\u00c9": "घ्",    # É (ÉÊ -> घ)
  "\u00e6": "ङ",     # æ
  "\u00f8": "च",     # ø
  "\u00eb": "च्",    # ë
  "\u00bf": "छ",     # ¿
  "\u00a1": "ज",     # ¡
  "\u00d6": "ज्",    # Ö
  "\u00a4": "झ्",    # ¤ (¤Ê -> झ)
  "\u00dc": "ञ्",    # Ü (ÜÊ -> ञ)
  "\u2248": "ट",     # ≈
  "\u2206": "ठ",     # ∆
  "\u00ab": "ड",     # «
  "\u2026": "ढ",     # …
  "\u00e1": "ण्",    # á (áÊ -> ण)
  "\u00c3": "त",     # Ã
  "\u00e0": "त्",    # à
  "\u00d5": "थ",     # Õ
  "\u00e2": "थ्",    # â (âÊ -> थ)
  "\u0152": "द",     # Œ
  "\u0153": "ध",     # œ
  "\u00e4": "ध्",    # ä (äÊ -> ध)
  "\u0178": "न",     # Ÿ
  "\u00e3": "न्",    # ã
  "\u00ac": "प",     # ¬
  "\u00e5": "प्",    # å
  "\u00bb": "फ",     # » (»§ -> फ)
  "\u2019": "ब",     # ’
  "\u00e9": "ब्",    # é
  "\u00f7": "भ",     # ÷
  "\u00e8": "भ्",    # è (èÊ -> भ)
  "\u25ca": "म",     # ◊
  "\u00ea": "म्",    # ê
  "\u00ff": "य",     # ÿ
  "\u0192": "य्",    # ƒ (मय्यर्पित)
  "\u2044": "र",     # ⁄
  "\u2039": "ल",     # ‹
  "\u00c0": "ल्",    # À
  "\u203a": "ळ",     # ›
  "\ufb02": "व",     # ﬂ
  "\u221a": "व्",    # √
  "\u2021": "श्",    # ‡ (‡Ê -> श)
  "\u00b7": "ष",     # ·
  "c": "ष्",         # c (cÊ -> ष)
  "\u201a": "स",     # ‚
  "S": "स्",
  "\u201e": "ह",     # „
  # Conjuncts & ligatures
  "L": "रु",         # L§ -> रु
  "M": "रू",         # M§ -> रू
  "N": "हृ",
  "Q": "क्त",        # Q§ -> क्त
  "V": "ङ्क",
  "W": "ङ्ख",
  "X": "ङ्ग",
  "@": "ञ्च",
  "T": "ञ्ज",
  "_": "ट्ठ",
  "#": "प्त",
  "C": "ष्ट",
  "D": "ष्ठ",
  "E": "श्व",
  "F": "स्न",
  "d": "स्र",
  "g": "द्द",
  "h": "द्ध",
  "j": "द्भ",
  "k": "द्म",
  "l": "द्य",
  "m": "द्व",
  "\u00b5": "द्ब्र",  # µ (तस्माद्ब्रह्मणो)
  "p": "श्च",
  "q": "ह्न",
  "r": "ह्म्",       # rÊ -> ह्म
  "s": "ह्य",
  "u": "ह्व",
  "\u00ba": "द",     # º (da before ˝ r-kar, e.g. º˝ -> द्र)
  "\u00ec": "च्च्",  # ì (ìÊ -> च्च)
  "\u00ed": "ज्",    # í (alt half-ja before ¡, e.g. í¡ -> ज्ज)
  "\u00ee": "ज्ज्",  # î (îÊ -> ज्ज)
  "\u00d1": "ल्ल",   # Ñ
  "\u00db": "न्न्",  # Û (ÛÊ -> न्न)
  "\u00fb": "त्त्",  # û (ûÊ -> त्त, ûÿ -> त्त्य)
  "\u00fc": "श्र्",  # ü (üÊ -> श्र)
  "\u00f2": "त्र्",  # ò (òÊ -> त्र)
  "\u00f4": "ज्ञ्",  # ô (ôÊ -> ज्ञ)
  "\u02c7": "क्ष्",  # ˇ (ˇÊ -> क्ष)
}

_CHANAKYA_TRANS = str.maketrans(CHANAKYA_CHAR_MAP)


def decode_chanakya(text: str, *, devanagari_digits: bool = False) -> str:
  """Decode Summit Indica ``Chanakya`` / ``Natraj`` (MacRoman) text to Unicode Devanāgarī."""
  if not text:
    return text

  out = text.translate(_CHANAKYA_TRANS)

  # 1. Collapse half-consonant + aa-matra (् + ा -> "") BEFORE short-i reordering
  #    so ÁÉÊ (घि), Á‡Ê (शि), ÁÛÊ (न्नि) reorder cleanly over the completed consonant.
  out = out.replace("्ा", "")
  # Collapse duplicate viramas (e.g. प्राङ्मुखः with ˜UÔ˜) and double r-matra (पितॄणामेव).
  out = re.sub(r"्{2,}", "्", out)
  out = out.replace("ृृ", "ॄ")

  # 2. Reorder visual pre-base short-i (and combined i+repha) over the following cluster.
  out = _RE_IMATRA.sub(r"\1ि", out)
  out = _RE_IMATRA_REPH.sub(r"र्\1ि", out)

  # 3. Fix matra-before-rakar (पे्रम -> प्रेम) and mark-before-matra (ाें -> ों, हँू -> हूँ)
  #    BEFORE independent vowel & two-part matra composition.
  out = _RE_MATRA_BEFORE_RAKAR.sub(r"\2\1", out)
  out = _RE_MARK_BEFORE_MATRA.sub(r"\2\1", out)
  out = out.replace("अाे", "ओ").replace("अाै", "औ").replace("अा", "आ")
  out = out.replace("अो", "ओ").replace("अौ", "औ")
  out = out.replace("एे", "ऐ")
  out = out.replace("ाे", "ो").replace("ाै", "ौ")
  out = out.replace(f"इ{_REPHA}", "ई").replace(f"इ{_REPHA_ANUSVARA}", "ईं")

  # 4. Fix nukta ordering and reorder post-cluster repha.
  out = _RE_NUKTA_SWAP.sub(r"़\1", out)
  out = _RE_REPH.sub(r"र्\1", out)
  out = _RE_REPH_M.sub(r"र्\1ं", out)

  # Clean any stray sentinels.
  out = (
    out.replace(_I_SENTINEL, "ि")
    .replace(_I_REPHA_SENTINEL, "ि")
    .replace(_REPHA, "र्")
    .replace(_REPHA_ANUSVARA, "र्ं")
  )

  if devanagari_digits:
    out = out.translate(_DEV_DIGITS)
  return out


class ChanakyaConverter(Converter):
  """Pure-Python converter for Summit Indica ``Chanakya`` / ``Natraj`` (MacRoman) text."""

  def __init__(self, devanagari_digits: bool = False):
    self.devanagari_digits = devanagari_digits

  def convert(self, text: str) -> str:
    return decode_chanakya(text, devanagari_digits=self.devanagari_digits)
