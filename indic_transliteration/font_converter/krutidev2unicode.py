"""Thin Python wrapper over `indic_transliteration._core` (`font_converter::krutidev`)."""

from __future__ import annotations

from indic_transliteration import _core
from indic_transliteration.font_converter import Converter
from indic_transliteration.font_converter._common import _CONSTS

KRUTIDEV_FONT_FAMILIES = _CONSTS["KRUTIDEV_FONT_FAMILIES"]


def kru2uni(kru_text):
  if isinstance(kru_text, bytes):
    try:
      kru_text = kru_text.decode("utf-8")
    except UnicodeDecodeError:
      kru_text = kru_text.decode("unicode_escape")
  return _core.fc_kru2uni(kru_text)


class KrutiDevConverter(Converter):
  def convert(self, text):
    return kru2uni(text)
