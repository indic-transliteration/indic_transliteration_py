# -*- coding: utf-8 -*-
"""
    detect
    ~~~~~~

    Code for automatically detecting a transliteration scheme.
    Thin Python shell over `indic_transliteration._core` (Rust).

    :license: MIT and BSD
"""
from indic_transliteration import _core

SCHEMES = [
  ('bengali', 0x0980),
  ('devanagari', 0x0900),
  ('gujarati', 0x0a80),
  ('gurmukhi', 0x0a00),
  ('kannada', 0x0c80),
  ('malayalam', 0x0d00),
  ('oriya', 0x0b00),
  ('tamil', 0x0b80),
  ('telugu', 0x0c00),
  ('hk', None),
  ('iast', None),
  ('itrans', None),
  ('kolkata_v2', None),
  ('slp1', None),
  ('velthuis', None),
]

BRAHMIC_FIRST_CODE_POINT = 0x0900
BRAHMIC_LAST_CODE_POINT = 0x0d7f
BLOCKS = sorted([x for x in SCHEMES if x[-1]], key=lambda x: -x[1])

#: Enum for Sanskrit schemes.
Scheme = type('Enum', (), {name: name for name, _code in SCHEMES})


def detect(text):
  """Detect the input's transliteration scheme."""
  return _core.detect(text)


def likely_dravidian(script):
  return _core.likely_dravidian(script)


if __name__ == '__main__':
  script = detect("yagnopavitham-a-short-description-with-dharan-vidhi-and-yagyopavita-nasha-prayachhita")
  print(script)
