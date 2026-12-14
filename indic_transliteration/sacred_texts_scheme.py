"""Thin Python shell over `indic_transliteration._core` (Rust)."""

from indic_transliteration import _core


def decode_italicized_text(text):
    return _core.st_decode_italicized_text(text)


def decode_nonitalicized(text):
    return _core.st_decode_nonitalicized(text)
