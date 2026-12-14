"""Shared constants and helpers backed by `indic_transliteration._core` (`font_converter`)."""

from __future__ import annotations

from indic_transliteration import _core

_CONSTS = _core.fc_constants()


def matches_font_family(font_name: str, families, *, exclude=()) -> bool:
  return _core.fc_matches_font_family(font_name, list(families), list(exclude))
