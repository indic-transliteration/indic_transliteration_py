# -*- coding: utf-8 -*-
"""Thin Python shell over `indic_transliteration._core` (Rust)."""

from indic_transliteration import _core
from indic_transliteration import sanscript


def get_approx_deduplicating_key(text, encoding_scheme=sanscript.DEVANAGARI):
    return _core.get_approx_deduplicating_key(text, encoding_scheme)
