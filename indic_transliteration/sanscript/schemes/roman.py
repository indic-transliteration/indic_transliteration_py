from indic_transliteration import _core
from indic_transliteration.sanscript import Scheme
from indic_transliteration.sanscript.schemes import dev_vowel_to_mark_map

HK = 'hk'
HK_DRAVIDIAN = 'hk_dravidian'
IAST = 'iast'
ISO = 'iso'
ISO_VEDIC = 'iso_vedic'
ITRANS = 'itrans'
ITRANS_DRAVIDIAN = 'itrans_dravidian'
TITUS = 'titus'
OPTITRANS = 'optitrans'
OPTITRANS_DRAVIDIAN = 'optitrans_dravidian'
KOLKATA_v2 = 'kolkata_v2'
SLP1 = 'slp1'
SLP1_ACCENTED = 'slp1_accented'
VELTHUIS = 'velthuis'
WX = 'wx'

CAPITALIZABLE_SCHEME_IDS = _core.capitalizable_ids()


class RomanScheme(Scheme):
  def __init__(self, data=None, name=None, _builtin=False, **kwargs):
    super(RomanScheme, self).__init__(data=data, name=name, is_roman=True, _builtin=_builtin)
    if not _builtin and "vowel_marks" not in self:
      super().__setitem__("vowel_marks", {dev_vowel_to_mark_map[k]: v for k, v in self["vowels"].items() if k != "अ"})

  def get_standard_form(self, data):
    if self.get("alternates") is None:
      return data
    if self.name and not self._dirty:
      return _core.get_standard_form(data, self.name)
    from indic_transliteration import sanscript
    return sanscript.transliterate(data=sanscript.transliterate(_from=self.name, _to=sanscript.DEVANAGARI, data=data),
                                   _from=sanscript.DEVANAGARI, _to=self.name)

  def get_double_lettered(self, text):
    return _core.get_double_lettered(self.name, text)

  def mark_off_non_indic_in_line(self, text):
    return _core.mark_off_non_indic_in_line(self.name, text)


class ItransScheme(RomanScheme):
  def fix_lazy_anusvaara(self, data_in, omit_sam=False, omit_yrl=False, ignore_padaanta=True):
    return _core.fix_itrans_lazy_anusvaara(self.name, data_in, omit_sam, omit_yrl, ignore_padaanta)


class OptitransScheme(RomanScheme):
  def to_lay_indian(self, text, jn_replacement="GY", t_replacement="t"):
    return _core.optitrans_to_lay_indian(self.name, text, jn_replacement, t_replacement)

  def approximate_from_iso_urdu(self, text, add_terminal_a=True):
    return _core.approximate_from_iso_urdu(text, add_terminal_a)


class CapitalizableScheme(RomanScheme):
  def __init__(self, data=None, is_roman=True, name=None, _builtin=False):
    super(CapitalizableScheme, self).__init__(data=data, name=name, _builtin=_builtin)
    if not _builtin:
      def add_capitalized_synonyms(some_list):
        for x in some_list:
          synonyms = [x.capitalize(), x.upper()]
          if x in self["alternates"]:
            synonyms += self["alternates"][x] + [y.capitalize() for y in self["alternates"][x]] + [y.upper() for y in self["alternates"][x]]
          self["alternates"][x] = list(set(synonyms))
      add_capitalized_synonyms(self["vowels"].values())
      add_capitalized_synonyms(self["consonants"].values())
      if "extra_consonants" in self:
        add_capitalized_synonyms(self["extra_consonants"].values())
      if "accented_vowel_alternates" in self:
        add_capitalized_synonyms(self["accented_vowel_alternates"].keys())
      add_capitalized_synonyms(["oṃ"])

  def get_standard_form(self, data):
    return _core.capitalizable_get_standard_form(self.name, data)


SCHEMES = {}
for name, is_roman, data in _core.all_scheme_data():
  if not is_roman:
    continue
  cls = RomanScheme
  if name.startswith("optitrans"):
    cls = OptitransScheme
  elif name.startswith("itrans"):
    cls = ItransScheme
  elif name in CAPITALIZABLE_SCHEME_IDS:
    cls = CapitalizableScheme
  SCHEMES[name] = cls(data=data, name=name, _builtin=True)

ALL_SCHEME_IDS = SCHEMES.keys()
