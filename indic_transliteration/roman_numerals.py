"""Thin Python shell over `indic_transliteration._core` (Rust)."""

from indic_transliteration import _core

MODE_STANDARD = 1
MODE_LOWERCASE = 2
MODE_ASCII = 3


class InvalidRomanNumeralError(ValueError):
  pass


def convert_to_numeral(decimal_integer: int, mode: int = MODE_ASCII) -> str:
  if not isinstance(decimal_integer, int) or isinstance(decimal_integer, bool):
    raise TypeError("decimal_integer must be of type int")
  if not isinstance(mode, int) or isinstance(mode, bool):
    raise ValueError("mode not recognized")
  return _core.rn_convert_to_numeral(decimal_integer, mode)


def use_shortenings(numeral_string):
  return _core.rn_use_shortenings(numeral_string)


def convert_to_integer(roman_numeral: str) -> int:
  if not isinstance(roman_numeral, str):
    raise TypeError("decimal_integer must be of type int")
  try:
    return _core.rn_convert_to_integer(roman_numeral)
  except ValueError as e:
    raise InvalidRomanNumeralError(str(e)) from e


def remove_shortenings(partial_numeral):
  return _core.rn_remove_shortenings(partial_numeral)


def roman_to_ascii(numeral_string):
  return _core.rn_roman_to_ascii(numeral_string)


def ascii_to_roman(numeral_string):
  return _core.rn_ascii_to_roman(numeral_string)
