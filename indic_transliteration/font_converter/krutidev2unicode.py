"""KrutiDev legacy Devanāgarī to Unicode converter.

Data tables live in ``indic_transliteration/font_converter/data/krutidev.toml``.
"""

from __future__ import annotations

import argparse
import re
import sys
from typing import List, Tuple

from indic_transliteration.font_converter import Converter
from indic_transliteration.font_converter._common import (
  apply_ordered_replacements,
  load_font_data,
  load_pairs,
)

__author__ = ["Nehal J Wani, Raveesh Motlani"]
__copyright__ = "Copyright 2015, Language Techonology Research Center, IIIT Hyderabad"
__maintainer__ = "Nehal J Wani"
__email__ = "nehaljw.kkd1@gmail.com"

_DATA = load_font_data("krutidev")

KRUTIDEV_FONT_FAMILIES: Tuple[str, ...] = tuple(_DATA["font_families"])
k2u: List[Tuple[str, str]] = list(load_pairs(_DATA, "k2u"))
unicode_vowel_signs: List[str] = list(_DATA["unicode_vowel_signs"])
unicode_unattached_vowel_signs: List[str] = list(_DATA["unicode_unattached_vowel_signs"])
unicode_consonants: List[str] = list(_DATA["unicode_consonants"])
krutidev_consonants: List[str] = list(_DATA["krutidev_consonants"])
krutidev_unattached_vowel_signs: List[str] = list(_DATA["krutidev_unattached_vowel_signs"])
_KRUTIDEV_FOLLOWERS = frozenset(krutidev_consonants + krutidev_unattached_vowel_signs)


def getUnicode(unk_txt):
  if isinstance(unk_txt, str):
    return unk_txt
  try:
    return unk_txt.decode("utf-8")
  except UnicodeDecodeError:
    return unk_txt.decode("unicode_escape")


def kru2uni(kru_text):
  """Convert KrutiDev text to Unicode Devanāgarī text."""
  kru_text = getUnicode(kru_text)

  # space + ्र -> ्र
  kru_text = kru_text.replace(" \xaa", "\xaa").replace(" ~j", "~j").replace(" z", "z")

  # – and — if not surrounded by krutidev consonants/matrās, change them to -
  misplaced = re.compile("[\u2014\u2013]")
  for m in misplaced.finditer(kru_text):
    index = m.start()
    if index < len(kru_text) - 1 and kru_text[index + 1] not in _KRUTIDEV_FOLLOWERS:
      kru_text = kru_text[:index] + "&" + kru_text[index + 1:]

  kru_text = apply_ordered_replacements(kru_text, k2u)

  kru_text = kru_text.replace("\xb1", "Z\u0902")  # ± -> Zं
  kru_text = kru_text.replace("\xc6", "\u0930\u094df")  # Æ -> र्f

  # f + ? -> ? + ि
  misplaced = re.search("f(.?)", kru_text)
  while misplaced:
    ch = misplaced.group(1)
    kru_text = kru_text.replace("f" + ch, ch + "\u093f")
    misplaced = re.search("f(.?)", kru_text)

  kru_text = kru_text.replace("\xc7", "fa").replace("\xaf", "fa")  # Ç/¯ -> fa
  kru_text = kru_text.replace("\xc9", "\u0930\u094dfa")  # É -> र्fa

  # fa? -> ? + िं
  misplaced = re.search("fa(.?)", kru_text)
  while misplaced:
    ch = misplaced.group(1)
    kru_text = kru_text.replace("fa" + ch, ch + "\u093f\u0902")
    misplaced = re.search("fa(.?)", kru_text)

  kru_text = kru_text.replace("\xca", "\u0940Z")  # Ê -> ीZ

  # ि् + ? -> ् + ? + ि
  misplaced = re.search("\u093f\u094d(.?)", kru_text)
  while misplaced:
    ch = misplaced.group(1)
    kru_text = kru_text.replace("\u093f\u094d" + ch, "\u094d" + ch + "\u093f")
    misplaced = re.search("\u093f\u094d(.?)", kru_text)

  kru_text = kru_text.replace("\u094dZ", "Z")  # ् + Z -> Z

  # र + ् should be placed at the right place, before matrās
  misplaced = re.search("(.?)Z", kru_text)
  while misplaced:
    ch = misplaced.group(1)
    index_r_halant = kru_text.index(ch + "Z")
    while index_r_halant > 0 and kru_text[index_r_halant] in unicode_vowel_signs:
      index_r_halant -= 1
      ch = kru_text[index_r_halant] + ch
    kru_text = kru_text.replace(ch + "Z", "\u0930\u094d" + ch)
    misplaced = re.search("(.?)Z", kru_text)

  # ' ', ',' and ् are illegal characters just before a matrā
  for matra in unicode_unattached_vowel_signs:
    kru_text = kru_text.replace(" " + matra, matra)
    kru_text = kru_text.replace("," + matra, matra + ",")
    kru_text = kru_text.replace("\u094d" + matra, matra)

  kru_text = kru_text.replace("\u094d\u094d\u0930", "\u094d\u0930")
  kru_text = kru_text.replace("\u094d\u0930\u094d", "\u0930\u094d")
  kru_text = kru_text.replace("\u094d\u094d", "\u094d")
  kru_text = kru_text.replace("\u094d ", " ")
  return kru_text


class KrutiDevConverter(Converter):
  """Converter class wrapping :func:`kru2uni` for KrutiDev -> Unicode Devanāgarī."""

  def convert(self, text):
    res = kru2uni(text)
    return res.decode("utf-8") if isinstance(res, bytes) else res


if __name__ == "__main__":
  parser = argparse.ArgumentParser(description="Krutidev2Unicode Font Convertor")
  parser.add_argument("-i", "--input", type=argparse.FileType("r"), dest="input_file", help="Input File", default=sys.stdin)
  parser.add_argument("-o", "--output", type=argparse.FileType("w"), dest="output_file", help="Output File", default=sys.stdout)
  args = parser.parse_args()

  for line in args.input_file:
    args.output_file.write(kru2uni(line))
