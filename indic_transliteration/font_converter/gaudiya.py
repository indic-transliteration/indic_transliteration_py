"""Gaudiya / Balaram legacy IAST text cleanup helper.

Shares Balaram character and word-fix tables from
``indic_transliteration/font_converter/data/iast_legacy.toml``.
"""

from __future__ import annotations

import re
import unicodedata

from indic_transliteration.font_converter.iast_legacy import (
  BALARAM_CHAR_MAP,
  GAUDIYA_WORD_FIXES,
)

# Preserve historical Gaudiya char map (ñ/Ñ handled by regex_fixes below).
CHAR_MAP = str.maketrans(
  {k: v for k, v in BALARAM_CHAR_MAP.items() if k not in ("ñ", "Ñ", "ÿ")}
)
WORD_FIXES = GAUDIYA_WORD_FIXES

_REGEX_FIXES = (
  (re.compile(r"kṛṣñ"), "kṛṣṇ"),
  (re.compile(r"viṣñ"), "viṣṇ"),
  (re.compile(r"vaiṣñ"), "vaiṣṇ"),
  (re.compile(r"bhūñaṇa"), "bhūṣaṇa"),
  (re.compile(r"ñ(?=[ṭyṇmv])"), "ṣ"),
)


def to_iast(text: str) -> str:
  # OCR cruft
  text = text.replace("́", "").replace("\\-", "-").replace("\\[", "[").replace("\\]", "]")

  # character-level conversion
  text = text.translate(CHAR_MAP)

  # word-level fixes
  for old, new in WORD_FIXES.items():
    if old in text:
      text = text.replace(old, new)

  # Sanskrit clusters often mangled after the basic conversion
  for pat, repl in _REGEX_FIXES:
    text = pat.sub(repl, text)

  # normalize Unicode + whitespace
  text = unicodedata.normalize("NFC", text)
  text = re.sub(r"[ \t]+", " ", text)
  text = re.sub(r"\n{3,}", "\n\n", text)
  return text
