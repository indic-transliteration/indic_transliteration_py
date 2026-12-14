from enum import IntEnum
import itertools
import regex

from indic_transliteration import _core

dev_vowel_to_mark_map = _core.dev_vowel_to_mark_map()


class VisargaApproximation(IntEnum):
  AHA = 0
  H = 1


_compiled_regexes = {}


def compiled_regex(pattern):
  """Return `pattern` compiled with the `regex` module, compiling it only once."""
  compiled = _compiled_regexes.get(pattern)
  if compiled is None:
    compiled = _compiled_regexes[pattern] = regex.compile(pattern)
  return compiled


def _as_list(value):
  if isinstance(value, (list, tuple)):
    return list(value)
  return [value]


class _TrackingDict(dict):
  """Inner group dict whose mutations mark its parent Scheme dirty so
  custom/mutated schemes route through Rust's dynamic SchemeDef path."""
  __slots__ = ("_parent",)

  def __init__(self, parent, mapping):
    wrapped = {
      k: (_TrackingList(parent, v) if isinstance(v, list) else v)
      for k, v in mapping.items()
    }
    super().__init__(wrapped)
    self._parent = parent

  def __setitem__(self, k, v):
    self._parent._dirty = True
    if isinstance(v, list) and not isinstance(v, _TrackingList):
      v = _TrackingList(self._parent, v)
    super().__setitem__(k, v)

  def __delitem__(self, k):
    self._parent._dirty = True
    super().__delitem__(k)

  def setdefault(self, k, default=None):
    if k not in self:
      self._parent._dirty = True
      if isinstance(default, list) and not isinstance(default, _TrackingList):
        default = _TrackingList(self._parent, default)
    return super().setdefault(k, default)

  def update(self, *args, **kwargs):
    self._parent._dirty = True
    super().update(*args, **kwargs)

  def clear(self):
    self._parent._dirty = True
    super().clear()


class _TrackingList(list):
  __slots__ = ("_parent",)

  def __init__(self, parent, items):
    super().__init__(items)
    self._parent = parent

  def append(self, item):
    self._parent._dirty = True
    super().append(item)

  def extend(self, iterable):
    self._parent._dirty = True
    super().extend(iterable)

  def __setitem__(self, idx, val):
    self._parent._dirty = True
    super().__setitem__(idx, val)


class Scheme(dict):
  """Represents all of the data associated with a given scheme.

  Backed by the compiled-in Rust `SchemeDef` data; mutating the dict
  marks `_dirty = True` so transliteration falls back to constructing a
  custom Rust `SchemeDef` from the mutated dict.
  """

  def __init__(self, data=None, is_roman=True, name=None, _builtin=False):
    wrapped = {}
    for k, v in (data or {}).items():
      if isinstance(v, dict):
        wrapped[k] = _TrackingDict(self, v)
      else:
        wrapped[k] = v
    super(Scheme, self).__init__(wrapped)
    self.is_roman = is_roman
    self.name = name
    self._dirty = not _builtin
    self.long_vowels = [self["vowels"][x] for x in "आईऊॠएऐओऔ" if x in self.get("vowels", {})]

  def __setitem__(self, k, v):
    self._dirty = True
    if isinstance(v, dict) and not isinstance(v, _TrackingDict):
      v = _TrackingDict(self, v)
    super().__setitem__(k, v)

  def setdefault(self, k, default=None):
    if k not in self:
      self._dirty = True
      if isinstance(default, dict) and not isinstance(default, _TrackingDict):
        default = _TrackingDict(self, default)
    return super().setdefault(k, default)

  def __delitem__(self, k):
    self._dirty = True
    super().__delitem__(k)

  def update(self, *args, **kwargs):
    self._dirty = True
    super().update(*args, **kwargs)

  def apply_shortcuts(self, data_in):
    if "shortcuts" in self:
      for key, shortcut in self["shortcuts"].items():
        for alt in _as_list(shortcut):
          if key in alt:
            data_in = data_in.replace(alt, key)
          data_in = data_in.replace(key, alt)
    return data_in

  def unapply_shortcuts(self, data_in):
    if "shortcuts" in self:
      for key, shortcut in self["shortcuts"].items():
        for alt in _as_list(shortcut):
          if alt in key:
            data_in = data_in.replace(key, alt)
          data_in = data_in.replace(alt, key)
    return data_in

  def fix_lazy_anusvaara_except_padaantas(self, data_in, omit_sam, omit_yrl):
    lines = data_in.split("\n")
    lines_out = []
    for line in lines:
      initial_space = "".join(itertools.takewhile(str.isspace, line))
      final_space = "".join(itertools.takewhile(str.isspace, line[::-1]))
      words = line.split()
      fixed_words = []
      for word in words:
        if word[-1] == "ं":
          fixed_words.append(self.fix_lazy_anusvaara(word[:-1], omit_sam=omit_sam, omit_yrl=omit_yrl, ignore_padaanta=False) + word[-1])
        else:
          fixed_words.append(self.fix_lazy_anusvaara(word, omit_sam=omit_sam, omit_yrl=omit_yrl, ignore_padaanta=False))
      lines_out.append("%s%s%s" % (initial_space, " ".join(fixed_words), final_space))
    return "\n".join(lines_out)

  def fix_lazy_anusvaara(self, data_in, omit_sam=False, omit_yrl=False, ignore_padaanta=True):
    if self.name and not self._dirty:
      return _core.fix_lazy_anusvaara(self.name, data_in, omit_sam, omit_yrl, ignore_padaanta)
    from indic_transliteration import sanscript
    if ignore_padaanta:
      return self.fix_lazy_anusvaara_except_padaantas(data_in=data_in, omit_sam=omit_sam, omit_yrl=omit_yrl)
    data_out = sanscript.transliterate(data=data_in, _from=self.name, _to=sanscript.DEVANAGARI)
    data_out = sanscript.SCHEMES[sanscript.DEVANAGARI].fix_lazy_anusvaara(data_in=data_out, omit_sam=omit_sam, omit_yrl=omit_yrl)
    return sanscript.transliterate(data=data_out, _from=sanscript.DEVANAGARI, _to=self.name)

  def approximate_visargas(self, data, mode=VisargaApproximation.H):
    from indic_transliteration import sanscript
    if mode == VisargaApproximation.AHA:
      replacements = [("आः", "आह"),
                      ("इः", "इहि"),
                      ("ईः", "ईहि"),
                      ("उः", "उहु"),
                      ("ऊः", "ऊहु"),
                      ("ॠः", "ॠहि"),
                      ("एः", "एहे"),
                      ("ऐः", "एहि"),
                      ("ओः", "ओहो"),
                      ("औः", "औहु"),
                      ("अः", "अह"),
                      ]
      data_out = sanscript.transliterate(data=data, _from=self.name, _to=sanscript.DEVANAGARI)
      for old, new in replacements:
        data_out = data_out.replace(old, new)
        if not old.startswith("अ"):
          old_mark = sanscript.SCHEMES[sanscript.DEVANAGARI].vowel_to_mark_map[old[0]]
          data_out = data_out.replace(old.replace(old[0], old_mark), new.replace(old[0], old_mark))
      data_out = data_out.replace("ः", "ह")
      data_out = sanscript.transliterate(data=data_out, _from=sanscript.DEVANAGARI, _to=self.name)
      return data_out
    elif mode == VisargaApproximation.H:
      return data.replace(self["yogavaahas"]["ः"], self["consonants"]["ह"] + self["virama"]["्"])
    elif mode is None:
      return data
    else:
      raise NotImplementedError()

  def replace_terminal_anusvaara(self, data_in):
    if self.name and not self._dirty:
      return _core.replace_terminal_anusvaara(self.name, data_in)
    from indic_transliteration import sanscript
    data_out = sanscript.transliterate(data=data_in, _from=self.name, _to=sanscript.DEVANAGARI)
    if data_out.endswith("ं"):
      data_out = data_out[:-1] + "म्"
      return sanscript.transliterate(data=data_out, _from=sanscript.DEVANAGARI, _to=self.name)
    return data_in

  def force_lazy_anusvaara(self, data_in):
    if self.name and not self._dirty:
      return _core.force_lazy_anusvaara(self.name, data_in)
    from indic_transliteration import sanscript
    data_out = sanscript.transliterate(data=data_in, _from=self.name, _to=sanscript.DEVANAGARI)
    data_out = sanscript.SCHEMES[sanscript.DEVANAGARI].force_lazy_anusvaara(data_in=data_out)
    return sanscript.transliterate(data=data_out, _from=sanscript.DEVANAGARI, _to=self.name)

  def from_devanagari(self, data):
    from indic_transliteration import sanscript
    return sanscript.transliterate(data=data, _from=sanscript.DEVANAGARI, _to=self.name)
