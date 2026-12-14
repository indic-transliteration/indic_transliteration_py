import regex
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
    from indic_transliteration import sanscript
    return sanscript.transliterate(data=sanscript.transliterate(_from=self.name, _to=sanscript.DEVANAGARI, data=data),
                                   _from=sanscript.DEVANAGARI, _to=self.name)

  def get_double_lettered(self, text):
    text = self.get_standard_form(data=text)
    text = text.replace("A", "aa")
    text = text.replace("I", "ii")
    text = text.replace("U", "uu")
    return text

  def mark_off_non_indic_in_line(self, text):
    words = text.split()
    from indic_transliteration import detect
    out_words = []
    for word in words:
      if detect.detect(word).lower() != self.name.lower():
        out_words.append("<%s>" % word)
      else:
        out_words.append(word)
    return " ".join(out_words)


class ItransScheme(RomanScheme):
  def fix_lazy_anusvaara(self, data_in, omit_sam=False, omit_yrl=False, ignore_padaanta=True):
    if ignore_padaanta:
      return self.fix_lazy_anusvaara_except_padaantas(data_in=data_in, omit_sam=omit_sam, omit_yrl=omit_yrl)
    data_out = data_in
    prefix = "(?<!sa)" if omit_sam else ""
    data_out = regex.sub('%sM( *)([kgx])' % (prefix), r'~N\1\2', data_out)
    data_out = regex.sub('%sM( *)([cCj])' % (prefix), r'~n\1\2', data_out)
    data_out = regex.sub('%sM( *)([tdn])' % (prefix), r'n\1\2', data_out)
    data_out = regex.sub('%sM( *)([TDN])' % (prefix), r'N\1\2', data_out)
    data_out = regex.sub('%sM( *)([pb])' % (prefix), r'm\1\2', data_out)
    if not omit_yrl:
      data_out = regex.sub('%sM( *)([yvl])' % (prefix), r'\2.N\1\2', data_out)
    return data_out


class OptitransScheme(RomanScheme):

  def to_lay_indian(self, text, jn_replacement="GY", t_replacement="t"):
    text = self.get_standard_form(data=text)
    text = text.replace('RR', 'ri')
    text = text.replace('R', 'ri')
    text = text.replace('LLi', 'lri')
    text = text.replace('LLI', 'lri')
    text = text.replace('jn', jn_replacement)
    text = text.replace('x', 'ksh')
    if t_replacement != "t":
      text = text.replace("t", t_replacement)
    return text.lower()

  def approximate_from_iso_urdu(self, text, add_terminal_a=True):
    replacements = {"‘": "", "ʼ": "{}", "’": "{}",
                    "oo": "uu", "ee": "ii", "ë": "E", "ě": "E", "e": "ē", "o": "ō",
                    "ā": "aa", "ī": "ii", "ū": "uu", "w": "v",
                    "ẕ": "z", "ż": "z", "ẓ": "z", "ž": "z", "̌": "",
                    "c̱ẖ": "ć", "chh": "ćh", "ch": "c", "ć": "c",
                    "ḳ": "q", "ṣ": "s",
                    "s̱ẖ": "sh", "s̱": "t", "ẖ": "h", "ḥ": "h", "̱": "", "̠": "",
                    "r̤i": "r̥", "̤": ""
                    }
    for key, value in replacements.items():
      text = text.replace(key, value)
    vowels_pattern = r'[aāeēiīoōuū]'
    text = regex.sub(r"(%s)'" % vowels_pattern, r"\1", text)
    text = regex.sub(r"'(%s)" % vowels_pattern, r"\1", text)
    text = regex.sub(r"'(?=\s|$|-)", "", text)
    text = regex.sub(r"'h", "{}h", text)
    text = text.replace("'", "")
    text = regex.sub(r"ṅ(?=[^kgq]|$)", "m̐", text)
    if add_terminal_a:
      text = regex.sub(r"([kghncjzftdTDpbmyrlvsq])(?=\s|$|-)", r"\1a", text)
    from indic_transliteration import sanscript
    return sanscript.transliterate(text, sanscript.ISO, sanscript.OPTITRANS)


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
    pattern = "([%s])([̥̇¯̄]+)" % ("".join(self["accents"].values()))
    data = regex.sub(pattern, "\\2\\1", data)
    return super(CapitalizableScheme, self).get_standard_form(data=data)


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
