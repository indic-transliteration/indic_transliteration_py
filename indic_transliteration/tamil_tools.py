"""Thin Python shell over `indic_transliteration._core` (Rust)."""

from indic_transliteration import _core


def soften(text, pattern):
  return _core.tt_soften(text, pattern)


def harden(text, pattern):
  return _core.tt_harden(text, pattern)


def set_tamil_soft_consonants(text):
  return _core.tt_set_tamil_soft_consonants(text)


def fix_naive_ta_transliterations(text):
  return _core.tt_fix_naive_ta_transliterations(text)
