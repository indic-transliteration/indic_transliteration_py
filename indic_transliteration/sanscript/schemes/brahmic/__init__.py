# Brahmi schemes — Python shell over indic_transliteration._core (Rust).
import logging
import sys

import regex

from indic_transliteration import _core
from indic_transliteration.sanscript import Scheme
from indic_transliteration.sanscript.schemes import dev_vowel_to_mark_map


class BrahmicScheme(Scheme):
  ACCENTS = "[\u1CD0-\u1CE8\u1CF9\u1CFA\uA8E0-\uA8F1\u0951-\u0954\u0957]"
  YOGAVAAHAS = r"[\u0900-\u0903\uA8F2-\uA8F7ᳩ-ᳶ]"

  def __init__(self, data=None, name=None, _builtin=False, **kwargs):
    super(BrahmicScheme, self).__init__(data=data, name=name, is_roman=False, _builtin=_builtin)
    if "vowel_marks" in self:
      self.vowel_to_mark_map = {}
      self.mark_to_vowel_map = {}
      for (vowel, vowel_mark) in dev_vowel_to_mark_map.items():
        if vowel in self["vowels"] and vowel_mark in self["vowel_marks"]:
          self.vowel_to_mark_map[self["vowels"][vowel]] = self["vowel_marks"][vowel_mark]
          self.mark_to_vowel_map[self["vowel_marks"][vowel_mark]] = self["vowels"][vowel]
      self.long_vowel_marks = [self.vowel_to_mark_map[x] for x in self.long_vowels if x in self.vowel_to_mark_map]

  def do_vyanjana_svara_join(self, vyanjanaanta, svaraadi):
    return _core.brahmic_do_vyanjana_svara_join(self.name, vyanjanaanta, svaraadi)

  def split_vyanjanas_and_svaras(self, text, skip_pattern=r"\+\+\+\(.+?\)\+\+\+"):
    return _core.brahmic_split_vyanjanas_and_svaras(self.name, text, skip_pattern)

  def get_adjacent_syllable_index(self, start_index, letters, direction, pauses_pattern):
    pat = pauses_pattern.pattern if hasattr(pauses_pattern, "pattern") else pauses_pattern
    return _core.brahmic_get_adjacent_syllable_index(self.name, start_index, letters, direction, pat)

  def get_consonant_letters(self, text):
    return _core.brahmic_get_consonant_letters(self.name, text)

  def join_post_viraama(self, text):
    return _core.brahmic_join_post_viraama(self.name, text)

  def sandhi_sanskrit(self, str1, str2):
    try:
      import sandhi
      S = sandhi.Sandhi()
      result = S.sandhi(str1, str2, input_scheme=self.name)
      return result[0] if result else [""]
    except ImportError:
      logging.warning("sandhi package is not installed.")
      return [str1 + str2]
    except Exception:
      logging.warning(f"Failed on {str1} + {str2}")
      return [str1 + str2]

  def join_strings(self, strings, do_sandhi=False):
    if not do_sandhi:
      return _core.brahmic_join_strings(self.name, strings)
    out_text = ""
    for letter in strings:
      if letter[0] in self["vowels"].values() and out_text.endswith(self["virama"]["्"]):
        out_text = out_text[:-1] + self.vowel_to_mark_map.get(letter[0], "")
        if len(letter) > 1:
          out_text += letter[1:]
      elif out_text:
        out_text = self.sandhi_sanskrit(out_text, letter)[0]
      else:
        out_text += letter
    return out_text

  def get_numerals(self):
    return _core.brahmic_get_numerals(self.name)

  def apply_roman_numerals(self, in_string):
    return _core.brahmic_apply_roman_numerals(self.name, in_string)

  def remove_svaras(self, in_string):
    return _core.brahmic_remove_svaras(self.name, in_string)

  def remove_punctuation(self, in_string):
    return _core.brahmic_remove_punctuation(self.name, in_string)

  def remove_numerals(self, in_string):
    return _core.brahmic_remove_numerals(self.name, in_string)

  def dot_for_numeric_ids(self, in_string):
    return _core.brahmic_dot_for_numeric_ids(self.name, in_string)

  def get_letters(self):
    return _core.brahmic_get_letters(self.name)


class DevanagariScheme(BrahmicScheme):
  PATTERN_BASE_BLOCK = r"\u0900-ॿ"
  PATTERN_CONSONANT_MODIFIER = "़्"
  PATTERN_YOGAVAAHA = r"ऀ-ःᳩ-ᳶ"
  PATTERN_GURU_YOGAVAAHA = r"ंःᳩ-ᳶ"
  PATTERN_ACCENT = r"॑-॔\uA8E0-꣼\u1CD0-\u1CFF"
  PATTERN_DEPENDENT_VOWEL = r"\u093A-\u093B\u093E-\u094C \u094E-\u094F\u0955-\u0957\u0962-\u0963\uA8FF"
  PATTERN_MATRA = r"ऺऻा-ॏॢॣ"
  PATTERN_GURU_DEPENDENT_VOWEL = r"ऻ ा ी ू ॄ ॗॣ ॎ े ै ो ौ ॕ".replace(" ", "")
  PATTERN_GURU_INDEPENDENT_VOWEL = "आईऊॠॡएऐओऔऍऑॴॵॷꣾ"
  PATTERN_VYANJANA = "क-हक़-य़ॸ-ॿ"
  PATTERN_VYANJANA_WITHOUT_VOWEL = f"[{PATTERN_VYANJANA}]़?्"
  PATTERN_INDEPENDENT_VOWEL = "ऄ-औॠॡॲ-ॷꣾ"
  PATTERN_OM = "ॐꣽ"
  PATTERN_NON_MATRA = r"\u0900-हॐ-ॡॲ-ॿ़"
  PATTERN_YOGAVAHA = "\u0900-\u0903\uA8F2-\uA8F7ᳩ-ᳶ"
  PATTERN_MATRA_YOGAVAHA = r"ऺऻा-ॏॢॣ\u0900-\u0903\uA8F2-\uA8F7ᳩ-ᳶ"
  PATTERN_DIGITS = "०-९"
  PATTERN_NON_DIGITS = r"\u0900-॥॰-ॿ"
  PATTERN_NON_DIGITS_NON_DANDA = r"\u0900-ॣ॰-ॿ"
  PATTERN_DANDAS = "।॥"
  PATTERN_ALL_PUNCTUATIONS = r"\-,।॥\"'`\(\)\[\]{{}}"
  PATTERN_SEP_PUNCTUATIONS = r"\s,।॥\"'`\(\)\[\]{{}}"
  PATTERN_MANIPRAVALA_MID_K_L = f"(?<=[^\\s्])क(?=[{PATTERN_MATRA}]?ळ)"

  @classmethod
  def fix_lazy_visarga(cls, data_in):
    return _core.dev_fix_lazy_visarga(data_in)

  def fix_lazy_anusvaara(self, data_in, omit_sam=False, omit_yrl=False, ignore_padaanta=True):
    return _core.fix_lazy_anusvaara(DEVANAGARI, data_in, omit_sam, omit_yrl, ignore_padaanta)

  def force_lazy_anusvaara(self, data_in):
    return _core.force_lazy_anusvaara(DEVANAGARI, data_in)

  def fix_numbered_vargiiya_vyanjanas(self, data_in):
    return _core.dev_fix_numbered_vargiiya_vyanjanas(data_in)

  def delete_schwa(self, text):
    """Apply Hindi schwa deletion (Ohala 1983): add virama where inherent 'a' is silent.

    This is morphology-blind and must not be applied to Sanskrit text.
    """
    return _core.dev_delete_schwa(text)

  def redo_upapada_sandhis(self, text, level="svara"):
    import tqdm
    padas = regex.split(rf"([^{self.PATTERN_BASE_BLOCK}\-]+)", text)
    padas_out = []
    for pada in tqdm.tqdm(padas):
      if "-" not in pada or not regex.match(rf"[{self.PATTERN_BASE_BLOCK}\-]+", pada):
        padas_out.append(pada)
        continue
      upapadas = regex.split(r"(-+)", pada)
      upapadas_out = []
      for index, upapada in enumerate(upapadas):
        if index == 0 or regex.fullmatch(r"(-+)", upapada):
          upapadas_out.append(upapada)
          continue
        if regex.match(r"(-+)", upapadas_out[-1]):
          if len(upapadas_out) > 1:
            prev_index = -2
            prev_upapada = upapadas_out[prev_index]
          else:
            upapadas_out.append(upapada)
            continue
        else:
          logging.warning(f"Data error {pada}")
          sys.exit(1)
        if upapada in [""]:
          continue
        if prev_upapada in [""]:
          upapadas_out.append(upapada)
          continue
        if not (regex.match(f"[{self.PATTERN_NON_DIGITS_NON_DANDA}]", prev_upapada[-1]) and regex.match(f"[{self.PATTERN_NON_DIGITS_NON_DANDA}]", upapada[0])):
          upapadas_out.append(upapada)
          continue
        if level == "svara" and not (regex.match(f"[{self.PATTERN_INDEPENDENT_VOWEL}]", upapada[0]) and prev_upapada[-1] != "्" and prev_upapada not in ["मन"]):
          upapadas_out.append(upapada)
          continue
        sandhi = self.sandhi_sanskrit(prev_upapada, upapada)
        joined_upapada = sandhi[0]
        if upapada in joined_upapada and prev_upapada in joined_upapada:
          upapadas_out.append(upapada)
        else:
          upapadas_out = upapadas_out[0:prev_index]
          upapadas_out.append(joined_upapada)
      padas_out.append("".join(upapadas_out))
    return "".join(padas_out)


class TamilScheme(BrahmicScheme):
  @classmethod
  def transliterate_subscripted(cls, text, _to):
    return _core.tamil_transliterate_subscripted(text, _to)

  @classmethod
  def transliterate_supercripted(cls, text, _to):
    return _core.tamil_transliterate_superscripted(text, _to)


DEVANAGARI = 'devanagari'
GUJARATI = 'gujarati'
GURMUKHI = 'gurmukhi'
GUNJALA_GONDI = 'gondi_gunjala'
BENGALI = 'bengali'
ORIYA = 'oriya'
KANNADA = 'kannada'
MALAYALAM = 'malayalam'
TAMIL = 'tamil'
TAMIL_SUP = 'tamil_superscripted'
TAMIL_SUB = 'tamil_subscripted'
GRANTHA = 'grantha'
TELUGU = 'telugu'

SCHEMES = {}
for name, is_roman, data in _core.all_scheme_data():
  if is_roman:
    continue
  cls = BrahmicScheme
  if name.startswith("devanagari"):
    cls = DevanagariScheme
  elif name.startswith("tamil"):
    cls = TamilScheme
  SCHEMES[name] = cls(data=data, name=name, _builtin=True)
